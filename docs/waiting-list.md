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

## When Sent spans several pages

For someone already singing, Carol checks the original conversation first. If you wrote back in a new thread, one verified reply there is enough. Carol stops searching as soon as it finds one. The event records the time of that reply. You may have sent an earlier one too.

When choosing new singers, Carol still reads all the results. It needs your latest reply to tell which messages are still waiting. If Gmail repeats a page token, the search stops with an error instead of looping. An interrupted search cannot by itself send someone home. You can retry.

Run `python3 -m unittest tests.test_waiting.Leaving` for the [invented mailbox checks](../tests/test_waiting.py). One test makes a second page unavailable. The check reads the original thread, searches Sent and opens the matching thread. It never needs the failing page. Another test repeats a token, checks that the singer stays, then retries with a real match in the invented mailbox.

## Known limits

- If your last message in a thread was a forward to someone else, the original sender is missed.
- Someone who writes from one address and is answered at another stays until you choose "Answered elsewhere".
- The model call goes through OpenRouter and has never been run for real.
- Precision and recall on real mail: not measured.
