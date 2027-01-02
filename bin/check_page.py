#!/usr/bin/env python3
"""Play the whole public show in Chrome with only a keyboard, at two window sizes at once.

A third visitor connects a pretend Gmail. Google is replaced here, so this says nothing about the real one.

A development tool, not something Carol needs to run. It takes about three minutes, because
the show is played at its real speed. It needs Google Chrome or Chromium, and one package:

    .venv/bin/pip install playwright==1.66.1
    .venv/bin/python bin/check_page.py
"""
import asyncio
import contextlib
import json
import os
import pathlib
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
SIZES = [(1280, 720), (390, 844)]
SECONDS = 100  # the longest wait: four solos and a refrain


@contextlib.contextmanager
def stage():
    """The public stage on a free port, freshly rehearsed, with nothing kept."""
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    with tempfile.TemporaryDirectory() as data:
        env = {**os.environ, "CAROL_LOCAL": "1", "CAROL_MODE": "stage", "CAROL_DATA": data, "CAROL_GOOGLE_CLIENT": "pretend-client"}
        subprocess.run([sys.executable, "bin/rehearse"], cwd=ROOT, env=env, check=True)
        web = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(port),
                                "--log-level", "warning"], cwd=ROOT, env=env)
        try:
            for _ in range(100):
                with contextlib.suppress(OSError):
                    urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=1).close()
                    break
                time.sleep(0.1)
            yield f"http://127.0.0.1:{port}/"
        finally:
            web.terminate()
            web.wait()


class Visitor:
    """Someone with a keyboard and nothing else. Never clicks, and never moves focus by script.

    One exception: it tries a tap on each answer button without pressing it, to see that nothing is in the way.
    """

    def __init__(self, page, size):
        self.page, self.size, self.troubles = page, size, []
        page.on("pageerror", lambda error: self.troubles.append(f"page error: {error}"))
        page.on("console", lambda m: m.type == "error" and self.troubles.append(f"console: {m.text}"))
        page.on("requestfailed", lambda r: self.troubles.append(f"failed: {r.url} {r.failure}"))
        page.on("response", lambda r: r.status >= 400 and self.troubles.append(f"{r.status}: {r.url}"))

    def say(self, words):
        print(f"{self.size[0]} x {self.size[1]}: {words}", flush=True)

    async def until(self, what, script):
        """Ask from outside. The page's own security policy forbids scripts that wait inside it."""
        end = time.monotonic() + SECONDS
        while not await self.page.evaluate(script):
            assert time.monotonic() < end, f"waited {SECONDS} s for: {what}"
            await asyncio.sleep(0.2)
        self.say(what)

    async def tab_to(self, selector):
        """Press Tab until this has the focus. Every stop on the way must be easy to see."""
        for _ in range(40):
            if await self.page.evaluate("selector => document.activeElement.matches(selector)", selector):
                return
            await self.page.keyboard.press("Tab")
            unseen = await self.page.evaluate("""() => {
                const on = document.activeElement, look = getComputedStyle(on);
                const ring = look.outlineStyle !== 'none' && parseFloat(look.outlineWidth) >= 2;
                return on === document.body || ring ? '' : on.id || on.tagName; }""")
            assert not unseen, f"no focus ring on {unseen}"
        raise AssertionError(f"Tab never reached {selector}")

    async def look_around(self):
        wide, moving = await self.page.evaluate("""() => [document.documentElement.scrollWidth - innerWidth,
            document.getAnimations().filter(a => a.effect.getTiming().iterations === Infinity).length]""")
        assert wide <= 0, f"the page is {wide} px wider than the window"
        assert not moving, f"{moving} endless animations, but this visitor asked for less motion"

    async def visit(self, url):
        page = self.page
        await page.add_init_script("""window.heard = [];
            addEventListener('DOMContentLoaded', () => new MutationObserver(() =>
                heard.push(document.getElementById('caption').textContent)).observe(
                document.getElementById('caption'), {childList: true, subtree: true, characterData: true}));""")  # what a screen reader is given
        await page.goto(url)
        show = await page.evaluate("fetch('/api/programme').then(reply => reply.json())")
        await self.until("the bell is ready", "!document.getElementById('bell').disabled")
        await self.look_around()
        await self.tab_to("#bell")
        await page.keyboard.press("Enter")
        await self.until("the door opened", "document.body.dataset.scene === 'show'")
        await self.until("four solos and the refrain were sung", "!document.getElementById('encore').disabled")
        await self.look_around()
        for button in await page.locator(".singer button").all():  # a finger must reach each one too
            try:
                await button.click(trial=True, timeout=3000)
            except Exception:
                raise AssertionError(f"a tap can't reach: {await button.get_attribute('aria-label')}") from None
        heard = await page.evaluate("heard")
        lines = [line for s in show["singers"] for line in (s["verse"], s["intro"]["caption"])]
        for line in [*lines, show["refrain"]]:
            assert line in heard, f"no caption for {line!r}"

        for left in range(len(show["singers"]) - 1, -1, -1):
            await self.tab_to(".singer button")
            await page.keyboard.press("Enter")
            await self.tab_to("#typed")
            await page.keyboard.type(f"Sorry, this is reply number {4 - left}.")
            await self.tab_to("#use-typed")
            await page.keyboard.press("Enter")
            await self.until("the words came back as a draft", "document.activeElement.id === 'draft'")
            await self.look_around()
            await self.tab_to("#save")
            await page.keyboard.press("Enter")
            if left:
                await self.until(f"one left, {left} still singing",
                                 f"document.querySelectorAll('.singer').length === {left}"
                                 " && !document.querySelector('.singer button').disabled")
        await self.until("silence", "document.body.dataset.scene === 'silence'")
        await self.look_around()
        end = await page.evaluate("""() => [document.activeElement.id, document.getElementById('count').textContent,
            document.querySelectorAll('#sent li').length]""")
        assert end == ["count", "Nobody is waiting for you.", 4], end
        await scarf(self, "4 pretend replies", "118 days")
        for s in show["singers"]:
            assert s["farewell"]["caption"] in await page.evaluate("heard"), "a farewell had no caption"
        twice = await page.evaluate("heard.filter((line, i) => line && line === heard[i - 1])")
        assert not twice, f"read aloud twice: {twice}"
        assert not self.troubles, self.troubles


