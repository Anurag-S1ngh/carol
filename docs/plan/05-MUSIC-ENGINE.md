# 05. The music engine

## Method

1. Deepgram speaks the line.
2. The WORLD vocoder splits the recording into pitch, tone and breath.
3. Code throws the pitch away and writes a melody in its place.
4. The voice is put back together, singing.

It sounds like a sincere robot at a school concert. For this prize, that is an advantage.

## What we tested

A throwaway laptop test on Dec 24, using the basic `espeak-ng` voice, `pyworld`, and a small speech recogniser (Whisper `base.en`) as the listener. Four lines, 34 words.

| Test | Result |
|---|---|
| Plain speech, not sung | About 2 of 34 words wrong |
| Sung in tune | About 3 of 34 wrong |
| Sung 40 or 90 cents off | 1 of 34 wrong |
| Four voices, **different** words at once | Could not be understood |
| Four voices, **same** words | Refrain fully correct. Also correct with two voices |
| One voice alone on the refrain | "Answer us, answer us" was heard as "And sure, and sure" |
| Pitch accuracy | About 3 cents from the target note, median |
| Speed | 16 lines in about 15 seconds |

What it does and doesn't show:

- Being out of tune did not hurt the words. The core joke works.
- The last lone singer is the weak spot, and it is also the emotional peak. Slow that line down, pick the clearest voice and always show the caption.
- A small sample. The recogniser guesses from context, so people may find it harder.
- Deepgram's voices were not tested. **Repeat this on Dec 26 with real voices and three human listeners.**

## Shape of a performance

| Part | Length | What you hear |
|---|---|---|
| Doorbell | 2 s | Unlocks sound |
| Aunt Marzipan | 5 s | "Forty-one days, darling. Forty-one." |
| Solos | 6 s each | One line per singer, alone |
| Refrain | 8 s | Everyone, same words, in harmony |
| Total with four singers | About 40 s | Skippable at any time |

**Refrain:** *"Answer us, answer us, we are still waiting here."*

With one singer left, change it to *"Answer me, answer me, I am still waiting here."* That change is the saddest and funniest moment in the show.

## Tune

"Good King Wenceslas". The tune dates from 1582 and is in the public domain. Use your own arrangement and your own words, never a modern recording or arrangement.

Tested refrain, as MIDI note numbers, one per syllable:

| | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Word | An- | swer | us | an- | swer | us | we | are | still | wait- | ing | here | (hold) |
| Beats | 1 | 1 | 1 | 1 | 1 | 1 | 2 | 1 | 1 | 1 | 1 | 2 | 2 |
| Soprano | 67 | 67 | 67 | 69 | 67 | 67 | 62 | 64 | 62 | 64 | 66 | 67 | 67 |
| Alto | 62 | 62 | 62 | 62 | 62 | 62 | 62 | 60 | 59 | 60 | 62 | 62 | 62 |
| Tenor | 55 | 55 | 55 | 54 | 55 | 55 | 55 | 55 | 55 | 55 | 54 | 55 | 55 |
| Bass | 43 | 43 | 43 | 50 | 43 | 43 | 43 | 48 | 43 | 48 | 50 | 43 | 43 |

The test spread the notes evenly by beat and did not line them up with syllables, so the word row is a guide. Ask someone who sings to listen once.

**Better, if there is time:** run the spoken line through Deepgram's speech recognition, read each word's start and end time, and place notes on words. That also gives you karaoke captions.

## How bad should they sing?

Set by days waited and nothing else:

| Days waiting | Cents off | Sounds like |
|---|---|---|
| Under 7 | 0 | Hopeful |
| 7 to 29 | 25 | Slightly tired |
| 30 to 89 | 50 | Clearly hurt |
| 90 or more | 90 | A cat in a drainpipe |

100 cents is one semitone. Alternate sharp and flat between singers. Don't go past 90, because that is as far as we tested.

## Which voice sings which part

| Singers left | Parts |
|---|---|
| 4 | Soprano, alto, tenor, bass |
| 3 | Soprano, alto, bass |
| 2 | Soprano, bass |
| 1 | The melody, in that singer's own octave, and the refrain becomes "Answer me" |

In the test, each voice sang only its own part. Swapping parts is untested, so listen to every combination, and move a part by an octave if a voice sounds strained.

Give each person a fixed voice. When someone leaves, the others may need a new part, so **render every singer on every part they might take**. With four singers that is at most 16 short files.

Leaving must be instant. The page loads each voice as its own audio track, starts them together, and fades out the one who bows.

## Writing verses

The model writes one line per person. Code checks it before it is sung.

- 8 to 11 words, one sentence, plain and singable
- About their message, using one real detail
- Teases you, never them
- No surnames, addresses, money amounts or health details
- No words from a modern song

| Good | Bad | Why |
|---|---|---|
| "I only asked you for the wedding photos" | "User has an outstanding photo request" | Nobody sings that |
| "You said you would call me back in October" | "You are a terrible friend, you know" | Cruel, no detail |
| "Are we still friends or should I stop asking" | "Priya Sharma of 14 Hill Road is waiting" | Private details |

Keep ten stock verses for when the model fails twice.

## Audio checklist

- Trim silence, then set every voice to the same loudness.
- Export at one sample rate. Mixed rates cause drift.
- Every refrain part has exactly the same length.
- Leave headroom when mixing four voices, or it will distort.
- If a voice sounds like a kettle, pick another Aura-2 voice before changing code.
- Save the raw speech. Then a re-sing costs nothing.
