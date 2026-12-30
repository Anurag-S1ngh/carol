# The waiting list

Built on Dec 26, before Gates 0 and 1 passed, with the owner's agreement. **Gate 2 is not passed**: it has met one real inbox and a real model on a laptop, on Dec 30, but not on a Sprite. See [One real inbox](local-results.md#one-real-inbox-dec-30).

- All 40 invented threads give the expected result. Their model answers are scripted, so this tests our code and says nothing about how well a model judges people.
- 14 key rules were broken on purpose, one at a time, to see if a test noticed. The first run caught 13. The test for extra model fields was weak and was fixed.

## Choices the plan left open

- A reply counts only if it was also **addressed to the person waiting**, in To. A copy (Cc) doesn't count. The owner chose this on December 27. A forward to someone else can sit in the same thread. This is stricter than file 04.
- "From you" means Gmail's `SENT` label. A sender's address can be forged.
- If the model says "no" to either question, that beats "unsure", and the person is left out.
- One singer per person, for the thread they have waited on longest.
- Two extra statuses: `quiet` (never sung) and `elsewhere` (answered by phone and so on).
- When the model says "no", that thread isn't asked about again until they write again. After an answer that makes no sense, others go first the next night.
- A thread that can't be read is skipped, and logged without its text. It doesn't end the night.
- Signal points only rank people. They never reject anyone.

## Known limits

- If your last message in a thread was a forward to someone else, the original sender is missed.
- Someone who writes from one address and is answered at another stays until you choose "Answered elsewhere".
- The model call goes through OpenRouter and has never been run for real.
- Precision and recall on real mail: not measured.
