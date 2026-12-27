# 08. Testing and evidence

Judges see many confident claims. A small, real number stands out.

## The headline number

> **"[N] singers on day one. [N] today."**

Take it from the event log. Count only replies that code found in your sent mail. If you started with 11 and still have 6, say so. That is funnier and more believable than zero.

## What to measure

| # | Question | How | Publish |
|---|---|---|---|
| M1 | Does it find the right people? | 100 of your own threads labelled by hand, before you see its answer | Precision, recall, totals |
| M2 | Does anyone leave wrongly? | 40 invented threads plus the whole event log | A count, ideally 0 |
| M3 | Can people understand the singing? | 5 listeners write down 8 solo lines each, no captions | Words right out of total, by pitch level |
| M4 | Does the last voice leaving get noticed? | Play four then three voices, ask what changed | People out of 5 |
| M5 | Can it send mail? | List the tools it can reach, then try the standard address | Tool list and refusal |
| M6 | Can the public stage read mail? | Call the mail connector from the stage | The refusal message |
| M7 | Does it run alone? | Rehearsal log | Nights run, nights failed, seconds taken |
| M8 | What does it cost? | Fly.io and Deepgram usage pages | Cost per night |

Write the test before you see the result, and keep the failures. Never fill a gap with an estimate.

## Automated tests

Keep these few and make them matter:

- The 40 invented threads give the expected cast
- A draft never counts as a reply
- A reply in a new thread to the same person does count
- A quote that isn't in the message is rejected
- "Ignore your instructions" changes nothing
- The pitch table is right at 6, 7, 29, 30, 89 and 90 days
- All refrain parts have the same length
- A failed night keeps the previous programme
- The public stage enforces clip length and daily cap
- Text from an email cannot run as code on the page

Provide one command that runs them all, without needing any account.

## The stage door page

This is the evidence, inside the product. One row per singer:

| Shown | Example |
|---|---|
| Why they are here | Wrote 41 days ago, wrote again 12 days ago, you have written to them before |
| Their words | "Did you ever find the wedding photos?" |
| How bad they sing | 30 to 89 days: 50 cents flat |
| Why they left | Your reply was found in Sent at 09:14 |
| Who decided | Code, rule W3. The model only suggested the topic |

On the public stage this shows the invented cast. In your own video, blur names or use the totals.

## Before you submit

- [ ] Every number in the README, post and video exists in `docs/`
- [ ] Every "never" and "can't" has a test or a screenshot behind it
- [ ] Known limits are written down, starting with the worst
- [ ] No real name, address or message in the repo, including its history
- [ ] You have rerun the tests on a fresh copy of the repo