async def play(chrome, url, size):
    context = await chrome.new_context(viewport={"width": size[0], "height": size[1]}, reduced_motion="reduce")
    visitor = Visitor(await context.new_page(), size)
    try:
        await visitor.visit(url)
        return True
    except Exception as error:
        visitor.say(f"FAILED: {error}")
        for trouble in visitor.troubles:
            visitor.say(trouble)
        (ROOT / "out").mkdir(exist_ok=True)
        await visitor.page.screenshot(path=ROOT / "out" / f"page-{size[0]}x{size[1]}.png")
        return False


async def depth(chrome, url):
    """The WebGL hall, for a visitor who has not asked for less motion. Decoration: with it or without, the page must work."""
    context = await chrome.new_context(viewport={"width": 1280, "height": 720})
    visitor = Visitor(await context.new_page(), (1280, 720))
    page = visitor.page
    try:
        await page.goto(url)
        await visitor.until("the bell is ready", "!document.getElementById('bell').disabled")
        for _ in range(50):  # hall.js loads late. A machine without WebGL never gets it, and that is fine
            if await page.evaluate("document.body.classList.contains('hall3d')"):
                break
            await asyncio.sleep(0.2)
        drawn = await page.evaluate("""() => { const hall = document.getElementById('hall'); return hall && [hall.getAttribute('aria-hidden'),
            hall.tabIndex, getComputedStyle(hall).pointerEvents, getComputedStyle(document.getElementById('scenery')).visibility].join(); }""")
        assert drawn in (None, "true,-1,none,hidden"), f"the WebGL canvas is in the way: {drawn}"
        visitor.say("the hall is drawn in WebGL" if drawn else "no WebGL here: the flat picture stays")
        await visitor.tab_to("#bell")
        await page.keyboard.press("Enter")
        await visitor.until("the door opened", "document.body.dataset.scene === 'show'")
        await visitor.until("the first button has the focus", "document.activeElement.matches('.singer button')")
        await page.keyboard.press("2")
        await visitor.tab_to("#skip")
        await page.keyboard.press("Enter")
        await visitor.until("Skip stopped the song", "!document.getElementById('encore').disabled")
        for button in await page.locator(".singer button").all():
            await button.click(trial=True, timeout=3000)
        wide = await page.evaluate("document.documentElement.scrollWidth - innerWidth")
        assert wide <= 0, f"the page is {wide} px wider than the window"
        assert not visitor.troubles, visitor.troubles
        return True
    except Exception as error:
        visitor.say(f"FAILED: {error}")
        return False


