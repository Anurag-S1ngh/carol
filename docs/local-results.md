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

### Second round, Dec 27

The owner said the voices were still very bad and asked for better characters and a better door.

- **Voices.** The four singers' lines were recorded ahead with Chatterbox, an open voice model, on the laptop. Aunt Marzipan stays on the macOS voice Ava. The recordings copy the sound of built-in macOS voices, so `cast/voices/` is kept out of the repo. Don't publish them. The live show is still planned with Deepgram, which nobody has heard in this mix yet.
- **Music.** A harmonium and music box play under the choir, and the voices have a small echo. The band is its own track, so it plays on when a singer leaves.
- **Syllables.** Silences at commas now split a line before its syllables are found.
- **Bug fixed.** Stand-in speech was being saved under Deepgram's name, so a live night on the same machine could have used it. A test covers this now.

The speech recogniser heard the group line correctly with four, three and two singers (it wrote "we're" for "we are" with four). Three of the four solos were fully right, and "I only asked" was heard as "I'll ask". This is one listen to one show. Nobody has judged whether it sounds good.

### Third round, Dec 27

The owner said it was still very bad. The cause was the method: speech stretched into notes sounds buzzy, whichever voice speaks. The owner listened to a test clip from CHiAKi, a free singing voice, and liked it. The invented cast now sings with it.

- **One singer, four people.** All four are CHiAKi with its age and effort controls changed. They are not four different voices.
- **Made ahead.** `bin/sing_cast` made 17 clips on an M1 laptop. Only finished singing is in the repo, never the voice itself.
- **Out of tune by code.** Each clip is played back at a slightly wrong speed, set by the days waited, and still lands on the beat.
- **The cast no longer ages**, so the clips keep matching the numbers on the page.
- **Private choirs still use stretched speech.** CHiAKi has a Linux version. It has not been tried on a Sprite, and one line took from 14 seconds to 4 minutes on the laptop.

In the finished show, with the music on, the speech recogniser got three of the four solos fully right. "Outside, and you still have my keys" was heard as "beside them, you still have my kiss". The four-part chorus was heard as "Answer, bus, answer, bus, we are still waiting for you". With two or three singers "answer us" was often heard as "dance to us", and sung alone "answer me" was mostly misheard. The owner has not yet judged this finished version.

## Page checks, Dec 27

- Keyboard only, reduced motion, headless Chrome at 390 x 844 and 1280 x 720: door to silence, no page errors. Run again at 1280 x 720 after the redesign, with the same result, and again with the new singing clips.
- A demo recording showed the caption scrolling out of view on laptops while people sang. Fixed. The caption is now in view during every solo at eight window sizes.
- The button bar used to cover the answer buttons on short windows. Fixed: while a singer performs, every answer button is clear of the bar at 1280 x 720, 1728 x 1000, 844 x 390, 390 x 844, 390 x 800, 390 x 640 and 360 x 740. On the shortest phones the reply letter still scrolls.
- After the hall, spotlight and letter were added, the keyboard-only run at 1280 x 720 reached the ending with no page errors.
- The scenery was repainted: a snowy night outside and a ballroom inside (`web/scenery.js`). This departs from the design guide, which asks for everything knitted. The door and the sweaters are still knitted. The keyboard-only run at 1280 x 720 still reaches the ending with no page errors, and the answer buttons are clear of the bar at 1280 x 720, 1728 x 1000, 844 x 390, 390 x 844 and 360 x 740.
- The words, buttons and stage door were restyled in one font, Merienda (SIL Open Font License, in `web/fonts`). Buttons are flat, and the front page words sit in the sky instead of in boxes.
- Painting a scene takes about a third of a second on an M1 laptop, and up to 0.8 seconds the first time. It happens once per scene, and again if the window or page changes size. An older phone will be slower. Not measured.
- Once, at 390 x 844, the page measured wider than the phone. It did not happen again. Anything past the side is now clipped, and three more runs were clean.

## Not measured

- Whether anyone laughs, understands the words or notices a voice leaving
- Safari, Firefox and real phones, including how they record sound
- Cost of a night
- An unattended night

## Known limits, worst first

- The path after the OpenRouter and Google connector addresses is a guess until it runs on a Sprite.
- The daily caps count recordings, not money. A new visitor id is free to make, so one person can use up a day's 200 recordings. Typing then still works.
- Singers with similar voices may cross over each other in the harmony.
- "Answer us" and "answer me" are hard to make out with one, two or three singers. The caption is always shown.
- Syllables are counted from English spelling and found by loudness. An unusual word can put a line slightly off its notes.
- Sung captions light up word by word, timed from the score. Lower parts may be a fraction of a beat off. Aunt Marzipan's spoken captions still show a whole line at a time.
