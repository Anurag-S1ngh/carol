# Let visitors connect their Gmail

**Done for the public site on Dec 30. The app is published, without Google's review.**

You need this once. It gives you a client ID, which is not a secret. **There is no client secret in this setup.** If Google shows you one, leave it alone.

1. Open https://console.cloud.google.com/projectcreate and make a new project called Carol. Use a new one: the limit of 100 people can never be reset.
2. Open https://console.cloud.google.com/apis/library/gmail.googleapis.com and press **Enable**.
3. Open https://console.cloud.google.com/auth/overview and press **Get started**. App name `Carol`, your address for support and contact, audience **External**. Don't pick Personal: then only you could sign in.
4. **Data access**, **Add or remove scopes**: add only `https://www.googleapis.com/auth/gmail.metadata`.
5. **Clients**, **Create client**, **Web application**. Under **Authorised JavaScript origins** add these. Leave the redirect addresses empty.
   - `https://carol-cangg.sprites.app`
   - `https://carol-stage-cangg.sprites.app`
   - `http://localhost`
   - `http://localhost:8080`
6. Copy the **client ID**. It ends in `.apps.googleusercontent.com`.
7. **Audience**: while it says **Testing**, only the test users you list can sign in. Add yourself and try it. Before you can publish, **Branding** needs your home page and your privacy page, which is `/connect`. Then press **Publish app**, so that anyone can, up to 100 people in total.

Try it here first:

```bash
CAROL_LOCAL=1 CAROL_GOOGLE_CLIENT=your-client-id .venv/bin/python -m uvicorn app.main:app --port 8080
```

To switch it on for the public site, put the ID in `GOOGLE_CLIENT` in `app/stage.py` and deploy.

## What could go wrong

- Google asks for a review before a public launch with this kind of permission. Until then every visitor sees "Google hasn't verified this app". We are showing a hackathon demo without that review, and Google may limit or stop it.
- Google says that a public app's home page should be on a domain you own. `sprites.app` is Fly.io's.
- Work and school accounts, and accounts with Advanced Protection, may refuse.
