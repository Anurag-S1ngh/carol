# What was tried without a Sprite, Dec 26 and 27

**What has since run on a Sprite is in [checks.md](checks.md).** What has met a real inbox is under [One real inbox](#one-real-inbox-dec-30). The rest of this page is from before.

Steps 2 to 7 were built before Gate 0 passed, with the owner's agreement. **No gate has passed.** Nothing here ran on a Sprite, with real Gmail, with Deepgram or with a model. Voices were macOS stand-ins on the laptop and `espeak-ng` on Linux.

| Acceptance test | Without a Sprite | Still needed |
|---|---|---|
| A1 waiting friend appears | Yes, invented mail | Real Gmail |
| A2 newsletter stays out | Yes, invented mail | Real Gmail |
| A3 answered person is gone | Yes, invented mail | Real Gmail |
| A4 unsent draft keeps them | Yes, invented mail | Real Gmail |
| A5 leaves after you press Send | Yes, with a pretend Gmail. The page checks when you press "I sent it", and every 15 seconds for five minutes after you open the draft | Time it with real Gmail |
| A6 four sing, two in the wings | Yes | |
| A7 nobody waiting | Yes | |
| A8 stage can't reach mail | The stage has no mail routes, and refuses to start if given mail | Done on Dec 29: [stage-refusal.txt](stage-refusal.txt) |
| A9 speech service down | The last programme stays up in tests. With the model down, people already confirmed still sing | A real outage or a blocked connector |
| A10 keyboard only, sound off | Yes, in headless Chrome at 1280 x 720 and 390 x 844 with reduced motion. GitHub repeats it on every pull request | A person using a screen reader |

Also tried: Chrome at eight window sizes from 320 x 568 to 1920 x 1080 (at 320 x 568 you must scroll to reach the bell), and a fake microphone as far as the point where Deepgram would be called.

A rehearsal for the four invented singers took 28 seconds with new speech and 9 to 17 seconds when some or all of it was saved. That was on the laptop, before their singing was recorded ahead. With the recorded singing it took about 2 seconds on a Linux cloud machine.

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

### Fourth round, Dec 27: measured, not heard

Loudness was measured with ffmpeg on a Linux cloud machine. **Nobody has listened to these changes**, and no speech recogniser was run on them.

| | Before | After |
|---|---|---|
| Solos, in LUFS. Aunt Marzipan's stand-in voice is about -21.3 | -23.8 to -24.4 | -21.1 to -21.7 |
| Loudness drop when one of four leaves: Ines, Meera, Gus, Tomas | 0.5, -0.7, -0.5, -0.1 LU | 3.3, 1.1, 1.6, 2.3 LU |

Before, the chorus got slightly louder as three of the four singers left, because its later notes are louder. Now each voice comes from where its singer stands, the leaver steps forward for a moment and then fades, and the band swells a little when the last one goes. Skip fades out, where it used to cut. The exit figures are simulated from the files; only the left to right placing was checked in Chrome. Meera's exit is still the weakest.

The band gained what a measurement showed was missing: the note that makes its D chord a happy one (it was absent, at -61 dB, and is now at -11 dB), a tuba, sleigh bells in the chorus only, and a last chord that rings for one second. When the last singer leaves, the band plays a two-chord "Amen", captioned, and then there is silence. The tuba and bells keep under 1% of their power between 1 and 4 kHz, where the words are. Nobody has listened to this either.

## Page checks, Dec 27

`bin/check_page.py` now does the first of these by itself, for every pull request: the whole show by keyboard, at two sizes. It took 127 seconds on a Linux cloud machine. Two copies were broken on purpose, one with no focus ring and one with a missing caption, and it failed on both. It can't hear, so it says nothing about the sound. The rest were done by hand:

- Keyboard only, reduced motion, headless Chrome at 390 x 844 and 1280 x 720: door to silence, no page errors. Run again at 1280 x 720 after the redesign, with the same result, and again with the new singing clips.
- A demo recording showed the caption scrolling out of view on laptops while people sang. Fixed. The caption is now in view during every solo at eight window sizes.
- The button bar used to cover the answer buttons on short windows. Fixed: while a singer performs, every answer button is clear of the bar at 1280 x 720, 1728 x 1000, 844 x 390, 390 x 844, 390 x 800, 390 x 640 and 360 x 740. On the shortest phones the reply letter still scrolls.
- After the hall, spotlight and letter were added, the keyboard-only run at 1280 x 720 reached the ending with no page errors.
- The scenery was repainted: a snowy night outside and a ballroom inside (`web/scenery.js`). This departs from the design guide, which asks for everything knitted. The door and the sweaters are still knitted. The keyboard-only run at 1280 x 720 still reaches the ending with no page errors, and the answer buttons are clear of the bar at 1280 x 720, 1728 x 1000, 844 x 390, 390 x 844 and 360 x 740.
- The words, buttons and stage door were restyled in one font, Merienda (SIL Open Font License, in `web/fonts`). Buttons are flat, and the front page words sit in the sky instead of in boxes.
- Painting a scene takes about a third of a second on an M1 laptop, and up to 0.8 seconds the first time. It happens once per scene, and again if the window or page changes size. An older phone will be slower. Not measured.
- Once, at 390 x 844, the page measured wider than the phone. It did not happen again. Anything past the side is now clipped, and three more runs were clean.

## Security and access review, Dec 27

All of this ran against a pretend Gmail and pretend voices. Fixed, each with a test unless it says otherwise:

- One message with a missing sender or a strange date ended every night, and so did one deleted thread. That thread is now skipped and logged. If a sent reply can't be read, that person stays and the others can still leave.
- A sender whose name was only a comma, a space or invisible characters broke the stage door page and the night. They are now called "Someone".
- A small sound file could make the public stage use 673 MB of memory. The same file now stays under 200 MB, and at most four recordings are opened at once.
- A visitor over the limit could still make the stage open recordings. The limit now comes first, and unreadable recordings don't use up the day's 200.
- One visitor could use up the day's pretend replies and keep everyone else from the ending.
- What visitors typed was kept for ever.
- Thirty senders the model turned down could take every question, every night, so a friend was never asked about. A "no" is now remembered.
- Three things could each end a night: an empty answer from the model at the wrong moment, a verse in letters an English voice can't read, and a line with a single loud syllable.
- Someone you let go at the very moment the choir was being cast could get stuck on stage.
- Strange JSON from a visitor gave a server error. It is now refused politely.
- Captions were announced twice, because the page rewrote each line to light up its words. `bin/check_page.py` now fails if a line is announced twice.
- "Hold to talk" ignored the press a screen reader sends. Tried by hand in Chrome with a pretend microphone, along with the mouse, Space and Enter. No automatic test.
- After an audition the keyboard focus was lost. It now goes to the next person. Tried by hand. No automatic test.

axe-core 4.14.1 found no other WCAG 2.2 A or AA problems on the door, a solo, the reply letter and the stage door page, at 1280 x 720 and 390 x 844. It couldn't judge text over pictures, so contrast was measured from the pixels behind each line on the same screens.

## The reply letter, Dec 27

Tried by hand in Chrome with the pretend inbox and a pretend microphone, at 390 x 844. Two server tests cover the first two points; the rest has no automatic test.

- "I sent it" from a second tab used to answer "Nobody by that name is waiting". It now says they left.
- The letter says why each person is here, from the same signals the stage door shows.
- If you sent the reply in Gmail and came back later, the singer stayed until the night run. The door now looks once when the page loads.
- Closing the letter erased your words. They are kept until you reload the page.
- Closing the letter while the browser asked about the microphone left it on. It is now switched off.
- Three fixed first lines can start a reply. No model writes them.
## Box and WorkOS, Dec 27

Two optional record keepers for the private choir, in `app/partners.py`. Each runs only after a good night at home, and only if its connector is there. The public stage never calls them.

- **Box:** a folder called "Carol box office", and inside it one folder a night, such as "2026-12-27 - 3 singing - 1 answered".
- **WorkOS Audit Logs:** one event for each decision: who decided (you or code) and which singer number. Each event carries its own key, so none is sent twice.
- Tests use a pretend Box and a pretend WorkOS. They check that no name or mail text is in anything sent, that a refusal is logged by the kind of error only, and that the night still succeeds.
- How to call a connector was read from Fly's own docs on GitHub (`superfly/sprites-docs`). The Box and WorkOS request shapes were read from their API references. **Nothing was sent to either service**, and I did not confirm that Sprites offers a Box or a WorkOS connector.

## Pinecone, Dec 27

A third optional record keeper in `app/partners.py`, with the same rules as Box and WorkOS: only after a good night at home, only if its connector is there, never from the public stage.

- **What is sent:** one vector a night, with the night's date as its id. It has eight numbers: the share of singers who have waited under 7 days, 7 to 29, 30 to 89, and 90 or more; how far off the note they sing on average; the longest wait; how many sing; and a 1 if nobody sings. The eight are scaled to length 1. With it go two counts: how many sing and the longest wait in days. No name, topic, verse or address is sent. The only text is the date.
- **What comes back:** Carol asks for the two nearest nights, skips tonight, and logs "Pinecone remembered" with the other night's date and its score. Only a date and a number can reach the log, whatever Pinecone answers.
- The same night run twice writes over itself, because the id is the date.
- Tests use a pretend Pinecone. They check that nothing is called unless it is connected, that the stage never calls it, that every string sent is the date, that the vector has eight numbers, that a refusal is logged as "Pinecone failed" with the kind of error only, and that the night still succeeds.
- The request shapes (`/vectors/upsert`, `/query` and the `X-Pinecone-Api-Version: 2026-07` header) were read from Pinecone's docs. **Nothing was sent to Pinecone**, and I did not confirm that Sprites offers a Pinecone connector. Fly's connector docs on GitHub do not name one.

## The 3D hall, the game and the film, Dec 27

- **The hall** (`web/hall.js`) is drawn in WebGL with three.js, behind the real buttons and captions. If WebGL is missing, fails or is too slow, the flat picture comes back. Reduced motion never loads it. It stops drawing in a hidden tab.
- **Speed**, middle value of the time between frames in Chromium with no graphics card: door 28.5 ms and hall 21.5 ms at 1280x720; door 23.8 ms and hall 16.7 ms at 390x844, where the page had lowered its own resolution. The flat page took 16.7 ms.
- **The game** (`web/conduct.js`) was played to the end in Chrome at 1280x720 with keys and 390x844 by tap, with and without reduced motion. It talks to no server.
- **The film** is cut from recordings of the local stage. The music measured -16.1 LUFS before the film was rendered.

## Two fonts, Dec 30

- Headings are now in Style Script and everything else in Inter, instead of Merienda for both. A visitor downloads 79 KB of fonts, where it was 226 KB. Names with letters outside Western European add 85 KB. The film and the pictures in the README still show Merienda.
- Buttons, cards, the notice and the bottom bar were tidied. On a phone held sideways the conducting game is hidden, because the bottom bar covered it.
- In Chrome at 1210 x 700, by keyboard alone with reduced motion, the show reached the silence with no page errors. The three pages fit at 1280, 390 and 320 wide. Not seen in Safari, in Firefox or on a real phone.

## The entry screen, Dec 30

- One main button. "Connect your email" is now a quiet link under it. The voice credit moved to the stage door page. The line that says the choir is invented is part of the text at the door, and still at the top during the show.
- The street is drawn in the same ink and colours as the door. The door has 27 baubles, not 36, and one bow, not two.
- Checked in Chrome on one Mac, at 1440 x 900, 1280 x 800, 1024 x 768, 768 x 1024, 390 x 844, 360 x 740 and 844 x 390. The lowest text contrast against the pixels behind the letters was 5.6 to 1. The snow moves, so this is two moments, not every moment. Nothing moves when the choir is counted. At 200% zoom nothing is cut off. With reduced motion two pictures 1.7 seconds apart were the same.
- Not checked: Safari, Firefox, a real phone, a screen reader, or whether a stranger knows what to press in five seconds.
- The sound button shows "Sound on" but its name for a screen reader is "Mute". Someone who uses voice control has to say "Mute".

## Paper and cloth, Dec 30

- The buttons, cards and bar lost their icons, gradients, pills and big round corners. Main buttons are stitched cloth labels, the rest is plain paper. `/connect` is now one letter.
- Checked in headless Chrome only: page widths 1280, 390 and 320, a full game at 1280 and 390, and a keyboard-only run with reduced motion at 1210. No page errors.

## Connect your email, Dec 30

- The public door has a second button. It opens `/connect`, a page of words that explains the private version and its setup. It had no form and never signed anyone in. Later the same day it was replaced: see "Connect your Gmail in the browser".

## A fireplace, Dec 30

- The middle window of the hall is now a fireplace with stockings, a wreath and a rug. The walls are darker wood and the trees have gold tinsel. All of it is drawn in `web/scenery.js`. No picture was copied in.
- The fire moves. With reduced motion, or without WebGL, it is a still picture.

## Depth and play, Dec 27

- The hall has depth. You walk in through the door, the choir steps out of the dark one by one and stands in an arc. The hall used to lean with your mouse or a tilted phone. The owner had that removed on Dec 29.
- The choir is an instrument. Tap a singer, or press 1 to 4, and they jump and sing one note of a D chord, as far off the note as they sing. The note is made in the browser. It only sounds between songs.
- All of it is decoration from `web/depth.js` and GSAP. With reduced motion, or if GSAP does not load, none of it runs and the page works as before.
- Seen in Chrome at 1280 x 720 and 390 x 844. `bin/check_page.py` passes, including the tap check on every button. Nobody has heard the poked notes.

## Start with the easiest, Dec 27

When more than one singer is left, Aunt Marzipan names the one who has waited least and that singer's button gets a gold ring. The reason: in one study (Aknin and Sandstrom, 2024), people who first practised by messaging current friends were more likely to then write to an old friend, 53% against 31%. Using that for overdue replies is our guess. Nobody has tested whether it helps here. Seen in Chrome at 1280 x 720 and 390 x 844.

## A kinder no at the audition, Dec 27

"No" at the audition used to mean "not a person", which keeps that address out for ever. A friend whose note needed no answer could never sing again. There are now two answers: "Not waiting now" closes that conversation only, and "Not a person" keeps the address out. Tested with an invented Gmail. Not tried on real mail.

## Link preview, Dec 27

The front page now has a title, a description and a picture for when its link is shared. The picture is the invented cast, taken from the local stage. Its address is `/share.jpg`, without the site's name, because the public address is not known yet. Some sites want the full address: put it in `web/index.html` after the first deploy. No preview was checked on a real site.

## The ending, Dec 27

- The pretend Sent folder covered the doorstep and the footprints. It now sits under the picture. Measured in Chrome at 1280 x 720, 390 x 844 and 360 x 640.
- On the public stage the ending asks "Who did you think of?" and offers a blank email in your own mail app, and a share button. Carol still sends nothing. The share button was not pressed on a real phone.
- At home the ending counts the replies code found.
- When someone leaves, the others watch them go, and there is a short pause before Aunt Marzipan speaks. Nobody has judged whether it is touching.

## The door tells the truth, Dec 27

The door used to say "Nobody is waiting for you" after a failed rehearsal, on the first run before any audition, and when only quiet letters were waiting. It now says which of those it is and links to the stage door. Eight cases were tried in Chrome with a made-up programme. Only the server's part has an automatic test.

## The printed programme, Dec 27

The stage door page links to a leaflet of this morning's show: who sings, their verse, how long they have waited, and a box to tick. Chrome made it into a one-page PDF on A4 and on US Letter, with the invented cast and with the pretend inbox. axe-core found no WCAG A or AA problems. It has not been through a real printer, and it was only tried in Chrome.

## The season recording, Dec 27

At home, the chorus is kept each time the choir changes, and joined into one recording on the stage door page. Tested with a different hum for each singer: the right voices are heard in each part, and the last part is the band alone. In Chrome, with the pretend inbox, four choirs made 40 seconds. It has not been tried over real nights. The recordings hold no names, but they stay in the data folder until you delete `data/season`.

## Connect your Gmail in the browser, Dec 30

Built and tested against a pretend Google. **On Dec 30 one real Gmail connected on the public site: it looked at 100 conversations, offered people, and their choir came out.** A second real Gmail showed that this was too few for a busy inbox: see [One real inbox](#one-real-inbox-dec-30). The visitor's browser asks Google for who and when, picks up to four people, and dresses them as the four recorded voices. `tests/gmail_rules.mjs` checks who counts as waiting. `bin/check_page.py` connects the pretend Gmail by keyboard, writes back to three people, and fails if our server is sent a name or an address.

What it can't do:

- It has no words to go on, so it can't tell a thank-you note from a question. You untick who doesn't belong.
- It reads your last 80 sent messages, up to 40 conversations you wrote in, and your inbox 100 conversations at a time. It can offer someone you answered long ago in another conversation.
- It only looks in the Primary tab. If that is empty, it looks in the whole inbox.
- Everyone gets one of four voices and four lines that fit anybody. Names are shown, not sung.
- Google shows a warning, because it hasn't reviewed the app. At most 100 people can ever sign in without that review.
- Google may refuse work and school accounts, and may limit or stop the app.

## One real inbox, Dec 30

One of us tried Carol on their own Gmail. It holds no names, addresses or words here, on purpose. The recorded mail stays private, so the second half can't be repeated by anyone else.

**In the browser, with live Gmail.** The live site first, then the fixed search from this repository on a laptop.

| | Newest 100 conversations only | With the conversations you wrote in |
|---|---|---|
| Conversations opened | 100, all from about one day | 140, of which 121 were still in the inbox |
| People offered | 0 | 6, waiting 22, 29, 48, 168, 313 and 357 days |

- Pressing "Look further back" eight times on the live site, to 900 conversations and Nov 5, filled the list, which holds 12. Most of them were strangers.
- Google slowed the search down 37 times. Carol waited and asked again, and every call was answered in the end: 223 for one search. It took a minute or more.
- Every request made while searching went to `gmail.googleapis.com`. None went to our server.
- Four of the six were chosen and sang, at 90, 50, 25 and 25 cents off the note.
- **Not answered:** `check()` was asked about all six. It said no six times.
- **Answered:** two people in that mailbox had been answered late, after 6 and 4 days. `waiting()` offered both of them as of just before the reply. `check()` then found each reply in live sent mail, and neither was offered as of just after it.
- Not seen: a reply sent while the choir was on stage.

**The private choir, on a laptop.** The code in `app/` ran on recorded answers from the same Gmail, read through a different Gmail connection. The model was Claude Sonnet 5.6, asked through Claude's own command line and not through OpenRouter. The voice was a stand-in. A script said "yes" at the audition.

- **Today's inbox:** 54 conversations. Code passed 6 to the model, the model turned down 5, and one person was left, waiting 48 days. The rehearsal took 28 seconds, with 72 calls to Gmail and one to the model for the verse. They hadn't been answered, and they stayed.
- **One old conversation, played back:** the clock was set to minutes before a real reply. The model said they were waiting, and was unsure if they were a person, so the audition asked "do you know this person?". They sang. The check before the reply let nobody go. The check after it marked them "answered", and nobody was left on stage.
- **Another old conversation:** the model said its writer was not a person. The owner had answered it. With that opinion overruled by hand, the reply was found in the same way.

## Not measured

- Whether anyone laughs, understands the words or notices a voice leaving
- Safari, Firefox and real phones, including how they record sound
- Cost of a night
- A night with real mail on a Sprite

## Known limits, worst first

- The path after the OpenRouter and Google connector addresses is a guess until it runs on a Sprite. The Box one may or may not already end in `/2.0`, so the code takes either.
- Box and WorkOS have never been called. WorkOS will refuse events until their six actions exist in its dashboard. The event's place is given as 127.0.0.1, because there is no visitor.
- Pinecone has never been called. Each index has its own host, so whether a Sprites connector reaches your index at `/vectors/upsert` and `/query` is a guess. Pinecone's docs call this vector API "legacy". It still works under version 2026-07.
- "Tonight sounds most like" is only written to the event log. No page shows it. Eight numbers are a rough sketch of a night, and two nights with the same waits score the same whoever sang.
- Pinecone may not have tonight ready when Carol asks straight after writing it. That is fine: Carol skips tonight anyway.
- Box gets folders, not files. The season recording is not uploaded.
- Nobody has listened to the Dec 27 sound changes: voices placed left to right, the leaver stepping forward, the tuba, the sleigh bells and the "Amen". They were measured, not heard.
- A programme made before the "Amen" existed is skipped past it by a check in the page. That path has no test.
- The night's date is taken in UTC. In India the 04:30 rehearsal is filed under the day before.
- A sender written as "Meera, PhD" would be called "PhD".
- The 3D hall has not been tried on a real phone, with a graphics card, or in Safari or Firefox. Under heavy load it can give up and show the flat picture for the rest of the visit. That was seen once.
- The conducting game is hidden on phones shorter than 820 pixels. Nobody has listened to it.
- GSAP, the animation library in `web/vendor`, is free to use but not open source. Check its licence before you choose one for this repository.
- The link preview picture has no site name in its address, because the public address isn't known yet. Some sites may not show it.
- The daily caps count recordings, not money. A new visitor id is free to make, so one person can use up a day's 200 recordings. Typing then still works.
- After 5,000 pretend replies in a day, new ones still send a singer home but aren't stored, so they vanish from the pretend Sent folder.
- At most four recordings are opened at once. A fifth visitor is told to try again or type.
- What visitors type on the public stage is kept on the stage until the day after next, then deleted by the next reply or recording. Nobody else can see it on the page.
- On a phone, the small "Carol" title over the hall has a contrast of 1.9 to 1 without its shadow. The guideline for large text is 3 to 1. It repeats the front page title. The fix belongs in `web/style.css`, which is part of the owner's redesign.
- Any mail you send with a waiting person in To counts as your answer to them, even if it is about something else. In Cc it doesn't, so a real reply that only copies them leaves them singing. You can then choose "Answered elsewhere".
- A trailing forward used to hide the original request. [Invented mailbox checks](waiting-list.md#when-the-last-message-is-a-forward) now cover this case.
- A message could talk the model into an odd verse, such as an invitation to call someone. Code blocks links, digits, money and a list of words, not meaning. It can only be sung for someone you said yes to.
- If Gmail no longer has a thread and your reply was in it, Carol can't find that reply. Use "Answered elsewhere".
- When the model says someone isn't waiting, Carol doesn't ask again until they write again.
- No screen reader has been tried. The page was checked with axe-core and with the presses a screen reader sends.
- Singers with similar voices may cross over each other in the harmony.
- "Answer us" and "answer me" are hard to make out with one, two or three singers. The caption is always shown.
- Syllables are counted from English spelling and found by loudness. An unusual word can put a line slightly off its notes.
- Sung captions light up word by word, timed from the score. Lower parts may be a fraction of a beat off. Aunt Marzipan's spoken captions still show a whole line at a time.

## Found in Box, Jan 1

Each night Carol lists the top of your Box and compares the names with what each singer asked for. Every word of the topic must be in the name. Only a unique match can appear in the letter. A button lets you add its open link to the draft.

- One whole night ran on a laptop against a pretend Box server: two folders made, two lists read, 2 of 4 things found. In Chrome, Meera's letter named the folder and its 4 files, and the button added the link once, not twice. A file without an open link was named, with no button. Gus, whose keys are not in any Box, had no line at all. It fits at 1280 and 390 pixels wide.
- Box is never sent a name, a topic or a search. It gets two kinds of call: list this folder, and make a folder.
- Carol never shares anything. She uses a link only if Box says that anyone who has it may open it, and only on a `box.com` address.
- **Nothing was sent to the real Box.** How its connector behaves on a Sprite is not known yet.
- Carol requests one listing of up to 1,000 items. If Box reports more items, omits the total or signals another page, Carol withholds all suggestions. A failed refresh clears the previous results.
- In simulated tests, reversing two matches changed nothing. Neither appeared in the letter. A single match for another singer still appeared. The public stage counts only eligible open links in its demo folder.
