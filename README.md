# Carol

**Every voice in this choir is someone you haven't answered. The longer you leave them, the worse they sing.**

Carol is a personal agent for a Fly.io Sprite. Overnight it finds people still waiting for your reply. You say yes or no to each at an audition. Then it gives them a verse and a dreadful sweater, and rehearses them in four-part harmony. You answer out loud, it drafts in Gmail, and you press Send. When code finds the sent reply, that singer goes home.

**Status: built and tested on a laptop and a Linux cloud machine only.** It has not yet run on a Sprite, with real mail, with a real model or with Deepgram. See [what was tried](docs/local-results.md) and [what blocks Step 0](docs/checks.md).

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

This is the design. None of it has run on a Sprite yet.

- It works at 04:30 and can sleep the rest of the time.
- Connectors hold the keys for Gmail, Deepgram and the model, so no key is on the machine.
- Your mail stays on one Sprite. The public demo is a different one, copied before mail is connected.

[bin/step0](bin/step0) and [bin/deploy](bin/deploy) set this up. They are tested against a pretend `fly`, not a real Sprite yet.

## How the choir sings

**The public choir** is sung ahead of time by [CHiAKi](https://chiaki.ch/en/character/chiaki), a free singing voice, in four disguises. `bin/sing_cast` writes the score and makes the clips in `cast/songs`. Those who waited longest are played back slightly out of tune, but still on the beat. Vocal: CHiAKi (DiffSinger).

**Your private choir** sings new lines every night, so for now it bends speech instead. Carol speaks each line, then the WORLD vocoder splits it into pitch, tone and breath. Code finds the syllables, places each on a note of the carol and stretches the vowels. A small band made in code plays underneath. Four recordings play as separate tracks, so one voice can leave while the rest carry on.

## Things I only learned by building it

- Stretching a sentence evenly over a tune sounds dreadful, and not in the funny way. Each syllable has to land on its note.
- Four singers must count the same syllables. One stray "n" turned "answer us" into mush.
- With six singers, a visitor could never reach the silence. Four is the right number.

## Results and known limits

See [docs/local-results.md](docs/local-results.md). For judges: [JUDGES.md](JUDGES.md).

## Where your words go

Text from mail that passes the code filters goes to the model through OpenRouter. Your spoken reply and the verses go to Deepgram. Recordings are never written to disk by Carol. If you connect Box, WorkOS or Pinecone to the private choir, Box gets one folder a night named with the date and two counts, WorkOS gets a line for each decision with a singer's number, and Pinecone gets eight numbers a night under the date. None gets a name, an address or a word of mail.

## Credits

Tune: "Good King Wenceslas", from 1582, public domain. Font: Merienda, SIL Open Font License (`web/fonts/OFL.txt`). Animation: GSAP 3.15.1, kept in `web/vendor`, free under its standard no-charge licence (gsap.com/standard-license). It is not open source.
