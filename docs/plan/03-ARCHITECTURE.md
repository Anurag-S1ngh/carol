# 03. Architecture

Items marked **[CHECK]** come from documentation or inference and have not been run yet.

## Overview

```mermaid
flowchart LR
  You([You]) -->|private URL| Home[Home Sprite]
  Visitor([Visitor]) -->|public URL| Stage[Stage Sprite]
  Cron[Nightly automation] --> Home
  Home --> GW[Sprites gateway holds the keys]
  Stage --> GW
  GW -->|Home only| Gmail[Gmail self mode]
  GW --> DG[Deepgram]
  GW --> LLM[Model]
  You -->|presses Send| GmailWeb[Gmail]
```

| Sprite | Holds | Connectors | URL |
|---|---|---|---|
| `carol-home` | Your singers, drafts, recordings, history | Google Workspace, Deepgram, model | Private |
| `carol-stage` | An invented cast only | Deepgram, model | Public |

The Free plan allows three Sprites in total, so two leaves one for experiments.

## Why this needs Sprites

Copy this table into the project README once each row is true.

| Sprite feature | What Carol does with it |
|---|---|
| Automation (cron) | Wakes at night, rehearses, goes back to sleep |
| Sleep and wake | Costs almost nothing all day, wakes when you open the door |
| Persistent disk | Singers, takes and history survive every sleep |
| Full Linux | Runs the voice-bending and mixing tools itself |
| Fork | The public stage is forked from Home *before* mail is connected |
| Checkpoint | A known-good machine to return to before each risky change |
| Private and public service URLs | Your door is private, the stage is public |
| Connectors | No Gmail, Deepgram or model key on either machine |

Be honest about the limit: a normal server with a cron job could do the music. What Sprites give you is all of this, asleep and nearly free, with the keys kept elsewhere.

## Stack

| Part | Choice | Why |
|---|---|---|
| Server | Python 3 with FastAPI | Same language as the audio tools |
| Storage | SQLite plus audio files on disk | One user, one machine |
| Audio | `pyworld`, `numpy`, `soundfile`, `ffmpeg` | Tested on a laptop, see file 05 |
| Page | Plain HTML, CSS, SVG, Web Audio API | Fast, and no build step to break |
| Model | Anthropic connector with your own key, or Fly.io's managed OpenRouter connector | Pick one and keep the call in one function |
| Speech in | Deepgram `POST /v1/listen` | Recorded audio, 32 MB limit through the gateway |
| Speech out | Deepgram `POST /v1/speak`, Aura-2 voices | Raw material for the singing |

The `pyworld` release we used imports `pkg_resources`. In our test this needed `setuptools<81`. Pin both.

## Connectors

Inside a Sprites 2 Sprite, a call looks like this, with no key and no `Authorization` header:

```text
http://sprite.internal/v1/gateway/<provider>/<connection_id>/<provider path>
```

Run `sprite-env connectors find <provider>` to get the real address and an example.

| Connector | Allowed Sprites | Allowed paths |
|---|---|---|
| Google Workspace | Name prefix `carol-home` only | Gmail self mode only **[CHECK exact path]** |
| Deepgram | Prefix `carol-` | `/v1/listen`, `/v1/speak` |
| Model | Prefix `carol-` | Messages endpoint only |

Path rules are set through the Connectors API, not the dashboard. A prefix also matches longer names, so never create something like `carol-home-test`.

### Gmail self mode

Google's Gmail MCP server offers two addresses. The standard one includes `send_message`, `reply` and `forward`. The self-mode one, `/mcp/v1self`, does not. It includes `search_threads`, `get_thread`, `get_message` and `create_draft`, which is all Carol needs.

Why it matters: Fly.io's docs warn that Google's approval prompts are answered by the Sprite, not by you. So a rule in a prompt is not protection. A missing tool is.

- Call the tools directly from code. **Never hand the Gmail tools to the model.** Email text is untrusted and may contain instructions.
- `create_draft` takes `replyToMessageId`, so the draft lands in the right thread. It returns a `viewUrl` to open.
- The permission Google grants (`gmail.compose`) could technically send. That is why the path rule matters as well as the tool list.

