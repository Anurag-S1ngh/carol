# For judges

**Status, Dec 27: not on a Sprite yet.** Until it is, follow "Try it on a Mac or Linux" in the [README](README.md).

One minute: ring the bell, answer Meera, and listen for the missing voice.

| Claim | Where | Check it |
|---|---|---|
| It can't send mail | [app/gateway.py](app/gateway.py) | `python -m unittest tests.test_gateway` |
| Singers leave only after a real reply | [app/waiting.py](app/waiting.py) | `python -m unittest tests.test_waiting` |
| The public stage has no mail routes | [app/server.py](app/server.py) | `python -m unittest tests.test_server` |
| The stage won't go up if mail is connected | [bin/deploy](bin/deploy) | `python -m unittest tests.test_deploy` |
| Pitch depends only on days waited | [music/pitch.py](music/pitch.py) | `python -m unittest tests.test_music` |

These tests use invented mail and a pretend Gmail. What has not been tried for real is in [docs/local-results.md](docs/local-results.md).

Built between Dec 26 and Jan 1: see the commit history. Before the event there was the idea, a written plan and one throwaway sound test. None of that test's code is used here.
