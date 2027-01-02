<div align="center">

<a href="https://carol-cangg.sprites.app"><img src="docs/media/banner.jpg" width="100%" alt="Carol. Every voice in this choir is someone you haven't answered. The longer you leave them, the worse they sing. Four singers in ugly sweaters stand by a fire."></a>

### [Ring the bell: carol-cangg.sprites.app](https://carol-cangg.sprites.app)

[![test](https://github.com/Anurag-S1ngh/carol/actions/workflows/test.yml/badge.svg)](https://github.com/Anurag-S1ngh/carol/actions/workflows/test.yml)

[Watch the film](https://youtu.be/loxYEEkWFY0) · [Try Meera](#can-you-get-meera-home) · [Proof](#what-hack-mas-asks-and-the-proof) · [Real mail](#it-has-met-a-real-inbox) · [Prizes](#prize-by-prize) · [Look around](#look-around) · [Try it](#try-it-with-no-account) · [How it decides](#how-it-decides) · [Limits](#what-is-not-proven)

</div>

You know who you haven't written back to. A list of them would not help. A choir of them might.

**Carol is a personal agent that finds the people still waiting for your reply and turns them into a choir.** Each one gets a verse and a dreadful sweater. The longer they have waited, the further off the note they sing. You answer, **you** press Send, code finds your reply in sent mail, and that singer goes home. The prize for answering everyone is silence.

<a href="https://youtu.be/loxYEEkWFY0"><img src="docs/media/film.jpg" width="100%" alt="Watch the film: 41 days. No reply. So now she sings. Meera, a knitted singer in a pink sweater, sings with her eyes closed."></a>

**[Watch the film](https://youtu.be/loxYEEkWFY0)**, 3 minutes 29 seconds: the problem, the choir, a spoken reply, and how it works. The narrator is a computer voice, and the choir in it is invented.

<img src="docs/media/enter.gif" width="100%" alt="The door opens on a snowy night and the view moves into a hall, where four singers in ugly sweaters arrive one by one">

<img src="docs/media/stitch.svg" width="100%" alt="">

## What Hack-mas asks, and the proof

The [contest page](https://fly.io/hackmas/) publishes rules and prizes, but no scoring sheet. So this table follows its rules.

| The page asks for | What Carol does | Proof |
|---|---|---|
| **A personal agent** | Finds who you haven't answered, asks you who may sing, drafts your reply, notices when you sent it | ✅ Ran on [one real inbox](#it-has-met-a-real-inbox), Dec 30, on a laptop |
| **Runs on a Sprite** | The public choir lives on one and is set to rehearse at 04:30 every night | ✅ [Open it](https://carol-cangg.sprites.app). [Successful starts](#check-the-public-rehearsals) at 04:30:02 on four consecutive mornings in India, Dec 30 through Jan 2. See the [live log](https://carol-cangg.sprites.app/stage-door#rehearsal-log) |
| **At least one Sprites connector** | Deepgram speaks and listens through one. No key is on the machine | ✅ Speech and transcription ran on a Sprite, Dec 29: [checks](docs/checks.md#voice-test-on-a-sprite-dec-29) |
| **Built during Hack-mas** | First commit on Dec 26 | ✅ [Commit history](https://github.com/Anurag-S1ngh/carol/commits/main) |
| **Code, a demo, a sentence or two** | You are reading the code. The demo is live | ✅ [Live demo](https://carol-cangg.sprites.app), [film](https://youtu.be/loxYEEkWFY0), MIT [licence](LICENSE) |

**What is still missing:** the private choir has not yet read real mail *on a Sprite*, because Google Workspace was not among the connectors our Fly.io account was offered. [The full list is below](#what-is-not-proven).

### Check the public rehearsals

The [Jan 2 snapshot](docs/stage-log.json) contains 13 public runs through Jan 1 at 23:00:02 UTC. All 13 finished successfully. Four started in the 04:30 minute in India on consecutive mornings. The first run recorded nine Deepgram attempts. The next 12 recorded none. The stage can reuse audio. All 13 reported zero Gmail and model calls. The choir here is invented.

Recompute the totals from the saved rows or check the current [public log](https://carol-cangg.sprites.app/api/stage-door) from the repository root.

```sh
python3 bin/check_stage_log.py < docs/stage-log.json
curl -fsSL https://carol-cangg.sprites.app/api/stage-door | python3 bin/check_stage_log.py
```

The [checker](bin/check_stage_log.py) reads up to 14 recent runs. It converts UTC starts to India time, counts each qualifying date once and lists runs without counters separately. It drops names, error text and unrelated fields. Later results can change as old rows leave the window. These are application logs. They cannot establish what started a run, whether each call succeeded or whether Gmail works on a private Sprite.

## Can you get Meera home?

Open the [live Stage door](https://carol-cangg.sprites.app/stage-door) or a [local public stage](#try-it-with-no-account). Try the four letters without signing in. Try the [four patch puzzles on the live stage](https://carol-cangg.sprites.app/stage-door#sampler) or download the sampler.

<img src="docs/media/meera-check.png" width="100%" alt="At 41 days Meera has five lights on her sweater. She sings 50 cents off key. The draft leaves her waiting.">

1. Move the slider to **3 days** and play the verse. Then try **120 days**. The words stay the same. The sweater gains a bulb per week, the hem frays and the voice goes from in tune to 90 cents off key.
2. Try **Draft**, **Cc** and **Too early**. Meera stays. An unsent draft, a copy and an older letter all fail the [browser's reply check](web/reply.js).
3. Play the verse again and press **Reply**. The voice stops and footprints take her place. Move the slider to start over. The letters are invented. Nothing gets sent.

### Collect all four patches

**[Download the silent sampler](docs/media/Carol.html)**. On GitHub, click **Download raw file** and open the saved HTML in a browser. It works offline, with invented letters and no sign-in. You can save your finished scarf as a PNG. To rebuild the file from the stage artwork and reply rules, run `python3 bin/build_sampler.py > docs/media/Carol.html` from the repository root.

Choose a patch under **Meera’s patch sampler** to open a two-letter puzzle. The slider jumps to that patch’s waiting period so you can hear its pitch on the live or local stage. Decide which message answers Meera. If she stays, the page explains why and lets you try again.

| Patch | What to check |
|---|---|
| Heart | Did the message leave your drafts? |
| Tree | Is Meera in To or Cc? |
| Letter | Can you answer two people at once? |
| Snowflake | Does a matching timestamp prove you replied later? |

<img src="docs/media/patch-sampler.png" width="100%" alt="Meera stays after getting a copy. The Tree question offers another try, with three patches already knitted.">

Each choice supplies invented message headers to the [same reply check as the visitor choir](web/reply.js). Moving the slider returns you to the four practice letters without clearing any patches. Only the patch questions add stitches.

Try **Snowflake**, **Heart**, **Letter**, then **Tree**, or choose a different order. Each range counts once. **View practice scarf** jumps to your work. After all four patches, choose **Save practice PNG**. **Start over** clears the sampler and brings Meera back at 41 days. Reloading also clears it. Practice uses invented letters and never changes your own choir.

**Recent rehearsals** on that page shows up to 14 runs, their outcomes, the latest UTC start and call counts. Open the log to check individual runs. Counts include attempts that failed. Reusing a recording takes no new call.

### Knit a reply scarf

On the [local stage](#try-it-with-no-account), ring the bell and answer all four invented singers. When the house goes quiet, choose **See the reply scarf**. Read the patches from left to right, longest wait first. The same clock that put a singer off key picks the stitch.

<img src="docs/media/reply-scarf.png" width="520" alt="A knitted scarf for four pretend replies. A snowflake marks 118 days, a letter 41, a tree 23 and a heart five.">

| Days waiting | Pitch difference | Patch |
|---|---|---|
| 3–6 | In tune | Green heart |
| 7–29 | 25 cents | Red tree |
| 30–89 | 50 cents | Purple letter |
| 90 or more | 90 cents | Blue snowflake |

**With your own Gmail**, you may see a scarf before anyone sings. Carol looks for waits you already ended in the inbox conversations it opened. It starts with the first personal message and stops when a later message in Sent puts that person in To. Reminders keep the original start. A group reply can end several waits. The scarf shows up to eight of the longest waits from 3 to 365 days. It misses archived conversations and replies sent in another thread. It is a sample of the mail checked.

After your own show, a separate scarf counts replies Carol found in Sent for the singers you chose. Days reflect the wait when you started. Dismissing someone adds no patch. The private home show has no scarf.

**Knit this scarf** opens a printable pattern. Cast on 23 stitches, work the patches in order, then trace the gold and cream marks over the middle 17 stitches. Each chart has 12 rows. A repeated motif uses one chart. The PNG and pattern use the same stitch grid. Print a copy on A4 or Letter. We checked the page layout with the invented cast. We have yet to knit a physical sample.

**Save PNG** downloads just the stitches. Anyone with the picture can infer the waiting bands. Exact days, names, dates and messages stay out of the file. The browser draws it locally with [scarf.js](web/scarf.js). There is no new Google permission, mail request or upload. Press Escape to return. The list below the picture gives the same information in text.

Run `node --test tests/gmail_rules.mjs` to check the [matching rules](web/gmail.js) on invented mail. The browser check in [bin/check_page.py](bin/check_page.py) uses simulated Gmail and the invented choir. These checks do not establish a live Gmail run on a Sprite.

### Check the private rule yourself

On your own private Sprite, [replay past Gmail replies](docs/private-replay.md) after checking access with `python3 bin/replay_mail.py ORG --check-only --also-stage carol-stage`. This checks both public stages without reading mail. Remove `--check-only` to start the replay. The command checks up to 20 Sent threads, keeps the rehearsal in memory and prints only counts. It creates no draft. The tests used invented mail. The live connector is still unverified.

From the repository root, run this offline with Python 3.10 or later. It uses the standard library and an in-memory database.

```sh
python3 bin/check_departures.py
```

Each case starts with the same unanswered question. Carol finds Meera, confirms her place, then [checks for a reply](app/waiting.py). The simulated mailbox even returns irrelevant search hits so Carol has to check the recipient itself.

| What changes | Cases |
|---|---|
| Conversation | Original or new |
| Mail labels | Sent, Draft, both or Inbox |
| Recipient | Direct, different capitalisation, group including Meera, Cc only or another person |
| Time | Before, exactly when or after she wrote |

**If you forward a request**, Carol still checks whether you answered the person who asked. Forwarding Meera’s question to Gus or copying her in Cc leaves her waiting. A direct reply to Meera before the forward keeps the wait closed. [See the two mailbox checks](docs/waiting-list.md#when-the-last-message-is-a-forward).

**If Gmail stops halfway through a search**, a verified direct reply in another thread still counts. Carol stops looking once it has proof for that singer. A search that loops without finding a reply leaves the singer waiting. [See the failure and retry tests](docs/waiting-list.md#when-sent-spans-several-pages).

**[December 31 result](docs/departures.json)** — 120 combinations. Meera stayed in all 114 cases where she should stay and left in all six where she should leave. The [regression tests](tests/test_departures.py) also break the rule in each direction and check that the command fails. These tests use invented mail and scripted model answers. They measure reply verification only. They cannot tell you how often the agent finds everyone waiting in a real inbox.

### What each version can see

| Version | Input | What makes a singer leave |
|---|---|---|
| Public show | Invented cast | Your pretend Sent folder, separate from other visitors |
| Sweater check | Four invented letters | The same recipient, label and time rule used in the browser |
| Your Gmail in the browser | Metadata from Google, with your permission | A matching later message in Sent or in the original conversation |
| Private agent | Gmail through the self-mode connector when available | Code verifies a later sent message. A manual dismissal counts separately |


## Why it needs a Sprite and its connectors

- **It works while you sleep, and sleeps while you work.** On Dec 29 a suspended Sprite woke for a scheduled rehearsal, finished, and was suspended again when we looked 76 seconds after it woke.
- **It holds no keys.** The connector keeps Deepgram's key, so there is none on the machine to steal. Gmail and the model are written to work the same way.
- **It keeps your mail on a machine of its own.** The public choir is a different Sprite, forked before any mail is connected. It tried to reach Gmail and was [refused](docs/stage-refusal.txt).

```mermaid
flowchart LR
  A[Your inbox] -->|code finds who is waiting| B[Audition]
  B -->|you say yes| C[Choir rehearses overnight]
  C --> D[You ring the bell]
  D --> E[You answer out loud]
  E --> F[Draft in Gmail]
  F -->|you press Send| G[Code finds the sent reply]
  G --> H[The singer goes home]
```

<img src="docs/media/stitch.svg" width="100%" alt="">

## It has met a real inbox

One of us let Carol loose on their own Gmail on Dec 30. Names are covered. The days are real.

<img src="docs/media/real-choir.jpg" width="100%" alt="Four singers on stage under the line: These people are real. Your mail stays in this browser. Their names are covered. They have waited 313, 48, 29 and 22 days.">

**In the browser, with live Gmail**

| We checked | Result |
|---|---|
| Who is waiting | 6 people, for 22 to 357 days |
| Does an unanswered person stay? | Yes, all 6 |
| Does a real reply count? | Yes. Two people had been answered late, after 6 and 4 days. Carol found both replies in sent mail |
| Where the mail went | Every mail request went to Google. None went to our server |

It also found a bug. In a busy inbox the newest 100 conversations were one day of mail, so the first try found nobody and said "well done". Carol now opens the conversations you wrote in as well.

**Finding someone in a busy inbox**

Under **Who should sing?**, type a first name or email address. Carol searches everyone it has already found in this tab. **Show more people** reveals another 12 matches without contacting Gmail. **Look further back** asks Gmail for older conversations. Up to four checked people stay visible even when a search or a new page moves them down the list.

The [browser test](bin/check_page.py) uses invented mail. It chooses three people, loads 14 older waits, then checks that filtering and expanding the list make no requests and all three still sing. The filter cannot find mail Carol has yet to check.

**When two Box items fit the same request**

If Meera asks for wedding photos and both “Wedding photos” and “June wedding photos.zip” match, Carol leaves the suggestion out. Check Box yourself before adding a link. The stage door log counts ambiguous requests without listing the filenames. Other singers can still get their own single matches.

Carol compares the topic words with file and folder names in one complete listing of up to 1,000 items. On the public stage only open links in the designated demo folder qualify. Two matching names are enough to stop the suggestion, even if one folder turns out to be empty. An incomplete listing or a failed refresh clears previous suggestions for the next programme request. A single name match still needs your review. [Tests use simulated Box responses](tests/test_partners.py).

**The private choir, with a real model**

| We checked | Result |
|---|---|
| 54 real conversations | Code passed 6 to the model. The model turned down 5. One person was left, waiting 48 days, and they sang |
| One old conversation, played back from minutes before its reply was sent | The model said they were waiting. They sang. They stayed until the reply, left after it, and the hall was empty |

**How the private runs were done:** on a laptop, with recorded answers from that Gmail, Claude Sonnet 5.6 reached without the OpenRouter connector, and a stand-in voice. A script gave the "yes" at the audition. The mail stays private, so you can't repeat these two. You can [connect your own Gmail](https://carol-cangg.sprites.app). [Everything we measured](docs/local-results.md#one-real-inbox-dec-30).

<img src="docs/media/stitch.svg" width="100%" alt="">

## Prize by prize

| Prize | Why Carol fits | How far it got |
|---|---|---|
| **Grand and second** | One idea you get in a sentence, and a reason to come back until it is quiet | ✅ [Live](https://carol-cangg.sprites.app), [tested on every pull request](https://github.com/Anurag-S1ngh/carol/actions/workflows/test.yml), and [tried on a real inbox](#it-has-met-a-real-inbox) |
| **Ugliest Sweater** | Tacky in the interface, the design *and* the concept: knitted sweaters with one bulb for every week of waiting, a talking cake called Aunt Marzipan, and singing that gets worse on purpose | ✅ [Live](https://carol-cangg.sprites.app) |
| **Deepgram** | Speaks every line the private choir sings, and writes down the reply you say out loud | ✅ Both ran on a Sprite. A spoken reply became a draft in 2.5 seconds with every word right. A computer voice did the speaking |
| **Box** | Often you don't answer because you still have to find the thing they asked for. Each night Carol looks in your Box, tells you in the letter if it is there, and puts your link in the draft if you press the button. She files the night there too | 🧶 Written and [tested](tests/test_partners.py), never called for real |
| **WorkOS** | An audit line for each decision, saying whether you or code made it | 🧶 Written and tested, never called for real |
| **Pinecone** | Eight numbers a night, so Carol can say which earlier night sounded most like this one | 🧶 Written and tested, never called for real |

[JUDGES.md](JUDGES.md) lists every claim with the file and the command that checks it.

<img src="docs/media/stitch.svg" width="100%" alt="">

## Look around

These pictures show the invented choir.

### Answer one

Say it out loud or type it. On the public stage the sending is pretend. At home it saves a draft in your Gmail, and only you can send it.

<img src="docs/media/answer.gif" width="100%" alt="A reply is written in a striped letter and posted to Ines, and she leaves while the other three keep singing">

### Conduct them

While the choir rests, it is an instrument. Tap a singer, or press 1 to 4, and they jump and sing a note, as far off as they always are. Or conduct the refrain and play all 13 notes yourself.

<img src="docs/media/conduct.gif" width="100%" alt="Singers jump as they are poked, then a numbered badge moves from singer to singer as the refrain is played">

### More of the house

<table>
<tr>
<td width="50%"><img src="docs/media/singing.jpg" alt="Four singers in front of a fire, with a talking cake reading out the captions"><br><b>The hall.</b> Built in WebGL behind real buttons and captions. Lights follow whoever sings.</td>
<td width="50%"><img src="docs/media/conduct.jpg" alt="The conducting game, with the next notes shown as numbers"><br><b>Conducting.</b> The next notes hang in the air as lamps. Nothing is timed.</td>
</tr>
<tr>
<td><img src="docs/media/letter.jpg" alt="The reply letter with a text box and three ways to begin"><br><b>The letter.</b> Three ways to begin, for when you don't know how.</td>
<td><img src="docs/media/ending.jpg" alt="The dark house after everyone has been answered"><br><b>The end.</b> Nobody is waiting for you. "That was pretend. Who did you think of?"</td>
</tr>
<tr>
<td><img src="docs/media/stage-door.jpg" alt="A table of every singer, why they are here and who decided"><br><b>The stage door.</b> Why each singer is here, how badly they sing, and who decided.</td>
<td><img src="docs/media/phones.jpg" alt="Three phone screens: the door, the hall and the letter"><br><b>On a phone.</b> The same show in your hand.</td>
</tr>
</table>

**It works for everyone.** Every word is captioned. A keyboard is enough. If you ask for less motion, the hall stays still. Without WebGL you get a flat, drawn stage with the same buttons.

<img src="docs/media/stitch.svg" width="100%" alt="">

## Try it with no account

Start the public stage with the commands below. Open the printed address in your browser. Stop the server with Ctrl+C before running another command.

On a Mac or Linux you need Python 3.10 to 3.13 and `ffmpeg`. On Linux you also need `espeak-ng` for the stand-in voices, plus a C++ compiler and the Python headers. On Debian and Ubuntu, `bin/setup` installs all of it.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
export CAROL_LOCAL=1
.venv/bin/python bin/rehearse                              # the invented choir learns its parts
.venv/bin/python -m uvicorn app.main:app --port 3897       # http://localhost:3897
```

Run these separately. The browser check also needs Chrome or Chromium and Playwright.

```bash
.venv/bin/pip install playwright==1.66.1
.venv/bin/python -m tests.local_home                       # the private side, pretend inbox, port 8081
bin/test                                                   # every test
.venv/bin/python bin/check_page.py                         # the whole show in Chrome, by keyboard. See the top of the file
```

## How it decides

| Question | Who decides | Where |
|---|---|---|
| Who may audition | Code. The model gives its opinion in five fields, and code checks its quote | [app/waiting.py](app/waiting.py) |
| Who joins the choir | You, at the audition | [web/stage-door.html](web/stage-door.html) |
| How badly they sing | Days waited, nothing else | [music/pitch.py](music/pitch.py) |
| When they leave as "answered" | Code, from your sent mail. You can also let someone go, but that never counts as answered | [app/waiting.py](app/waiting.py) |

**It has no way to send mail.** `app/gateway.py` can call four Gmail tools: search, read a thread, read a message, create a draft. It uses only Gmail's self-mode address, which offers no send, reply or forward tool.

The stage door page shows who decided what, how many were waiting on day one and how many are left. If the model is down, the choir still sings, with stock verses. From there you can print the morning's programme and, at home, hear the season so far: the same chorus as the choir grew and shrank. More in [docs/waiting-list.md](docs/waiting-list.md).

## Connect your own Gmail on the public site

You can swap the invented choir for people you haven't answered. [web/gmail.js](web/gmail.js) runs in your browser with Google's `gmail.metadata` permission: who wrote and when, never the words. It picks from songs that fit anybody, made by [app/yours.py](app/yours.py). Google hasn't reviewed the app and will warn you. [docs/GOOGLE.md](docs/GOOGLE.md) says how it was set up.

## Where your words go

- **On the public site:** your mail goes from Google to your browser, and nowhere else.
- **At home:** text from mail that passes the code filters goes to the model through OpenRouter. Your spoken reply and the verses go to Deepgram. Recordings are never written to disk by Carol.
- **If you connect them:** Box is asked for the list of what lies at its top level, and the matching happens on the Sprite, so Box never learns who you owe or what they asked for. It gets one folder a night named with the date and two counts. Carol never changes who can open a file: she offers a link only if you made it open yourself. The public stage needs a separate demo account. It skips Box entirely until you [choose a demo folder](docs/TASKS.md). It lists and files counts inside that folder and shows only matches with open Box links. Removing the folder setting hides matches from the next programme request. Box permissions are checked at rehearsal time, so revoke the link in Box itself to stop access. WorkOS gets a line for each decision with a singer's number. Pinecone gets eight numbers a night under the date. None gets a name, an address or a word of mail.

## How the choir sings

**The public choir** is sung ahead of time by [CHiAKi](https://chiaki.ch/en/character/chiaki), a free singing voice, in four disguises. `bin/sing_cast` writes the score and makes the clips in `cast/songs`. Those who waited longest are played back slightly out of tune, but still on the beat. Vocal: CHiAKi (DiffSinger).

**Your private choir** sings new lines every night, so for now it bends speech instead. Carol speaks each line, then the WORLD vocoder splits it into pitch, tone and breath. Code finds the syllables, places each on a note of the carol and stretches the vowels. A small band made in code plays underneath. Four recordings play as separate tracks, so one voice can leave while the rest carry on.

### Things I only learned by building it

- Stretching a sentence evenly over a tune sounds dreadful, and not in the funny way. Each syllable has to land on its note.
- Four singers must count the same syllables. One stray "n" turned "answer us" into mush.
- With six singers, a visitor could never reach the silence. Four is the right number.
- A pretend inbox is always tidy. A real one hid everybody behind one day of mail.

<img src="docs/media/stitch.svg" width="100%" alt="">

## What is not proven

- **Real mail on a Sprite.** On Dec 29 Fly.io's list of connectors had no Google Workspace for our account. The mail setup steps have only met a pretend `fly`.
- **A reply sent while the choir was singing.** Both real replies were already in sent mail.
- **A draft saved in a real Gmail.** Only the pretend one has received drafts.
- **Busy inboxes.** Your browser starts with up to 80 sent messages. When you check a reply it reads the newest 10 and, if needed, reopens the original conversation. A reply in another conversation outside those samples can still be missed. An interrupted search now asks you to try again. If Google signs you out mid-show, you must choose the same mailbox to continue.
- **Many inboxes.** Two real Gmails have connected, and only one was checked closely. Without the words, the browser version can't tell a thank-you from a question, so you untick who doesn't belong.
- **OpenRouter, Box, WorkOS and Pinecone** have not been called for real.
- **Real phones, Safari and Firefox.** The hall and the game were checked in Chrome at computer and phone sizes. The game is hidden on phones shorter than 820 pixels.
- **Your ears.** Nobody has yet judged the newest sounds.

The full list is in [docs/local-results.md](docs/local-results.md).

## Find your way around

| Folder | What is in it |
|---|---|
| `app/` | The agent: mail, who is waiting, the nightly rehearsal, the web server |
| `music/` | The tune, the pitch table, the voice bending and the band |
| `web/` | The stage. `hall.js` is the 3D hall, `conduct.js` the game, `show.js` runs the show |
| `cast/` | The invented choir and its clips |
| `film/` | A 73 second film, made with Remotion |
| `tests/` | Invented mail, a pretend Gmail and a pretend `fly` |
| `bin/` | [step0](bin/step0) and [deploy](bin/deploy) set up the Sprites |

## Licence

Our own code is under the [MIT licence](LICENSE). It does not cover work by other people, which keeps its own terms: GSAP and three.js in `web/vendor`, the Inter and Style Script fonts, Remotion, the coding-agent notes in `.claude` (see `.claude/licenses`), and the sung clips in `cast/songs`, which follow CHiAKi's voice terms.

## Credits

Tune: "Good King Wenceslas", from 1582, public domain. Fonts: Style Script and Inter, SIL Open Font License (licences in `web/fonts`). The film still uses Merienda. Animation: GSAP 3.15.1, kept in `web/vendor`, free under its standard no-charge licence (gsap.com/standard-license). It is not open source. 3D: three.js, MIT licence, also in `web/vendor`. Film: Remotion, which has its own licence and is not open source.
