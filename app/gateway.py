"""Every outside call goes through here, by way of the Sprites gateway. No keys."""
import functools
import json
import subprocess
import urllib.parse
import urllib.request

import numpy as np


@functools.lru_cache
def connector_url(provider):
    """Ask the Sprite for a connector's address. Only works inside a Sprite."""
    found = json.loads(subprocess.run(
        ["sprite-env", "connectors", "find", provider],
        check=True, capture_output=True, text=True, timeout=30).stdout)
    if found.get("match") != "connected":
        raise RuntimeError(f"{provider} connector is {found.get('match')}, not connected")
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
