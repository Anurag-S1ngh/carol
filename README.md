<div align="center">

# Carol

**Every voice in this choir is someone you haven't answered.<br>The longer you leave them, the worse they sing.**

<img src="docs/media/enter.gif" width="820" alt="The door opens on a snowy night and the view moves into a hall, where four singers in ugly sweaters arrive one by one">

[The idea](#the-idea) · [Look around](#look-around) · [Try it](#try-it-on-a-mac-or-linux-with-no-account) · [How it decides](#how-it-decides) · [Prizes](#the-hack-mas-prizes) · [Limits](#results-and-known-limits) · [For judges](JUDGES.md)

</div>

> **Status, Dec 30: the public choir is live on a Sprite: https://carol-stage-cangg.sprites.app** Deepgram works there. One real Gmail has connected in the browser. The private version has not yet met real mail or a real model. Every picture here shows the invented choir on the local stage. See [what was tried](docs/local-results.md) and [what blocks Step 0](docs/checks.md).

## The idea

You know who you haven't written back to. A list of them would not help. A choir of them might.

Carol is a personal agent for a Fly.io Sprite. Overnight it finds people still waiting for your reply. You say yes or no to each at an audition. Then it gives them a verse and a dreadful sweater, and rehearses them in four-part harmony. You answer out loud, it drafts in Gmail, and **you** press Send. When code finds the sent reply, that singer goes home.

The prize for answering everyone is silence.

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

## Look around

### Conduct them

While the choir rests, it is an instrument. Tap a singer, or press 1 to 4, and they jump and sing a note, as far off as they always are. Or conduct the refrain and play all 13 notes yourself.

<img src="docs/media/conduct.gif" width="820" alt="Singers jump as they are poked, then a numbered badge moves from singer to singer as the refrain is played">

### Answer one

Say it out loud or type it. On the public stage the sending is pretend. At home it saves a real draft in your Gmail, and only you can send it.

<img src="docs/media/answer.gif" width="820" alt="A reply is written in a striped letter, a note flies to Ines, and she walks off while the other three keep singing">

### More of the house

<table>
<tr>
<td width="50%"><img src="docs/media/singing.jpg" alt="Four singers on stage under spotlights, with a talking cake reading out the captions"><br><b>The hall.</b> Built in WebGL behind real buttons and captions. Lights follow whoever sings.</td>
<td width="50%"><img src="docs/media/conduct.jpg" alt="The conducting game, with the next notes shown as numbers"><br><b>Conducting.</b> The next notes hang in the air as lamps. Nothing is timed.</td>
</tr>
<tr>
<td><img src="docs/media/letter.jpg" alt="The reply letter with a text box and three ways to begin"><br><b>The letter.</b> Three ways to begin, for when you don't know how.</td>
<td><img src="docs/media/ending.jpg" alt="The dark house after everyone has been answered"><br><b>The end.</b> Nobody is waiting for you. "That was pretend. Who did you think of?"</td>
</tr>
<tr>
<td><img src="docs/media/stage-door.jpg" alt="A table of every singer, why they are here and who decided"><br><b>The stage door.</b> Why each singer is here, how badly they sing, and who decided.</td>
<td><img src="docs/media/phones.jpg" alt="Three phone screens: the door, the hall and the conducting game"><br><b>On a phone.</b> The same show in your hand.</td>
</tr>
</table>

**It works for everyone.** Every word is captioned. A keyboard is enough. If you ask for less motion, the hall stays still. Without WebGL you get a flat, drawn stage with the same buttons.

## Try it on a Mac or Linux, with no account

You need Python 3.10 to 3.13 and `ffmpeg`. On Linux you also need `espeak-ng` for the stand-in voices, plus a C++ compiler and the Python headers. On Debian and Ubuntu, `bin/setup` installs all of it.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
export CAROL_LOCAL=1
.venv/bin/python bin/rehearse                              # the invented choir learns its parts
.venv/bin/python -m uvicorn app.main:app --port 8080       # http://localhost:8080
.venv/bin/python -m tests.local_home                       # the private side, pretend inbox, port 8081
.venv/bin/python -m unittest                               # every test
.venv/bin/python bin/check_page.py                         # the whole show in Chrome, by keyboard. See the top of the file
```

## What it can't do: send mail

`app/gateway.py` can call four Gmail tools: search, read a thread, read a message, create a draft. It uses only Gmail's self-mode address, which offers no send, reply or forward tool.

## How it decides

| Question | Who decides | Where |
|---|---|---|
| Who may audition | Code. The model gives its opinion in five fields, and code checks its quote | [app/waiting.py](app/waiting.py) |
| Who joins the choir | You, at the audition | [web/stage-door.html](web/stage-door.html) |
| How badly they sing | Days waited, nothing else | [music/pitch.py](music/pitch.py) |
| When they leave as "answered" | Code, from your sent mail. You can also let someone go, but that never counts as answered | [app/waiting.py](app/waiting.py) |

The stage door page shows who decided what, how many were waiting on day one and how many are left. If the model is down, the choir still sings, with stock verses. From there you can print the morning's programme and, at home, hear the season so far: the same chorus as the choir grew and shrank. More in [docs/waiting-list.md](docs/waiting-list.md).

## Why this needs Sprites

This is the design. The public choir and Deepgram have run on a Sprite. The mail side has not.

- It works at 04:30 and can sleep the rest of the time.
- Connectors hold the keys for Gmail, Deepgram and the model, so no key is on the machine.
- Your mail stays on one Sprite. The public demo is a different one, copied before mail is connected. A visitor who connects their own Gmail there reads it in their own browser, and the Sprite never sees it.

[bin/step0](bin/step0) and [bin/deploy](bin/deploy) set this up. The steps for the public choir have run on real Sprites. The mail steps have only met a pretend `fly`.

## The Hack-mas prizes

Nothing below has been called for real yet. [JUDGES.md](JUDGES.md) has the full table.

| Prize | What Carol does for it |
|---|---|
| Grand, second | A personal agent that reads your inbox, decides with code and never sends |
| Ugliest Sweater | Knitted sweaters, a cake that conducts, and singing that gets worse |
| Deepgram | Speaks every line your private choir sings, and writes down your spoken reply |
| Box | One folder a night: the date and two counts |
| WorkOS | An audit line for each decision, saying whether you or code made it |
| Pinecone | Eight numbers a night, so Carol can say which earlier night sounded most like this one |

## How the choir sings

**The public choir** is sung ahead of time by [CHiAKi](https://chiaki.ch/en/character/chiaki), a free singing voice, in four disguises. `bin/sing_cast` writes the score and makes the clips in `cast/songs`. Those who waited longest are played back slightly out of tune, but still on the beat. Vocal: CHiAKi (DiffSinger).

**Your private choir** sings new lines every night, so for now it bends speech instead. Carol speaks each line, then the WORLD vocoder splits it into pitch, tone and breath. Code finds the syllables, places each on a note of the carol and stretches the vowels. A small band made in code plays underneath. Four recordings play as separate tracks, so one voice can leave while the rest carry on.

## Things I only learned by building it

- Stretching a sentence evenly over a tune sounds dreadful, and not in the funny way. Each syllable has to land on its note.
- Four singers must count the same syllables. One stray "n" turned "answer us" into mush.
- With six singers, a visitor could never reach the silence. Four is the right number.

## Find your way around

| Folder | What is in it |
|---|---|
| `app/` | The agent: mail, who is waiting, the nightly rehearsal, the web server |
| `music/` | The tune, the pitch table, the voice bending and the band |
| `web/` | The stage. `hall.js` is the 3D hall, `conduct.js` the game, `show.js` runs the show |
| `cast/` | The invented choir and its clips |
| `film/` | A 73 second film, made with Remotion |
| `tests/` | Invented mail, a pretend Gmail and a pretend `fly` |

## Connect your own Gmail on the public site

A visitor can swap the invented choir for people they haven't answered. [web/gmail.js](web/gmail.js) runs in their browser with Google's `gmail.metadata` permission: who wrote and when, never the words. It picks from songs that fit anybody, made by [app/yours.py](app/yours.py). It is on at the public site. [docs/GOOGLE.md](docs/GOOGLE.md) says how it was set up. **On Dec 30 one real Gmail connected and its choir came out. Finding a real reply has only been tested with a pretend Google.**

## Results and known limits

- Apart from that one Gmail in the browser, nothing here has met real mail, a real model, Box, WorkOS or Pinecone. On Dec 29 Fly.io's list of connectors had no Google Workspace for our account.
- The 3D hall and the game were checked in Chrome at computer and phone sizes, not on a real phone.
- The game is hidden on phones shorter than 820 pixels.
- Nobody has yet judged the newest sounds by ear.

The full list is in [docs/local-results.md](docs/local-results.md). For judges: [JUDGES.md](JUDGES.md).

## Where your words go

Text from mail that passes the code filters goes to the model through OpenRouter. Your spoken reply and the verses go to Deepgram. Recordings are never written to disk by Carol. If you connect Box, WorkOS or Pinecone to the private choir, Box gets one folder a night named with the date and two counts, WorkOS gets a line for each decision with a singer's number, and Pinecone gets eight numbers a night under the date. None gets a name, an address or a word of mail.

## Licence

Our own code is under the [MIT licence](LICENSE). It does not cover work by other people, which keeps its own terms: GSAP and three.js in `web/vendor`, the Inter and Style Script fonts, Remotion, the coding-agent notes in `.claude` (see `.claude/licenses`), and the sung clips in `cast/songs`, which follow CHiAKi's voice terms.

## Credits

Tune: "Good King Wenceslas", from 1582, public domain. Fonts: Style Script and Inter, SIL Open Font License (licences in `web/fonts`). The film still uses Merienda. Animation: GSAP 3.15.1, kept in `web/vendor`, free under its standard no-charge licence (gsap.com/standard-license). It is not open source. 3D: three.js, MIT licence, also in `web/vendor`. Film: Remotion, which has its own licence and is not open source.
