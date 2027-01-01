"""Every outside call goes through here, by way of the Sprites gateway. No keys."""
import functools
import json
import subprocess
import urllib.error
import urllib.parse
import urllib.request

import numpy as np


@functools.lru_cache
def connector_url(asked, provider=None):
    """Ask the Sprite for a connector's address. Only works inside a Sprite."""
    found = json.loads(subprocess.run(
        ["sprite-env", "connectors", "find", asked],
        check=True, capture_output=True, text=True, timeout=30).stdout)
    if found.get("match") != "connected":
        raise RuntimeError(f"{asked} connector is {found.get('match')}, not connected")
    if found["connector"]["provider"] != (provider or asked):  # it matches loosely: asked for Google mail, it offers Gemini
        raise RuntimeError(f"{asked} has no connector here")
    return found["connector"]["gateway_base_url"].rstrip("/")


def speak(text, voice):
    """Deepgram text to speech. Returns 24 kHz mono samples between -1 and 1."""
    query = urllib.parse.urlencode({"model": voice, "encoding": "linear16",
                                    "container": "none", "sample_rate": 24000})
    request = urllib.request.Request(
        f"{connector_url('deepgram')}/v1/speak?{query}",
        data=json.dumps({"text": text}).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as reply:
        return np.frombuffer(reply.read(), dtype="<i2") / 32768


# Self mode has no send tool, but it can also trash mail and make filters.
# These four are all Carol needs, so these four are all it can call.
MAIL_HOST = "gmailmcp.googleapis.com"
MAIL_PATH = "/mcp/v1self"
MAIL_TOOLS = frozenset({"search_threads", "get_thread", "get_message", "create_draft"})


def mail_url():
    """Fly.io's Google connector or, where it isn't offered, a Custom API one the owner made for Gmail's address."""
    try:
        return connector_url("google_workspace") + MAIL_PATH
    except RuntimeError:
        return connector_url(MAIL_HOST, "custom_api") + MAIL_PATH


def _mail_request(method, params):
    request = urllib.request.Request(
        mail_url(),
        data=json.dumps({"jsonrpc": "2.0", "id": 1,
                         "method": method, "params": params}).encode(),
        headers={"Content-Type": "application/json",
                 "Accept": "application/json, text/event-stream"})
    refused = RuntimeError(f"Gmail refused {params.get('name', method)}")
    try:
        with urllib.request.urlopen(request, timeout=30) as reply:
            text = reply.read().decode()
    except urllib.error.HTTPError:
        raise refused from None
    if not text.lstrip().startswith("{"):  # sent as an event stream
        data = [line[5:] for line in text.splitlines() if line.startswith("data:")]
        text = data[-1] if data else "{}"
    answer = json.loads(text)
    result = answer.get("result")
    # Error text can quote mail, so it never goes into the message.
    if result is None or result.get("isError"):
        raise refused
    return result


def mail_tools():
    """Names of every tool the self-mode address offers."""
    return sorted(tool["name"] for tool in _mail_request("tools/list", {})["tools"])


def mail(tool, **arguments):
    if tool not in MAIL_TOOLS:
        raise PermissionError(f"Carol never calls {tool!r}")
    result = _mail_request("tools/call", {"name": tool, "arguments": arguments})
    if "structuredContent" in result:
        return result["structuredContent"]
    return json.loads(result["content"][0]["text"])


MODEL = "anthropic/claude-sonnet-5.6"


def ask(prompt):
    """One question to the model. It gets text and no tools, ever."""
    # [CHECK] on a Sprite: the path after the connector address, against its usage_snippet.
    request = urllib.request.Request(
        connector_url("openrouter") + "/api/v1/chat/completions",
        data=json.dumps({"model": MODEL, "max_tokens": 600,
                         "messages": [{"role": "user", "content": prompt}]}).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as reply:
        text = json.load(reply)["choices"][0]["message"]["content"] or ""
    text = text.strip()
    if text.startswith("```"):  # JSON often arrives in a code fence
        text = text.strip("`").removeprefix("json").strip()
    return text


def listen(wav):
    """Deepgram speech to text, for one short recording."""
    request = urllib.request.Request(
        f"{connector_url('deepgram')}/v1/listen?model=nova-3&smart_format=true",
        data=wav, headers={"Content-Type": "audio/wav"})
    with urllib.request.urlopen(request, timeout=30) as reply:
        channels = json.load(reply)["results"]["channels"]
    return channels[0]["alternatives"][0]["transcript"].strip()


def has(provider):
    """Is this connector there for this Sprite? Off a Sprite, never."""
    try:
        return bool(connector_url(provider))
    except (RuntimeError, OSError, subprocess.SubprocessError, ValueError, KeyError):
        return False


def _records(provider, method, path, body, headers=()):
    """One JSON call to a record keeper. Returns the status and the answer. The gateway adds the key."""
    request = urllib.request.Request(
        connector_url(provider) + path, method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Content-Type": "application/json", **dict(headers)})
    try:
        with urllib.request.urlopen(request, timeout=30) as reply:
            return getattr(reply, "status", 200), json.loads(reply.read() or b"{}")
    except urllib.error.HTTPError as refusal:
        try:
            return refusal.code, json.loads(refusal.read() or b"{}")
        except ValueError:
            return refusal.code, {}


def box(method, path, body=None):
    if connector_url("box").endswith("/2.0"):  # never tried on a Sprite, so either kind of address will do
        path = path.removeprefix("/2.0")
    return _records("box", method, path, body)


def workos(method, path, body=None, key=None):
    return _records("workos", method, path, body, {"Idempotency-Key": key} if key else {})


def pinecone(path, body):
    # [CHECK] on a Sprite: a Pinecone index has its own host, so the connector's address must already point at
    # your index for /vectors/upsert and /query to land. Read its usage_snippet. Send no Api-Key: the gateway adds it.
    return _records("pinecone", "POST", path, body, {"X-Pinecone-Api-Version": "2026-07"})
