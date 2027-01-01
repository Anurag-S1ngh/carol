# What is left

Checked on December 27, 2026 by reading the code against `docs/plan` and running it on Linux. The show, the waiting list, replies, the public stage and the deploy scripts are written and their tests pass. What remains needs the owner: part B and the decisions at the end.

## A. Done without any account

Merged on December 27, one pull request each. Tests came first, except for task 3, whose tests were written together with the code. None of it has met a Sprite, real mail, Deepgram or a real model.

| # | Task | Now |
|---|---|---|
| 1 | A model outage must not cancel the night | People already confirmed sing stock verses. Nobody new is added. A Gmail failure still keeps last night's show |
| 2 | Rehearse straight after the audition | "Rehearse now" on the stage door page, at home only |
| 3 | Finish the evidence page | Day one against now, who decided, and each solo's notes. Refrain notes are left out: they change when someone leaves |
| 4 | Make `bin/deploy` safe to run twice | It keeps the schedule and its time zone, or stops before sending anything. It ran twice on a real Sprite on Dec 29 and left one schedule, with its time zone kept |
| 5 | Keep the page checks | `bin/check_page.py`, run by GitHub on every pull request |
| 6 | Review security and access | Findings and fixes are in [local-results.md](local-results.md) |
| 7 | Bring the documents up to date | This file, README, JUDGES.md and the results |

Also done on December 27, one pull request each. Details and what was measured are in [local-results.md](local-results.md).

| Pull request | What it does |
|---|---|
| 9, 10 | The printable programme and the season recording |
| 12 | Only mail with the person in To counts as answering them |
| 13 | Buttons can be tapped on a phone |
| 14 | The door says when Carol doesn't know, where it used to say "nobody is waiting" |
| 15 | The reply letter keeps your words, says why each person is there, and offers a first line |
| 16 | An ending: what to do next, and the Sent folder no longer covers the picture |
| 17, 18 | A leaving voice can be heard leaving. The band has a tuba, sleigh bells and an "Amen". **Nobody has listened to these** |
| 19 | Names written "Kapoor, Meera" |
| 20 | A picture and description when the link is shared |
| 21 | "Not waiting now" at the audition, so a friend can come back |
| 22 | Aunt Marzipan points to the easiest person to answer first |
| 24, 29 | A hall with depth: GSAP first, then WebGL behind the real buttons |
| 25, 32 | A trailer, then the full film that replaces it |
| 27, 28 | Box, for both choirs. WorkOS and Pinecone, for the private choir only. **Written, never run** |
| 30 | Conduct the refrain, a small game while the choir rests |
| 31 | The README with pictures |

Found and left alone: `bin/deploy` rehearses before it registers the service, so a failed first rehearsal leaves nothing running until you deploy again. `bin/step0` says it takes a checkpoint before the fork, but only runs the fork. Both need a real Sprite to try.

## B. Needs the owner

A cloud coding session can't do these. **They decide whether Carol can be submitted.** In order:

1. **Add a card to the Fly.io account.** On December 27, `fly sprites list` still answered `402`. It must be the account of the person who submits
2. Create a Deepgram account and key. Paste the key only into the Fly.io connector form
3. Run `bin/step0 home`, connect Deepgram, then `bin/step0 voice` and `bin/step0 stage`
4. Only then connect Google, for `carol-home` alone. See `docs/plan/10-SETUP.md`, part 5
5. Run `bin/step0 mail`, connect OpenRouter, then follow the order in `docs/submission.md`
6. Check the addresses marked as guesses in `docs/local-results.md`: OpenRouter, Google and, if you connect it, Box
7. Leave both Sprites alone for one real night and save the log
8. Ask a few people to listen. The sheet is in `docs/submission.md`
9. Done on Dec 29: MIT licence added, and the repo opened with its full history
10. Film, post on X, Bluesky, LinkedIn or Reddit with a short demo and tag @flydotio, then submit before midnight Pacific time on Friday, January 1. The live contest page was read on December 27. It allows more than one project

## Decisions for the owner

- **Listen to the new sound** (pull requests 17 and 18) on speakers and on a phone. If the tuba or bells are too much, they come out in one line each
- **Box, WorkOS and Pinecone, to enter their prizes.** The code is written and has never run. To turn each on:
  - **Box, for the public stage.** Use a new, empty Box account, never your own: the connector can read everything in it, and the stage is public
    1. In that Box, make a demo folder. Inside it, make a folder called "Wedding photos" with a few pictures you may share. Make the link to "Wedding photos" open to anyone who has it. Only put material intended for visitors in the demo folder.
    2. In the Fly.io dashboard, connect Box and allow only the Sprite called `carol`
    3. On the stage Sprite, put the numeric ID of the **parent demo folder** in `/home/sprite/carol/data/stage/box-public-folder`. Create the directory if needed. Copy the number after `/folder/` in Box. A missing, invalid or root ID disables all stage Box calls, including filing. Nightly count folders on stage go directly inside the demo folder.
    4. `git switch main && git pull && bin/deploy stage`. It rehearses at once, so there is no night to wait for
    5. The stage door page should say "Box · filed · looked, found 1 of 4". Answer Meera, and her letter should name the folder. A failed Box lookup clears old matches. To hide them before the next rehearsal, remove the setting. To revoke a link already seen, close it in Box.
  - Box for your own choir: connect your own Box to `carol-home` only
  - Connect WorkOS to `carol-home` only. In the WorkOS dashboard, first create these six audit log actions: `carol.singer.confirmed`, `carol.singer.answered`, `carol.singer.let_go`, `carol.singer.elsewhere`, `carol.singer.not_a_person` and `carol.choir.rehearsed`, with targets `singer` and `choir`. Carol files under the first organization WorkOS lists
  - Connect Pinecone to `carol-home` only. In Pinecone, first create an index with dimension 8 and the cosine metric, with no embedding model. An index has its own host, so check the connector's `usage_snippet` reaches that index, and fix the `[CHECK]` in `app/gateway.py` if the path differs. After two nights, the event log has a "Pinecone remembered" line with a date and a score
  - If one fails, the `event` table in `carol.db` gets "Box failed", "WorkOS failed" or "Pinecone failed", and the show still goes on. The stage door of the public stage shows the Box lines
- **GSAP and Remotion** are free to use but not open source. That matters for the licence you choose
- **Private choir's voice.** It still bends speech, which the owner called very bad on the public stage. CHiAKi has a Linux version that hasn't been tried on a Sprite, and one line took up to four minutes on a laptop
- **The small "Carol" title on phones** is hard to read over the hall. The fix is in `web/style.css`, which is yours
- **"Answer us" is hard to make out** with one to three singers. Try new words or a slower line, then ask listeners. A speech recogniser alone isn't enough