**[CHECK] first:** can the Fly.io connector reach `/mcp/v1self`? If not, file 10 lists three fallbacks in order.

## Data model

```sql
person      (id, email_hash, display_name, voice, sweater_json, created_at)
waiting     (id, person_id, thread_id, message_id, waiting_since, quote, topic,
             status, status_reason, closed_at)
             -- status: audition | singing | wings | answered | let_go | not_a_person
take        (id, waiting_id, night, verse, cents_off, stem_path, seconds)
programme   (id, night, started_at, finished_at, singers, voices_in_refrain, ok, error)
draft       (id, waiting_id, transcript, body, gmail_draft_id, created_at)
event       (id, at, kind, waiting_id, detail)   -- append only, feeds the stage door page
```

Store the full address only where Gmail needs it. The event log uses ids, never message text.

## Night run

```text
1. Take a lock. If another run holds it, stop.
2. Close: for each open singer, look for a sent reply. Mark answered.
3. Find: search threads, apply code filters, ask the model, verify quotes.
4. Cast: longest waiting first. Four on stage, the rest in the wings.
5. Write: one short verse each. Check length. Two tries, then a stock verse.
6. Sing: speech, bend to melody, export one file per voice.
7. Refrain: one file per part, same words, same length.
8. Publish: write the programme row last. The page only reads finished programmes.
```

If any step fails, last night's programme stays up. Aim for under ten minutes. The schedule below stops the run after that, and Fly.io allows a limit of up to 24 hours if you need more.

The schedule, following Fly.io's documented form:

```bash
fly sprites automations create -o YOUR_ORG carol-home rehearsal \
  --cron '30 4 * * *' --timezone YOUR/TIMEZONE \
  --exec --after sleep_if_woken --timeout 10m \
  -- /bin/sh -c 'cd /home/sprite/carol && ./bin/rehearse'
```

A fork copies automations that exist in the checkpoint. The stage is forked in Step 0, before this exists, so it never gets a copy.

## API

| Method and path | Sprite | Purpose |
|---|---|---|
| `GET /api/programme` | Both | Current singers, captions, audio links |
| `GET /audio/{file}` | Both | One voice |
| `POST /api/waiting/{id}/say` | Both | Voice note in, transcript and draft out |
| `POST /api/waiting/{id}/draft` | Home | Save the edited draft to Gmail |
| `POST /api/waiting/{id}/check` | Home | Look for the sent reply now |
| `POST /api/waiting/{id}/let-go` | Home | Close kindly |
| `POST /api/audition/{id}` | Home | Confirm or reject a person |
| `POST /api/stage/{session}/send` | Stage | Mock send for visitors |
| `GET /api/stage-door` | Both | Evidence page data |

The page polls `/check` every 15 seconds for five minutes after you open a draft.

## Security and privacy

| Risk | Protection |
|---|---|
| An email tells the AI to do something | The model gets text and returns fixed JSON fields. It has no tools |
| The agent sends something awful | No send tool. You press Send |
| A visitor reaches real mail | Different Sprite. The mail connector refuses it |
| Private data in a public repo or video | Invented cast in the repo. Real inbox shown only as counts |
| Audio kept too long | Delete voice notes after transcription |
| A visitor runs up your bill | 20-second clips, five tries per session, daily cap, then recorded playback |
| Text on the page runs as code | Escape everything that came from an email or a visitor |

Mail text goes to the model provider you choose, and your spoken reply goes to Deepgram. Say so in the README.

## Cost

- Deepgram: $200 of free credit on sign-up. Aura-2 costs $0.030 per 1,000 characters, so a night of about 500 characters is under two cents.
- Fly.io without a card: $1 of credit that ends after 7 days, which is not enough to last through judging. **Plan on adding a card.**
- Fly.io with a card: $5 of usage a month. A Sprite is billed only while awake: $0.0385 per CPU-hour, $0.021875 per GiB-hour of memory, plus a little for storage. With one CPU busy and 1 GiB in use, that is about 6.5 cents an hour, so $5 covers roughly 75 awake hours. Left awake from Jan 1 to 7, one Sprite would cost around $11. This is an estimate, so check your own usage.
- **If you pass $5, the account moves to the paid plan and the whole month is billed from the first cent.** Check usage daily and cap the public stage.