SIGN_IN = """window.google = {accounts: {oauth2: {hasGrantedAllScopes: () => true, revoke: (token, done) => done({successful: true}),
    initTokenClient: options => ({requestAccessToken: () => setTimeout(() => options.callback({access_token: 'pretend'}), 50)})}}};"""


def pretend_gmail(replies):
    """Three people waiting and one newsletter. `replies` are addresses you have written back to."""
    now, letters = time.time(), {"a": ("Meera <meera@friend.example>", 41), "b": ("Tomas <tomas@friend.example>", 118),
                                 "c": ("Gus <gus@friend.example>", 9), "d": ("no-reply@shop.example", 20)}

    older = {f"guest{i}": (f"Guest{i} <guest{i}@friend.example>", 150 + i) for i in range(14)}

    def letter(name, sender, to, days, label):
        return {"id": name, "labelIds": [label], "internalDate": str(int((now - days * 86400) * 1000)),
                "payload": {"headers": [{"name": "From", "value": sender}, {"name": "To", "value": to}]}}

    async def answer(route):
        path = route.request.url.split("/me/")[1].split("?")[0]
        kind, _, name = path.partition("/")
        if kind == "profile":
            body = {"emailAddress": "me@home.example"}
        elif kind == "threads":
            if name:
                sender, age = (letters | older)[name]
                body = {"id": name, "messages": [letter(name, sender, "me@home.example", age, "INBOX")]}
            elif "pageToken=older" in route.request.url:
                body = {"threads": [{"id": n} for n in older]}
            else:
                body = {"threads": [{"id": n} for n in letters], "nextPageToken": "older"}
            if name == "c":  # Forwarding Gus's question to somebody else leaves Gus waiting.
                body["messages"].append(letter("forward", "me@home.example", "other@friend.example", 2, "SENT"))
            if name == "a":
                body["messages"][:0] = [letter("early", letters[name][0], "me@home.example", 206, "INBOX"),
                                        letter("reply", "me@home.example", "meera@friend.example", 200, "SENT")]
        else:
            sent = ["old@friend.example", "meera@friend.example"]
            days = [300, 200] + [0] * len(replies)
            sent += replies
            body = (letter(name, "me@home.example", sent[int(name)], days[int(name)], "SENT") if name
                    else {"messages": [{"id": str(n)} for n in range(len(sent))]})
        await route.fulfill(content_type="application/json", body=json.dumps(body), headers={"Access-Control-Allow-Origin": "*"})
    return answer


