# Rehearse past replies on the private Sprite

**Status** — Tested with invented headers. A live Gmail run on a private Sprite remains unverified. No real counts are published here.

You can check the departure rule without making a new draft or sending a test message. This check uses your existing private `carol-home` and the Python environment installed by `bin/step0 home`. It does not deploy Carol or change a schedule.

## Before you run it

1. On your own machine, sign in with `fly auth login`. Use the Fly organization that owns your private Sprite. Replace `ORG` below with its slug.
2. Run `fly sprites info carol-home --org ORG`. Check that the URL requires Sprite authentication and there are no public services. Keep the public stage separate. Never fork a machine that has had access to mail.
3. In the [Fly connectors dashboard](https://fly.io/dashboard), check whether your organization offers Google Workspace. Follow [Fly’s connector instructions](https://docs.fly.io/sprites/sprites-2/connectors) and [Google’s setup](https://developers.google.com/workspace/gmail/api/guides/configure-mcp-server). Use your own Google account. Restrict access to the private home Sprite with a name prefix and a unique matching label. The public stage must have no access. Keep credentials in the connector.
4. Run `fly sprites connectors find google_workspace -s carol-home --org ORG`. Confirm the match is connected and supports the [Gmail self-mode endpoint](https://developers.google.com/workspace/gmail/api/reference/mcp) at `gmailmcp.googleapis.com/mcp/v1self`. Check the same query on your public stage and confirm it cannot connect. If using the existing custom connector path, also check the exact Gmail host on both machines. Stop if you cannot confirm the route or access isolation. The browser’s metadata grant and a separate ChatGPT Gmail connection do not authorize the Sprite.
5. Run `python3 bin/replay_mail.py ORG --check-only --also-stage carol-stage`. This checks the private URL and the connector lists on `carol-home`, the current public stage (`carol`) and the older `carol-stage`. Reading the lists can wake those machines. This step makes no Gmail request. If your installation has only one stage, omit the extra flag. Set `CAROL_STAGE` if the primary public Sprite has another name. Repeat `--also-stage NAME` for any other public copies.
6. Run `python3 bin/replay_mail.py ORG --also-stage carol-stage` using the same stage names. The wrapper repeats the checks and stops if it cannot identify one Gmail gateway or if any public stage can reach anything except Deepgram or OpenRouter. It checks that the gateway route on the private Sprite still matches before requesting the Gmail tool list. It pipes five Python files into a temporary directory with port forwarding disabled. No repository history, credentials, local database or recordings are uploaded.

## Read the result

The command lists tools first and refuses a send-capable tool list. It searches up to 20 Sent threads by ID and requests metadata only. It looks for a message addressed to you and a later direct reply you sent to its author after 3–365 days. It skips drafts, trash and spam, and uses at most one pair per thread. It never asks for a body or calls a model.

For each pair Carol puts a singer in a fresh in-memory database. It replays the incoming message alone, then both messages, then checks again. The output has four counts.

| Field | Meaning |
|---|---|
| `threads` | Distinct conversations inspected |
| `stayed_before` | Singers still present before the selected reply |
| `left_after` | Singers who left when the selected reply appeared |
| `stayed_closed` | Closed waits that stayed closed on the next check |

A zero-match sample is inconclusive and exits unsuccessfully. A failed read or transition stops the run. The last three counts match on a successful run because each pair must pass all three checks. The selection and departure steps share the same direct-recipient rule. This checks state transitions on historical data. It cannot measure detection accuracy, prove a fresh reply, or demonstrate a scheduled wake.

Keep Fly output private. If you publish results, share only the date, code revision and aggregate counts after checking them. Run `python3 -m unittest tests.test_replay tests.test_replay_command tests.test_replay_transport` for the offline controls. The older `bin/step0 mail` check creates a draft and is separate.
