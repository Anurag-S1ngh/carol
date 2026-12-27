# What is left

Checked on December 27, 2026 by reading the code against `docs/plan` and running it on Linux. The show, the waiting list, replies, the public stage and the deploy scripts are written and their tests pass. Two kinds of work remain.

## A. Can be done now, without any account

In order. One pull request each, tests first. Nothing here may send mail, need a key or reach a real service.

| # | Task | Done when |
|---|---|---|
| 1 | **A model outage must not cancel the night.** `verses.write` and `waiting.find` let an error from `ask` end the whole rehearsal. Confirmed: with the model down, `night.rehearse` returns `False` | With `ask` always failing, people already confirmed still sing, using stock verses. No new people are added, and the event log records the failure by type only. A Gmail failure still keeps last night's show |
| 2 | **Rehearse straight after the audition.** File 02 says the first rehearsal runs at once. Today, the stage door page says "at the next rehearsal", so a new owner waits until 04:30 | A "Rehearse now" button on the stage door page, home only. It uses the same lock, says so when a rehearsal is already running, and shows when it finishes. A test proves the public stage has no such route |
| 3 | **Finish the evidence page.** `/api/stage-door` returns `counts`, but the page never shows them. File 08 also asks who decided and which notes were sung | The page shows how many were waiting on day one and how many now, counting only replies found in Sent as answered. Each person shows who decided. Notes sung are shown, or left out with a reason in the pull request |
| 4 | **Make `bin/deploy` safe to run twice.** Fly.io documents that registering a service replaces the old one. It doesn't say the same for `fly sprites automations create`; it documents `automations update` | A second `bin/deploy stage` against the pretend `fly` succeeds when the automation exists, with no duplicate. Mark what still needs a real Sprite |
| 5 | **Keep the page checks.** They were done by hand and are only described in `docs/local-results.md` | One script plays the whole public show in headless Chrome at 1280 x 720 and 390 x 844, using only the keyboard and reduced motion: door, four typed replies, silence, no page errors. It is a development tool, not in `requirements.txt`, and runs in the GitHub check, whose machine has Chrome. If your session has no browser, let that check run it and say so |
| 6 | **Review security and access.** Mail text, uploads, visitor limits, keyboard, captions and contrast | Findings are fixed with a test, or listed in Known limits |
| 7 | **Bring the documents up to date.** README, JUDGES.md, `docs/local-results.md` | Every number matches a result in `docs/`. No claim about Sprites, Gmail or Deepgram that wasn't tried |

**Only if all of that is merged:** the printable programme, then the season recording. File 07 lists both as the first things to cut.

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
- **"Answer us" is hard to make out** with one to three singers. Try new words or a slower line, then ask listeners. A speech recogniser alone isn't enough