async def connect(chrome, url):
    """Someone connects their Gmail, meets their own choir, writes back to everyone and hands back the key."""
    context = await chrome.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
    visitor, replies, told = Visitor(await context.new_page(), (390, 844)), [], []
    page = visitor.page
    page.on("request", lambda r: r.url.startswith(url) and told.append(r.url + (r.post_data or "")))
    try:
        await page.route("https://accounts.google.com/gsi/client", lambda route: route.fulfill(content_type="text/javascript", body=SIGN_IN))
        await page.route("https://gmail.googleapis.com/**", pretend_gmail(replies))
        await page.goto(url)
        await visitor.until("the bell is ready", "!document.getElementById('bell').disabled")
        for stop in ("#connect", "#sign-in"):
            await visitor.tab_to(stop)
            await page.keyboard.press("Enter")
            await visitor.look_around()
            await visitor.until(f"{stop} worked", "!document.getElementById('sign-in').disabled")
        await visitor.until("three people are offered, and no shop", "document.querySelectorAll('#waiting li').length === 3")
        await scarf(visitor, "1 past wait ended", "6 days", "#history")
        shown = await page.evaluate("[...document.querySelectorAll('#waiting label')].map(l => l.innerText.replace(/\\s+/g, ' ').trim() + l.querySelector('input').checked)")
        assert shown[0].startswith("Meera 41 days") and shown[0].endswith("true") and shown[1].endswith("false"), shown
        for box in await page.locator("#waiting input").all():
            await box.check()
        (ROOT / "out").mkdir(exist_ok=True)
        await page.screenshot(path=ROOT / "out" / "page-connect.png")
        await visitor.tab_to("#further")
        await page.keyboard.press("Enter")
        await visitor.until("older waits added", "document.getElementById('further').hidden")
        assert await page.locator("#waiting :checked").count() == 3
        assert "14 of 17" in await page.locator("#pick-count").inner_text()
        requests = []
        page.on("request", lambda r: requests.append(r.url))
        find = page.get_by_role("searchbox", name="Find by first name or email")
        await find.fill("GUEST0@friend.example")
        await find.press("Enter")
        assert await page.locator("#yours").is_visible()
        assert await page.locator("#waiting li:visible").count() == 4
        guest = page.locator('#waiting input[value="guest0@friend.example"]')
        await guest.press("Space")
        await find.fill("Guest12")
        assert await page.locator('#waiting input[value="guest12@friend.example"]').is_disabled()
        await find.fill("no such person")
        assert "No match" in await page.locator("#pick-count").inner_text()
        assert await page.locator("#waiting li:visible").count() == 4
        await guest.press("Space")
        await find.fill("")
        await page.locator("#show-more").press("Enter")
        assert await page.locator("#waiting li:visible").count() == 17
        assert not requests, "Filtering made a request"
        await visitor.tab_to("#let-in")
        await page.keyboard.press("Enter")
        await visitor.until("your own choir came out", "document.querySelectorAll('.singer').length === 3")
        words = await page.evaluate("document.body.innerText")
        assert "Meera" in words and "stays in this browser" in words and "This choir is invented" not in words
        await visitor.tab_to("#skip")
        await page.keyboard.press("Enter")
        for left in (2, 1, 0):
            who = await page.evaluate("document.querySelector('.singer h2').textContent")
            await visitor.tab_to(".singer button")
            await page.keyboard.press("Enter")
            link = await page.evaluate("document.getElementById('open-thread').href")
            assert link.startswith("https://mail.google.com/mail/"), link
            await visitor.tab_to("#wrote-back")
            await page.keyboard.press("Enter")
            await visitor.until(f"{who} stays until there is a reply", "document.getElementById('reply-status').textContent.includes('No reply found in the mail checked')")
            replies.append(f"{who.lower()}@friend.example")
            await page.keyboard.press("Enter")
            if left:
                await visitor.until(f"{who} left, {left} still singing", f"document.querySelectorAll('.singer').length === {left} && !document.querySelector('.singer button').disabled")
        await visitor.until("silence", "document.body.dataset.scene === 'silence'")
        await visitor.until("the key went back to Google", "document.getElementById('invented').textContent.includes('given Google back its key')")
        await visitor.look_around()
        await scarf(visitor, "3 verified replies", "118 days")
        leaked = [t for t in told for secret in ("eera", "omas", "gus", "friend.example", "home.example", "pretend") if secret in t]
        assert not leaked, f"our server was told: {leaked}"
        assert not visitor.troubles, visitor.troubles
        return True
    except Exception as error:
        visitor.say(f"FAILED: {error} {visitor.troubles}")
        await page.screenshot(path=ROOT / "out" / "page-connect-failed.png")
        return False


async def scarf(visitor, count, longest, selector="#keepsake"):
    page = visitor.page
    button = page.locator(selector)
    await visitor.tab_to(selector)
    await page.keyboard.press("Enter")
    dialog = page.locator("#scarf")
    words = await dialog.inner_text(timeout=2000)
    assert count in words and longest in words and "Meera" not in words, words
    assert await dialog.locator("canvas").evaluate("c => c.toDataURL().length > 5000")
    assert await page.evaluate("document.querySelector('#scarf').scrollWidth <= document.querySelector('#scarf').clientWidth")
    await visitor.tab_to("#save-scarf")
    async with page.expect_download(timeout=5000) as download:
        await page.keyboard.press("Enter")
    saved = await download.value
    assert saved.suggested_filename == "carol-scarf.png"
    assert (await saved.path()).read_bytes().startswith(b"\x89PNG")
    await page.keyboard.press("Escape")
    assert await button.evaluate("b => document.activeElement === b")


