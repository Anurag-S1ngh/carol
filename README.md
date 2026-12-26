# Carol

**Every voice in this choir is someone you haven't answered. The longer you leave them, the worse they sing.**

Being built for Fly.io Hack-mas. So far there is the singing and the [waiting list](docs/waiting-list.md), tested only with invented mail. See [docs/checks.md](docs/checks.md) for what has and hasn't been tested.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m unittest              # all tests, no account needed
.venv/bin/python bin/voice_test.py --mac  # hear it on a Mac
```
