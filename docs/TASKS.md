# What is left

Checked on December 27, 2026 by reading the code against `docs/plan` and running it on Linux. The show, the waiting list, replies, the public stage and the deploy scripts are written and their tests pass. What remains needs the owner: part B and the decisions at the end.

## A. Done without any account

Merged on December 27, one pull request each. Tests came first, except for task 3, whose tests were written together with the code. None of it has met a Sprite, real mail, Deepgram or a real model.

| # | Task | Now |
|---|---|---|
| 1 | A model outage must not cancel the night | People already confirmed sing stock verses. Nobody new is added. A Gmail failure still keeps last night's show |
| 2 | Rehearse straight after the audition | "Rehearse now" on the stage door page, at home only |
| 3 | Finish the evidence page | Day one against now, who decided, and each solo's notes. Refrain notes are left out: they change when someone leaves |
| 4 | Make `bin/deploy` safe to run twice | It keeps the schedule and its time zone, or stops before sending anything. **Still needs a real Sprite** |
| 5 | Keep the page checks | `bin/check_page.py`, run by GitHub on every pull request |
| 6 | Review security and access | Findings and fixes are in [local-results.md](local-results.md) |
| 7 | Bring the documents up to date | This file, README, JUDGES.md and the results |

Also done: the printable programme and the season recording.

## B. Needs the owner

A cloud coding session can't do these. **They decide whether Carol can be submitted.** In order:

1. **Add a card to the Fly.io account.** On December 27, `fly sprites list` still answered `402`. It must be the account of the person who submits
2. Create a Deepgram account and key. Paste the key only into the Fly.io connector form
3. Run `bin/step0 home`, connect Deepgram, then `bin/step0 voice` and `bin/step0 stage`
4. Only then connect Google, for `carol-home` alone. See `docs/plan/10-SETUP.md`, part 5
5. Run `bin/step0 mail`, connect OpenRouter, then follow the order in `docs/submission.md`
6. Check the two addresses marked as guesses in `docs/local-results.md`: OpenRouter and Google
7. Leave both Sprites alone for one real night and save the log
8. Ask a few people to listen. The sheet is in `docs/submission.md`
9. Choose a licence, decide about the email address in the commits, and make the repo public
10. Film, post, and submit by December 31. One entry per person

## Decisions for the owner

- **Private choir's voice.** It still bends speech, which the owner called very bad on the public stage. CHiAKi has a Linux version that hasn't been tried on a Sprite, and one line took up to four minutes on a laptop
- **Who counts as answered.** Any mail you send with a waiting person in To or Cc sends them home, even if it is about something else. Should Cc count?
- **The small "Carol" title on phones** is hard to read over the hall. The fix is in `web/style.css`, which is yours
- **"Answer us" is hard to make out** with one to three singers. Try new words or a slower line, then ask listeners. A speech recogniser alone isn't enough
