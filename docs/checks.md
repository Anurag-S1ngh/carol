# Step 0 checks

**Dec 29:** Fly.io access works. `bin/step0 home` made the private Sprite `carol-home`, installed the tools and ran the tests there: 167 ran, 1 skipped because it needs the git repo, 0 failed, 45 seconds. No connector is attached yet. The first upload was refused as too big (34 MB, HTTP 413), so the film, the README pictures and the coding-agent notes are now left out.

`bin/deploy` now holds the service, nightly schedule and public link steps, tested only against a pretend `fly`. By Fly.io's documentation and the source of `flyctl`, a second deploy changes the nightly schedule and doesn't add one. It can't move it to another time zone, so `bin/deploy` checks that first.

Gate 0 is **not passed**. It needs all three checks below.

| Check | Status on Dec 29 |
|---|---|
| Gmail self mode through the connector | Not run. `bin/step0 mail` is ready. Needs the Google connector |
| Voice test on a Sprite with Deepgram voices | Not run. Needs the Deepgram connector |
| Scheduled command wakes a sleeping Sprite | Not run yet |

**What they wait for:** the owner connecting Deepgram. The scheduled wake-up needs nothing more.

**Gmail is blocked on this account.** On Dec 29 the dashboard listed 137 connectors and Google Workspace was not one of them. Custom MCP can't replace it: its form takes no client ID, and Google's login publishes no way for an app to register itself. OpenRouter is listed.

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
