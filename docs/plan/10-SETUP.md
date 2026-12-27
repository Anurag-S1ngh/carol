# 10. Setup, step by step

Follow this in Step 0 of file 07. The Fly.io commands follow the official docs as read on Dec 24, 2026. **None has been run for this project.** `[CHECK]` marks a detail the docs didn't settle.

Replace `my-org` with your Fly.io organization name.

## 0. One person owns everything

The entry, the Fly.io account, the Google account, the inbox and the public post must all belong to **the same person: the one who submits**. Google's setup lets only the account that made the client connect, and the story is about that person's own unanswered mail. The other person helps through the shared repo.

## 1. Accounts

| Account | What to do |
|---|---|
| Fly.io | Sign up and **add a card**. Without one, the $1 credit ends after 7 days and you can't create anything new. That could fall in the middle of the event |
| Deepgram | Sign up and create a project API key |
| Model | Create an Anthropic API key, or use Fly.io's managed OpenRouter connector, which needs no key of your own |

```bash
fly version          # needs 0.5.34 or later
fly auth login
fly sprites list -o my-org
```

## 2. Create the home Sprite and test the voice

```bash
fly sprites create -o my-org carol-home --skip-console
fly sprites exec -o my-org -s carol-home --timeout 10m -- sh -lc \
  'sudo apt-get update && sudo apt-get install -y ffmpeg python3-venv && \
   python3 -m venv ~/venv && \
   ~/venv/bin/pip install "setuptools<81" pyworld numpy soundfile fastapi uvicorn'
```

`[CHECK]` the package install. If `pyworld` has to compile, also install `build-essential` and `python3-dev`.

## 3. Connect Deepgram and the model

1. In the Fly.io dashboard, open the connectors page, choose the provider and paste the key there. Nowhere else.
2. Set **Name prefix** to `carol-` and keep **Allow all sprites** off.
3. Check the **Authorized Sprites** list, then save.
4. Use the **Gateway Playground** on that page to send one test request.

Then ask the Sprite what it can reach:

```bash
fly sprites connectors list -s carol-home
fly sprites connectors find deepgram -s carol-home --json
```

The answer includes the gateway address and an example call. Use those instead of guessing a path. Now run the voice test from file 05 with a real Deepgram voice.

## 4. Checkpoint, then fork the public stage

Do this **before** connecting Google.

```bash
fly sprites checkpoint create -o my-org -s carol-home --comment "audio tools, no mail"
fly sprites fork -o my-org carol-home --checkpoint v1 --name carol-stage
```

Use the ID that the first command prints if it isn't `v1`.

## 5. Connect Gmail

1. Open Google's personal setup page:
   `https://console.cloud.google.com/auth/overview/personal?apis=ws,wsmcp,tasksmcp&clientType=web&isAgent=true`
2. Keep the type as **Web application**.
3. Add this redirect address exactly: `https://api.sprites.dev/v1/oauth/google_workspace/callback`
4. Check that **Use this client for an AI-powered agent** is selected.
5. Copy the client ID and secret into the Google Workspace connector form in the Fly.io dashboard. Continue with the **same** Google account.
6. Approve only the Gmail permissions you need, if the page lets you choose `[CHECK]`.
7. On the connector's page, set **Name prefix** to `carol-home` and click **Save**. After a Google sign-in, no Sprite has access until you do.

Fly.io says availability "varies by organization during rollout". If your account doesn't offer this connector, use a fallback below.

## 6. Check that it can't send mail

Get the real gateway address:

```bash
fly sprites connectors find google_workspace -s carol-home --json
```

From inside `carol-home`, list the tools at Gmail's self-mode address. `GMAIL_SELF` stands for the gateway address that leads to `gmailmcp.googleapis.com/mcp/v1self` `[CHECK]`.

```bash
curl -sS "$GMAIL_SELF" \
  -H 'content-type: application/json' \
  -H 'accept: application/json, text/event-stream' \
  --data '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

**Pass:** the list has `search_threads`, `get_thread` and `create_draft`, and does **not** have `send_message`, `reply` or `forward`. Save the output in `docs/checks.md`. It is your best evidence.

### If self mode isn't reachable, try in this order

1. **Custom MCP connection.** Fly.io's Connectors API can connect any MCP server by address. Try `https://gmailmcp.googleapis.com/mcp/v1self`. `[CHECK]` It may not work, because Google expects your own client ID.
2. **Read only.** Connect Gmail with read permission alone, if the connector allows it. Don't create a draft. Show the text and open a pre-filled Gmail window instead.
3. **Standard address with a code guard.** Allow only the tools you need in your own code. This is weaker. In that case, change the claim to "it only saves drafts" and don't say it *can't* send.

## 7. Limit which paths each connector can reach

This is set through the API, not the dashboard. The policy you send **replaces** the old one, so include the name prefix every time.

```bash
curl -X PUT "https://api.sprites.dev/v1/oauth/connections/CONNECTION_ID" \
  -H "Authorization: Bearer $SPRITES_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"access_policy": {"name_prefix": "carol-", "allowed_endpoints": ["/v1/listen*", "/v1/speak*"]}}'
```

That is the Deepgram policy. For Google, use the prefix `carol-home` and the self-mode path that worked in step 6. Run this from your laptop, never from a Sprite, and don't save the token in the repo.

Path rules see the address, not the tool name inside the request. That is why self mode matters: it is a separate address.

## 8. Run the app

```bash
fly sprites services register -o my-org -s carol-home http --port 8080 --restart always \
  -- /bin/sh -c 'cd ~/carol && ~/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8080'
```

Do the same for `carol-stage`. Then open **only the stage** to the public:

```bash
fly sprites config update -o my-org carol-stage --url-auth public
fly sprites info -o my-org carol-stage     # shows its URL
```

Leave `carol-home` private.

## 9. Schedule the rehearsal

Use the command in file 03. Run it once by hand first.

## 10. Prove the wall

From inside `carol-stage`, ask for the Google connector:

```bash
sprite-env connectors find google_workspace
```

**Pass:** the answer is `restricted`, not `connected`. Save it as `docs/stage-refusal.txt`.

## When something fails

| You see | Usually means |
|---|---|
| `401` or `403` from the gateway | The Sprite isn't covered by the policy, or it wasn't saved |
| `403 endpoint not allowed` | The path is blocked or missing from the allowed list |
| `404` | Wrong connection ID, or the Sprites 1 address. On Sprites 2, use `http://sprite.internal/...` |
| `restricted` | The connector exists, but the policy refuses this Sprite |
| `available` | Nobody has connected that provider yet |
| Page never loads | The app isn't listening on `0.0.0.0:8080`. Check `sprite-env service logs http` |
