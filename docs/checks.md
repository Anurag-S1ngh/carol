# Step 0 checks

**Dec 29:** Fly.io access works. `bin/step0 home` made the private Sprite `carol-home`, installed the tools and ran the tests there: 167 ran, 1 skipped because it needs the git repo, 0 failed, 45 seconds. The first upload was refused as too big (34 MB, HTTP 413), so the film, the README pictures and the coding-agent notes are now left out.

Later that day the owner connected Deepgram, for machines named `carol-` only. `bin/step0 voice` ran, `bin/step0 stage` forked `carol-stage` with no mail connected, and `bin/deploy stage` put the public choir on it. Each has a $2.50 monthly limit. The owner then opened `carol-stage` to everyone. `carol-home` stays private.

By Fly.io's documentation and the source of `flyctl`, a second deploy changes the nightly schedule and doesn't add one. It can't move it to another time zone, so `bin/deploy` checks that first.

Gate 0 is **not passed**. It needs all three checks below.

| Check | Status on Dec 29 |
|---|---|
| Gmail self mode through the connector | Not run. `bin/step0 mail` is ready. Needs the Google connector |
| Voice test on a Sprite with Deepgram voices | **Ran.** The three listeners are still needed |
| Scheduled command wakes a sleeping Sprite | Not proved yet. First due Dec 30, 04:30 in India, on `carol-stage` |

**Gmail is blocked on this account.** On Dec 29 the dashboard listed 137 connectors and Google Workspace was not one of them. Custom MCP can't replace it: its form takes no client ID, and Google's login publishes no way for an app to register itself. OpenRouter is listed.

## Voice test on a Sprite, Dec 29

Command: `bin/step0 voice`, with real Deepgram voices on `carol-home`.

```text
4 voices: loudest sample 0.60
3 voices: loudest sample 0.51
2 voices: loudest sample 0.49
solo aura-2-cora-en 0 cents: 29.6 cents from target
solo aura-2-juno-en 25 cents: 29.0 cents from target
solo aura-2-draco-en 50 cents: 29.0 cents from target
solo aura-2-zeus-en 90 cents: 32.4 cents from target
refrain soprano aura-2-cora-en: 22.4 cents from target
refrain alto aura-2-juno-en: 27.5 cents from target
refrain tenor aura-2-draco-en: 29.4 cents from target
refrain bass aura-2-zeus-en: 29.6 cents from target
speech 4.9s, singing and measuring 13.7s
```

The older laptop test below says 2 to 7 cents. The code changed since: it now adds vibrato and keeps some of the speaker's own waver. With both switched off, macOS voices on the laptop measure 1 to 2 cents. With them on, 23 to 30.

Deepgram then wrote down what it heard. This is one run and a machine, not the three listeners:

| Said or sung | Heard |
|---|---|
| Spoken: I am sorry I took so long, dinner on Friday sounds lovely | I am sorry I took so long. Dinner on Friday sounds lovely. |
| Sung in tune: I only asked you for the wedding photos | I'll ask you for the waiting for |
| Sung 25 cents off: You said you would call me back in October | You said you would call me back in October. |
| Sung 50 cents off: Are we still friends or should I stop asking | Are we still friends? Oh, should I stop asking? |
| Sung 90 cents off: I kept your casserole dish since the summer | I kept your casserole dish since the summer. |

## The public stage on a Sprite, Dec 29

- Its first rehearsal took 6 seconds: 0 calls to Gmail, 0 to a model, 9 to Deepgram.
- While it was private, a visitor who wasn't signed in was sent to Fly.io's login, at both of its addresses.
- After it was opened, the private routes tried (rehearse, draft, check, let go, audition) answered 403, and the database and `.git` answered 404.
- It could not reach Gmail. The refusal is saved in [stage-refusal.txt](stage-refusal.txt).
- Headless Chrome played the show to the silence by keyboard alone with reduced motion, through a private tunnel, with no page errors. The silence came more than 15 seconds after the last answer, which is longer than the script waits. The cause was not looked into.

- `bin/deploy stage` ran a second time and left one nightly schedule, not two.
- A first visit from India, one try each, before and after sending files compressed: 1,010 KB and a working bell in 2.9 seconds, then 331 KB and 2.5 seconds. A repeat visit takes under a second.

## Read in the documentation on Dec 26, not yet run

- Google lists two Gmail MCP addresses. `/mcp/v1self` has no `send_message`, `reply` or `forward`.
- `/mcp/v1self` **does** list trash, label, spam and `create_filter` tools. Path rules can't block single tools, so `app/gateway.py` allows only `search_threads`, `get_thread`, `get_message` and `create_draft`.
- The gateway forwards whatever path follows the connection ID. Whether the Google connector leads to `gmailmcp.googleapis.com` is still unknown.
- Allowed paths are exact, or a prefix ending in `*`. They are set through the API only.
- A fork copies the automations in its checkpoint, and the source's labels and settings at the time of the fork. So don't use labels to grant mail access.
- Deepgram `/v1/speak` takes at most 2,000 characters and can return 24 kHz `linear16`.

- A draft needs no recipient, so the mail check never handles an address.

## Voice test on a laptop

Command: `python bin/voice_test.py --mac`. Python 3.10, macOS, built-in macOS voices.
This shows that the code works. It says nothing about how Deepgram voices sound.

```text
4 voices: loudest sample 0.66
3 voices: loudest sample 0.43
2 voices: loudest sample 0.39
solo Moira 0 cents: 4.4 cents from target
solo Karen 25 cents: 5.1 cents from target
solo Daniel 50 cents: 7.4 cents from target
solo Fred 90 cents: 2.9 cents from target
refrain soprano Moira: 2.9 cents from target
refrain alto Karen: 4.2 cents from target
refrain tenor Daniel: 2.7 cents from target
refrain bass Fred: 2.0 cents from target
speech 5.8s, singing and measuring 13.0s
files in out/voice-test
```

"Cents from target" is the median over voiced frames, measured by the same library that does the singing.

Not measured: whether people can understand the words. That needs three listeners.
