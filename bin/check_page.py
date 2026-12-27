#!/usr/bin/env python3
"""Play the whole public show in Chrome with only a keyboard, at two window sizes at once.

A development tool, not something Carol needs to run. It takes about three minutes, because
the show is played at its real speed. It needs Google Chrome or Chromium, and one package:

    .venv/bin/pip install playwright==1.66.1
    .venv/bin/python bin/check_page.py
"""
import asyncio
import contextlib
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
        env = {**os.environ, "CAROL_LOCAL": "1", "CAROL_MODE": "stage", "CAROL_DATA": data}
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


async def main():
    found = next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chromium-browser"))), None)
    if not found:
        sys.exit("No Chrome here. The GitHub check has one.")
    with stage() as url:
        async with async_playwright() as tools:
            chrome = await tools.chromium.launch(executable_path=found)
            good = await asyncio.gather(*(play(chrome, url, size) for size in SIZES), depth(chrome, url))
            await chrome.close()
    print("ok" if all(good) else "FAILED")
    return all(good)


if __name__ == "__main__":
    sys.exit(not asyncio.run(main()))
