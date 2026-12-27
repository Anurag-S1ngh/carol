# Working on Carol in Claude Code on the web

1. In a terminal, run `claude` and type `/web-setup` once. It gives the cloud the same access as your `gh` sign-in, so it also works if you are a collaborator on this repo. **Don't go on until it says it worked.** Without it, a session may still start but be unable to push its work.
2. In your copy of this repo, switch to the branch you want to start from and make sure it is pushed. The cloud starts from **your current branch**.
3. Run:

```bash
claude --cloud "Read AGENTS.md, docs/TASKS.md and docs/CLOUD.md. Run bin/setup, then bin/test. Then do part A of docs/TASKS.md in order, one pull request per task, tests first. Start each branch from the one before it if that isn't merged yet, and say so in the pull request. Don't merge into main, and don't do anything in part B. At the end, list what is done, what isn't, and what you need from me."
```

You can also open https://claude.ai/code, pick this repo and branch, and paste the text in quotes.

## Settings

- **Network:** the default Limited level includes PyPI and Ubuntu's packages, which is all `bin/setup` needs.
- **Secrets:** none. Don't add any.

## GitHub from inside a cloud session

- `gh pr` and `gh issue` are blocked there. Open pull requests with the built-in GitHub tools or `gh api repos/{owner}/{repo}/pulls`. If neither works, push the branch and list it at the end, so the owner can open it.
- Any branch can be pushed, but not deleted. Leave old branches for the owner.

## What the cloud can and can't run

- `CAROL_LOCAL=1 .venv/bin/python bin/rehearse` works on Linux, with robotic `espeak-ng` stand-ins for speech. They say nothing about how Deepgram will sound.
- It can't reach Fly.io, Gmail, Deepgram or the model, or judge whether the choir is funny. See part B of [TASKS.md](TASKS.md).
