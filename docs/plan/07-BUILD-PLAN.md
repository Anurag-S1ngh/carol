# 07. Build plan

The build window is Dec 26, 2026 to Jan 1, 2027. This is an order, not a calendar. Each step ends at a gate. **Don't start a step until the gate before it passes.**

## Before the event: accounts only, no code

- [ ] Decide who submits. That person owns the Fly.io account, Google account, inbox and public post
- [ ] Fly.io account **with a card added**, because the no-card credit ends after 7 days, and `flyctl` 0.5.34 or later (`fly version`)
- [ ] Deepgram account and project key
- [ ] Model access: an Anthropic API key, or plan to use Fly.io's managed OpenRouter connector
- [ ] Google account whose inbox you will really use
- [ ] Empty public GitHub repo, for example `carol`
- [ ] X, Bluesky, LinkedIn or Reddit account for the public post
- [ ] Privately list the people you owe a reply. This is your real test set

Never put a key in the repo, in chat or on a Sprite. Paste keys only into the connector form in the Fly.io dashboard.

## Step 0: three risky checks

The exact commands are in [10-SETUP.md](10-SETUP.md). Do these first. Each one can change the plan. **Keep this order**, so the public machine is never a copy of one that has touched your mail:

1. Create `carol-home`, install the audio tools and run the voice test.
2. Take a checkpoint and fork it as `carol-stage`.
3. Only now connect Google, for `carol-home` alone.

| Check | Pass | If it fails |
|---|---|---|
| Call Gmail self mode through the connector. List the tools, search one thread, create one draft to yourself | A draft appears, and the list has no send tool | Use the fallbacks in file 10, in order |
| Run the voice test on a Sprite with a real Deepgram voice | Three people can repeat the sung line | Try other voices, then slower lines, then show words before they are sung |
| Schedule a command, let the Sprite sleep, wait | It ran and went back to sleep | Trigger the run from a small outside scheduler |

**Gate 0:** all three pass or have a chosen fallback. Write the results in `docs/checks.md`.

## Step 1: one singer, end to end

The thinnest version that is still Carol.

1. One hard-coded waiting thread from your own mailbox
2. One verse, one voice, one solo
3. A plain page that plays it
4. You reply in Gmail
5. The page finds the reply and the voice stops

**Gate 1:** you answered a real person and heard silence. Record this moment, because it may be your best footage.

## Step 2: the waiting list

Build file 04: search, filters, model opinion, quote check, audition, reply check. Write the 40 invented threads first, then the code.

**Gate 2:** all 40 give the expected result, and no singer leaves without a real reply.

## Step 3: the choir

Build file 05: four voices, refrain in parts, pitch table, one track per voice, instant exit.

**Gate 3:** a stranger hears four voices, then three, and notices without being told.

## Step 4: the night

Rehearsal on a schedule, run lock, last good programme kept on failure, event log.

**Gate 4:** it ran unattended overnight. Save the log.

## Step 5: speak your reply

Hold to talk, transcript, draft in your words, open in Gmail, automatic check.

**Gate 5:** acceptance tests A4 and A5 pass.

## Step 6: make it gloriously ugly

File 06. Door, sweaters, Aunt Marzipan, the bow, the silence.

**Gate 6:** five strangers. At least four laugh, and all five know what to press.

## Step 7: the public stage

1. Pull the app from the public repo onto `carol-stage`, which you forked in Step 0
2. Load the invented cast, add limits, make its URL public
3. Confirm that a Gmail call from the stage is refused, and save the refusal

**Never fork a machine that has held real mail.** If you skipped the early fork, create the stage as a new Sprite.

**Gate 7:** works in a private browser window, on a phone, with no sign-in.

## Step 8: proof and submission

Files 08 and 09. Stage door page, measurements, README, JUDGES.md, video, post, form.

**Gate 8:** someone who has never seen it follows the README and understands it in one minute.

## If something has to go

Cut from the top. Never cut below the line.

1. Season recording
2. Printable programme
3. Sweater motifs by topic (use random ones)
4. Aunt Marzipan's voice (keep her as captions)
5. Word-aligned notes

---

6. *Public stage without sign-in*
7. *Four voices and the refrain*
8. *Real reply detection*
9. *The bow*

## Splitting the work between two people

| Person A: backstage | Person B: front of house |
|---|---|
| Connectors, waiting list, night run | Door, sweaters, movement, captions |
| Reply check, security, tests | Audio playback, public stage |
| Evidence and README | Video and post |

Meet at the `GET /api/programme` response. Agree on its shape before you separate:

```json
{
  "night": "2026-12-28",
  "wings": 2,
  "refrain": "Answer us, answer us, we are still waiting here",
  "singers": [{
    "id": "w1", "name": "Meera", "days": 41, "cents_off": 50,
    "verse": "I only asked you for the wedding photos",
    "sweater": {"motif": "camera", "bulbs": 5},
    "solo": "/audio/w1-solo.mp3",
    "refrain_parts": {"soprano": "/audio/w1-s.mp3", "bass": "/audio/w1-b.mp3"}
  }]
}
```

Only one of you can submit this project, so agree now on how credit and any prize are shared.

## Repository layout

```text
carol/
  README.md   JUDGES.md   AGENTS.md   LICENSE
  bin/rehearse
  app/        server, waiting list, gateway calls
  music/      melody, voice bending, mixing
  web/        door, stage, stage door page
  cast/       the invented cast for the public stage
  tests/      40 threads, reply rules, audio lengths, public stage limits
  docs/       checks.md, evidence, rehearsal logs without personal data
```

Commit at every gate and more often in between. A real history shows that the work was done during the event.
