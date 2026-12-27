# 02. Product specification

## Who it is for

Someone who put off a few personal replies, let them become embarrassing, and now avoids the inbox because of them. Not someone with 4,000 unread newsletters. Carol cares about **people**, not email.

**The one job:** get you to answer the people you have been avoiding.

## The daily loop

1. **Night.** The Sprite wakes on a schedule. Code finds who is still waiting. New singers audition, answered ones are gone, everyone rehearses.
2. **Morning.** You open your private link. The doorbell rings. The choir performs.
3. **Answer.** You pick a singer, hold the button and say what you want to tell them. The agent drafts it in your words.
4. **Send.** You check the draft in Gmail and press Send yourself.
5. **Bow.** Code finds the sent reply. The singer bows and leaves mid-song. The refrain gets thinner.
6. **Silence.** When the last one leaves, there is snow, a closed door and no sound.

## Cast

- **Singers.** One per waiting person, up to four on stage. Anyone else waits "in the wings" and is counted on screen.
- **Aunt Marzipan.** A gem-covered fruitcake who conducts and introduces each singer. She is rude about you, never about them.

## Rules the product never breaks

| # | Rule | Enforced by |
|---|---|---|
| R1 | Carol never sends mail | It calls only Gmail's self-mode address, which has no send tool. The connector's path rule should block the rest |
| R2 | A singer leaves only when a sent reply is found, or you choose to let them go | Code, never the model |
| R3 | Every singer has a reason you can see | A quote copied from the message. Code checks that it really appears there |
| R4 | Real names and messages never reach the public stage | Separate Sprite with no mail connector |
| R5 | Bad singing depends only on days waited | A fixed table in code |

## Screens

### 1. The Door (home)

A front door in falling snow, knitted border, doorbell button, count of voices behind it. Tap to open. Browsers block sound until a tap, so the doorbell also unlocks audio.

### 2. The Performance

Singers on the step in their sweaters. Aunt Marzipan introduces each one. Each sings a solo, then all sing the refrain. A caption shows every word. Under each singer: first name, days waiting, "Answer them".

### 3. The Reply

Hold to talk, up to 60 seconds. Show the transcript, then the draft. Buttons: **Open draft in Gmail**, **Say it again**, **Edit**.

### 4. The Bow

"Checking your sent mail." Then the singer bows, their part drops out of the refrain, and the count falls by one.

### 5. The Stage Door (proof)

A plain backstage page. For each singer: why they were picked, the quote, days waiting, pitch error, notes sung, and why they left. Also the rehearsal log and which connectors were called.

### 6. Let Them Go

Some messages should not be answered. "Let them go" removes a singer kindly and logs it as *let go*, never as *answered*. "Not a person" fixes a mistake.

### 7. The Public Stage

Same show with an invented cast. No sign-in. A visitor answers one singer by voice or by typing, sees a mock Sent folder, and hears one part drop out. A banner says the cast is invented.

## First run

1. Connect Gmail through the Fly.io connector.
2. The agent proposes up to ten people. You confirm or reject each. This is the **audition**, and it stops an embarrassing mistake on the first morning.
3. First rehearsal runs at once.

## Scope

**Must have**

- Waiting list from real Gmail, with audition
- Solos and refrain with four parts
- Voice reply to Gmail draft
- Singer leaves after a verified reply
- Nightly rehearsal on a schedule
- Public stage without sign-in
- Stage door page

**Good to have**

- Sweater generated from the message topic
- Morning programme as a printable, ugly leaflet
- Season recording

**Not doing**

- Sending mail, sorting the inbox, newsletters, unsubscribing
- Accounts for other users. The Google connection works only for its owner
- Phone calls, WhatsApp or mobile apps
- Real-time conversation. The Deepgram connector handles recorded audio only

## Acceptance tests

| # | Given | When | Then |
|---|---|---|---|
| A1 | A friend wrote 40 days ago, no reply | Night run | They appear with 40 days and a real quote |
| A2 | A newsletter arrived | Night run | It does not appear |
| A3 | You replied yesterday | Night run | They are gone, marked *answered* |
| A4 | A draft exists but is unsent | You tap "I sent it" | The singer stays |
| A5 | You press Send in Gmail | The page checks | The singer bows within 30 seconds |
| A6 | Six people are waiting | Performance | Four sing, "2 in the wings" is shown |
| A7 | Nobody is waiting | You open the door | Silence and snow, no error |
| A8 | A visitor is on the public stage | They try anything | No real mail can be reached |
| A9 | Deepgram is down | You open the door | Last night's recording still plays |
| A10 | You use only a keyboard, with sound off | Whole loop | Captions, focus order and typed replies all work |
