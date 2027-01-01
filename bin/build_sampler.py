"""Build the silent practice page from the same files used at the stage door."""
import base64
import html
from pathlib import Path
import re
import sys

WEB = Path(__file__).resolve().parents[1] / "web"


def embed(match):
    name = match[1]
    mime = "image/svg+xml" if name == "knit.svg" else "font/woff2"
    if name != "knit.svg" and not re.fullmatch(r"fonts/[\w-]+\.woff2", name):
        raise ValueError(name)
    data = base64.b64encode((WEB / name).read_bytes()).decode("ascii")
    return f"url(data:{mime};base64,{data})"


def build():
    stage = (WEB / "stage-door.html").read_text()
    start = stage.index('<section id="fitting"')
    section = stage[start:stage.index("</section>", start) + len("</section>")]
    style = re.sub(r"url\(([^)]+)\)", embed, (WEB / "stage-door.css").read_text())
    licenses = "\n".join(p.read_text() for p in sorted((WEB / "fonts").glob("*-OFL.txt")))
    licenses = "\n".join(line.rstrip() for line in licenses.splitlines())
    # Inline these four modules in dependency order. Keep the network loader on the stage.
    script = "\n".join((WEB / name).read_text() for name in ("reply.js", "draw.js", "scarf.js", "fitting.js"))
    script = re.sub(r"^import .* from '\./(reply|draw|scarf)\.js';$|^export ", "", script, flags=re.M)
    if "</script" in script.lower() or "</style" in style.lower():
        raise ValueError("Unexpected closing tag")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; connect-src 'none'; img-src data:; font-src data:; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Carol · Meera’s patch sampler</title>
<style>{style}</style>
</head>
<body>
<main>
<h1>Carol</h1>
<p>Silent, offline practice with invented letters. Try the four patches below Meera to knit a scarf you can save.</p>
{section}
</main>
<pre hidden>{html.escape(licenses)}</pre>
<script type="module">
{script}
await fit();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    sys.stdout.buffer.write(build().encode("utf-8"))
