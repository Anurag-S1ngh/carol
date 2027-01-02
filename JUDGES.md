# For judges

**Status, Dec 30: the public choir is live on a Sprite: https://carol-cangg.sprites.app** Carol has met one real inbox, in the browser and on a laptop with a real model: [what happened](docs/local-results.md#one-real-inbox-dec-30). It has not yet read real mail on a Sprite. To run it yourself, follow "Try it on a Mac or Linux" in the [README](README.md).

Check the [13 public rehearsals](README.md#check-the-public-rehearsals) and starts at 04:30 on four consecutive mornings in India. The counters cover invented mail on the public Sprite.

Open the [live Stage door](https://carol-cangg.sprites.app/stage-door). Move the slider and try the four letters. Play the same verse at 3 days and at 120. Her sweater lights up as she goes off key. A draft, a Cc and a letter sent too early all leave Meera on stage. This runs the visitor's reply rule on invented headers. It needs no sign-in.

For a quick [practice scarf](README.md#collect-all-four-patches), choose **Tree** below Meera. Try **Cc Meera**, then **To Meera**. The first choice leaves her singing. The second knits the tree. The other patches test drafts, group recipients and the time of a reply. Collect all four to save a PNG. Repeating a range earns no extra patch. Try the [live puzzles](https://carol-cangg.sprites.app/stage-door#sampler) or [download the silent HTML](docs/media/Carol.html) with **Download raw file** and open it offline.

For the [reply scarf](README.md#knit-a-reply-scarf), answer all four invented singers on the local stage. Open **See the reply scarf** and save the PNG. Compare the 118-day snowflake with the five-day heart. The picture carries the waiting bands without names or exact days. The optional Gmail history uses only conversations already checked in your browser.

Choose **Knit this scarf** and **Print pattern**. Each patch becomes a 12-row chart. Compare the cream stitches to the snowflake in the picture. The printed pattern leaves out exact waits.

The [private Gmail rehearsal](docs/private-replay.md) checks historical replies in memory. We tested the controls offline. We have no live Sprite Gmail result to report.

Run `python3 bin/check_departures.py` to verify the private reply rule offline. The [saved report](docs/departures.json) covers 114 cases that must keep the singer and six that must let her leave. The Stage door also summarises rehearsal attempts and links to the full log.

One minute: ring the bell, answer Meera, and listen for the missing voice.

| Claim | Where | Check it |
|---|---|---|
| Box, WorkOS and Pinecone never get a name or a word of mail | [app/partners.py](app/partners.py) | `python -m unittest tests.test_partners` |
| It can't send mail | [app/gateway.py](app/gateway.py) | `python -m unittest tests.test_gateway` |
| Singers leave as "answered" only after a reply in sent mail | [app/waiting.py](app/waiting.py) | `python -m unittest tests.test_waiting` |
| A visitor can connect their own Gmail, and our server is told nothing. **Tried on a real inbox: six people waiting, two late replies found** | [web/gmail.js](web/gmail.js) | `python -m unittest tests.test_yours` |
| The public stage has no mail routes | [app/server.py](app/server.py) | `python -m unittest tests.test_server` |
| A failed model doesn't cancel the night | [app/night.py](app/night.py) | `python -m unittest tests.test_night` |
| A keyboard is enough to answer everyone | [bin/check_page.py](bin/check_page.py) | See the top of that file. It takes about two minutes |
| The stage won't go up if mail is connected | [bin/deploy](bin/deploy) | `python -m unittest tests.test_deploy` |
| Pitch depends only on days waited | [music/pitch.py](music/pitch.py) | `python -m unittest tests.test_music` |

`bin/test` runs all of them at once. They use invented mail, a pretend Gmail and a pretend `fly`. GitHub runs all of them on every pull request. What has not been tried for real is in [docs/local-results.md](docs/local-results.md).

## What the contest asks, and where Carol stands

Read from the live contest page, fly.io/hackmas, on December 27 and again on December 30. The page gives two rules and the prizes. It gives no scoring sheet, so the right-hand column is our own reading.

| The page says | Carol |
|---|---|
| Runs on a Sprite | Written for two Sprites, `carol-home` and `carol`. `carol` is live and public, and its first scheduled night ran by itself at 04:30 on Dec 30. It is a copy of `carol-stage`, which still answers at the old, longer address. `carol-home` has passed the tests but serves nothing yet |
| Uses at least one Sprites connector | Written for three: Google Workspace (Gmail in self mode), Deepgram and OpenRouter. No key is in the code. **Only Deepgram has been called through one.** It speaks and listens on the Sprite |
| A personal agent | It reads your own inbox each night and works out who you haven't answered. Tried on one real inbox, on a laptop |
| Built during Hack-mas | See the commit history |
| A link to the code, a demo and a sentence or two | The code is here. A 73 second film of the invented cast is made from [film/](film/README.md). A demo of the live site on its Sprite is recorded, for the entry's post |

| Prize | Why Carol might fit |
|---|---|
| Grand and second | One idea you get in a sentence, that works end to end, with the safety rules tested |
| Ugliest Sweater: "the most gloriously tacky agent anyone builds: interface, design, concept" | A choir in ugly sweaters that sings worse the longer you ignore someone. A talking cake conducts, in a 3D hall. You can poke the singers, or conduct them yourself |
| Deepgram | At home, every voice starts as Deepgram speech. A spoken reply is written down by Deepgram. The public choir's singing is CHiAKi, not Deepgram. **Speech and transcription both worked on a Sprite on Dec 29.** The private choir hasn't yet used Deepgram and real mail together |
| Box | At home Carol matches top-level Box items on the Sprite. The public stage skips Box unless you select a demo folder. Only matches with open links can appear there. For a single match you can add its open link to a draft. [Two possible matches](tests/test_partners.py) leave the suggestion out in either listing order. She also keeps a "box office": one folder a night, named with the date and two counts. **Written, never run for real.** Files aren't uploaded, because Box takes uploads on a second address that a connector may not reach |
| WorkOS | Every decision goes to WorkOS Audit Logs: who decided (you or code) about which singer number. It backs the claim that only code marks someone "answered". **Written, never run** |
| Pinecone | The private choir remembers what each night sounded like: eight numbers a night, made from how many sing, how long they have waited and how far off the note they are. Then it asks Pinecone which earlier night sounded most like tonight. No text is sent at all. **Written, never run** |

Built between Dec 26 and Jan 1: see the commit history. Before the event there was the idea, a written plan and one throwaway sound test. None of that test's code is used here.
