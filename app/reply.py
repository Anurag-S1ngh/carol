"""Your spoken words, turned into a draft. You read it before anything happens."""
import json
import subprocess
import threading

RATE = 16000
AT_ONCE = 4
OPENING = threading.BoundedSemaphore(AT_ONCE)
PROMPT = """Turn the owner's spoken words into a short email reply.
Keep their own words and tone. Fix only stumbles, punctuation and grammar.
Add no facts, promises or excuses. No subject line. Reply with the email text only.
The owner speaks about the person they are writing to; write to that person as "you".

"""


class BadClip(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status, self.message = status, message


def decode(recording, most_seconds):
    """Any browser recording to a small WAV. It never touches the disk."""
    if not OPENING.acquire(blocking=False):
        raise BadClip(429, "Everyone is talking at once. Try again, or type it.")
    try:
        done = subprocess.run(
            ["ffmpeg", "-v", "error", "-protocol_whitelist", "pipe",
             "-t", str(most_seconds + 1), "-i", "pipe:0", "-vn",  # a limit on what is read, too
             "-t", str(most_seconds + 1), "-ac", "1", "-ar", str(RATE), "-f", "s16le", "pipe:1"],
            input=recording, capture_output=True, timeout=20)
    except subprocess.TimeoutExpired:
        raise BadClip(400, "That recording could not be read. Type it instead.") from None
    finally:
        OPENING.release()
    if done.returncode or len(done.stdout) < RATE // 5:
        raise BadClip(400, "That recording could not be read. Try again, or type it.")
    if len(done.stdout) > most_seconds * RATE * 2 + RATE // 2:
        raise BadClip(413, f"Keep it under {most_seconds} seconds.")
    size = len(done.stdout)
    header = (b"RIFF" + (size + 36).to_bytes(4, "little") + b"WAVEfmt " + (16).to_bytes(4, "little")
              + b"\x01\x00\x01\x00" + RATE.to_bytes(4, "little") + (RATE * 2).to_bytes(4, "little")
              + b"\x02\x00\x10\x00data" + size.to_bytes(4, "little"))
    return header + done.stdout


def draft(ask, name, words):
    """The model tidies. If it can't, your own words are the draft."""
    if not ask:
        return words
    try:
        text = ask(PROMPT + json.dumps({"to": name, "spoken": words}, ensure_ascii=False)).strip()
    except Exception:  # a dead model must not stop you answering someone
        return words
    return text if 0 < len(text) <= 3000 else words