async def fitting(chrome, url, size, offline=False):
    """Try to send Meera home without a mailbox."""
    context = await chrome.new_context(viewport={"width": size[0], "height": size[1]}, reduced_motion="reduce", offline=offline)
    page = await context.new_page()
    outside = []
    page.on("pageerror", lambda error: outside.append(str(error)))
    page.on("request", lambda r: outside.append(r.url) if offline or not r.url.startswith(url) or r.method != "GET" else None)
    try:
        if offline:
            await page.set_content((ROOT / "docs/media/Carol.html").read_text(encoding="utf-8"))
        else:
            await page.goto(url + "stage-door")
        days = page.get_by_role("slider", name="Days waiting")
        await days.wait_for(timeout=5000)
        if not offline:
            summary = page.get_by_role("region", name="Recent rehearsals")
            assert "1 finished" in await summary.inner_text(timeout=2000)
            assert "UTC" in await summary.inner_text()
            assert await summary.get_by_role("link").get_attribute("href") == "#rehearsal-log"
        await days.focus()
        player = page.locator("#sample")
        if not offline:
            await player.wait_for(timeout=5000)
        clips = set()
        for key, wanted in [("Home", "in tune"), ("End", "90 cents")]:
            await page.keyboard.press(key)
            assert wanted in await page.locator("#stitches").inner_text()
            assert await page.locator('#wool path[d*="NaN"]').count() == 0
            if not offline:
                clips.add(await player.get_attribute("src"))
        if not offline:
            assert len(clips) == 2
            await player.evaluate("audio => audio.play()")
        assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        for choice in ("Draft", "Cc", "Too early", "Reply"):
            await page.keyboard.press("Tab")
            assert choice in await page.evaluate("document.activeElement.innerText")
            await page.keyboard.press("Enter")
            gone = choice == "Reply"
            assert ("went home" if gone else "stays") in await page.locator("#verdict").inner_text()
            assert (await page.locator("#wool .figure").count() == 0) == gone
            assert await page.locator("#patches .earned").count() == 0
        cases = [(90, "Same timestamp", "Sent today"), (3, "Draft", "Sent"),
                 (30, "To Gus only", "To Gus and Meera"), (7, "Cc Meera", "To Meera")]
        for index, (value, wrong, right) in enumerate(cases, start=1):
            patch = page.locator(f'#patches button[value="{value}"]')
            await patch.press("Enter")
            assert await days.input_value() == str(value)
            assert await player.is_visible() == (not offline)
            assert await page.locator("#sampler-save").is_hidden()
            choices = page.locator("#choices")
            assert await choices.locator("button").count() == 2
            assert await choices.locator("button:first-child").evaluate("b => b === document.activeElement")
            await choices.get_by_role("button", name=wrong, exact=True).press("Enter")
            assert "Meera stays" in await page.locator("#verdict").inner_text()
            assert await page.locator("#patches .earned").count() == index - 1
            await choices.get_by_role("button", name=right, exact=True).press("Enter")
            assert "You knitted a" in await page.locator("#verdict").inner_text()
            await page.keyboard.press("Enter")
            assert "already knitted" in await page.locator("#verdict").inner_text()
            assert await page.locator("#patches .earned").count() == index
        assert "tree" in (await page.locator("#verdict").inner_text()).lower()
        await page.keyboard.press("Tab")  # The second choice, then the scarf link.
        await page.keyboard.press("Tab")
        assert await page.evaluate("document.activeElement.id === 'view-scarf'")
        await page.keyboard.press("Enter")
        assert await page.evaluate("document.activeElement.id === 'swatch'")
        assert "snowflake → heart → letter → tree" in await page.locator("#patch-progress").inner_text()
        assert await page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        async with page.expect_download(timeout=5000) as saving:
            await page.locator("#sampler-save").press("Enter")
        saved = await saving.value
        assert saved.suggested_filename == "carol-sampler.png"
        assert (await saved.path()).read_bytes().startswith(b"\x89PNG")
        await page.locator("#sampler-reset").press("Enter")
        assert await page.locator("#patches .earned").count() == 0
        assert await page.locator("#sampler-save").is_hidden()
        assert await page.locator("#view-scarf").is_hidden()
        await page.locator('#letters button[value="reply"]').press("Enter")
        assert await player.is_hidden() and await player.evaluate("audio => audio.paused")
        assert not outside, outside
        print(size, "offline" if offline else "stage", "Meera left only for the direct reply")
        return True
    finally:
        await context.close()


async def main():
    found = next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chromium-browser"))), None)
    if not found:
        sys.exit("No Chrome here. The GitHub check has one.")
    with stage() as url:
        async with async_playwright() as tools:
            chrome = await tools.chromium.launch(executable_path=found)
            good = await asyncio.gather(*(play(chrome, url, size) for size in SIZES), depth(chrome, url), connect(chrome, url),
                                        *(fitting(chrome, url, size, offline) for size in SIZES for offline in (False, True)))
            await chrome.close()
    print("ok" if all(good) else "FAILED")
    return all(good)


if __name__ == "__main__":
    sys.exit(not asyncio.run(main()))
