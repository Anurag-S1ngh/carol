# For judges

**Status, Dec 27: not on a Sprite yet, and never tried with real mail, a real model or Deepgram.** Until it is, follow "Try it on a Mac or Linux" in the [README](README.md).

One minute: ring the bell, answer Meera, and listen for the missing voice.

| Claim | Where | Check it |
|---|---|---|
| It can't send mail | [app/gateway.py](app/gateway.py) | `python -m unittest tests.test_gateway` |
| Singers leave only after a real reply | [app/waiting.py](app/waiting.py) | `python -m unittest tests.test_waiting` |
| The public stage has no mail routes | [app/server.py](app/server.py) | `python -m unittest tests.test_server` |
| A failed model doesn't cancel the night | [app/night.py](app/night.py) | `python -m unittest tests.test_night` |
| A keyboard is enough to answer everyone | [bin/check_page.py](bin/check_page.py) | See the top of that file. It takes about two minutes |
| The stage won't go up if mail is connected | [bin/deploy](bin/deploy) | `python -m unittest tests.test_deploy` |
| Pitch depends only on days waited | [music/pitch.py](music/pitch.py) | `python -m unittest tests.test_music` |

These tests use invented mail, a pretend Gmail and a pretend `fly`. GitHub runs all of them on every pull request. What has not been tried for real is in [docs/local-results.md](docs/local-results.md).

Built between Dec 26 and Jan 1: see the commit history. Before the event there was the idea, a written plan and one throwaway sound test. None of that test's code is used here.
