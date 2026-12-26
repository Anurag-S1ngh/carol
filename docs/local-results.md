# What was tried on a laptop, Dec 26

Steps 2 to 7 were built before Gate 0 passed, with the owner's agreement. **No gate has passed.** Nothing here ran on a Sprite, with real Gmail, with Deepgram or with a model. Voices were macOS stand-ins.

| Acceptance test | On a laptop | Still needed |
|---|---|---|
| A1 waiting friend appears | Yes, invented mail | Real Gmail |
| A2 newsletter stays out | Yes, invented mail | Real Gmail |
| A3 answered person is gone | Yes, invented mail | Real Gmail |
| A4 unsent draft keeps them | Yes, invented mail | Real Gmail |
| A5 leaves after you press Send | Yes, with a pretend Gmail. The page checks when you press "I sent it", and every 15 seconds for five minutes after you open the draft | Time it with real Gmail |
| A6 four sing, two in the wings | Yes | |
| A7 nobody waiting | Yes | |
| A8 stage can't reach mail | The stage has no mail routes, and refuses to start if given mail | The connector's refusal, saved from the real stage |
| A9 speech service down | The last programme stays up in tests | A real outage or a blocked connector |
| A10 keyboard only, sound off | Yes, one full run in headless Chrome at 390 x 844 with reduced motion | A person using a screen reader |

Also tried: Chrome at eight window sizes from 320 x 568 to 1920 x 1080 (at 320 x 568 you must scroll to reach the bell), and a fake microphone as far as the point where Deepgram would be called.

A rehearsal for the four invented singers took 28 seconds with new speech and 9 to 17 seconds when some or all of it was saved.

## Singing, reworked Dec 27

The owner said the voices were very bad. Four changes: natural macOS voices in place of the 1980s robot ones, each syllable placed on its note, the choir moved down from G to D, and the refrain slowed from 8 to 10 seconds.

A speech recogniser (Whisper `base.en`) counted wrong words. "I'm" for "I am" counts as wrong.

| | Before | After |
|---|---|---|
| Eight solos, 73 words | 5 wrong | 3 wrong |
| "Answer me" sung by each of eight voices, 72 words | 13 wrong | 10 wrong |

The group line was then tried with four different groups of singers, at two, three and four voices: 7 of 108 words wrong, and 9 of 12 recordings fully right. In the show's own MP3 files, "answer us" was misheard with two or three singers left. The before and after voices differ, so this does not show which change helped most. No person has judged it yet.

## Page checks, Dec 27

- Keyboard only, reduced motion, headless Chrome at 390 x 844 and 1280 x 720: door to silence, no page errors. This ran before the layout fix below.
- A demo recording showed the caption scrolling out of view on laptops while people sang. Fixed. The caption is now in view during every solo at eight window sizes.
- On very short windows (390 x 640 and a phone on its side, 844 x 390) the button bar covers part of a singer's card, so you must scroll to answer.

## Not measured

- Whether anyone laughs, understands the words or notices a voice leaving
- Safari, Firefox and real phones, including how they record sound
- Cost of a night
- An unattended night

## Known limits, worst first

- The path after the OpenRouter and Google connector addresses is a guess until it runs on a Sprite.
- The daily caps count recordings, not money. A new visitor id is free to make, so one person can use up a day's 200 recordings. Typing then still works.
- Singers with similar voices may cross over each other in the harmony.
- "Answer us" is hard to make out with two or three singers. The caption is always shown.
- Syllables are counted from English spelling and found by loudness. An unusual word can put a line slightly off its notes.
- Captions show a whole line at a time, not word by word.
