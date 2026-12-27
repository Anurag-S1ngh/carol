# The film

A 73 second film made with [Remotion](https://www.remotion.dev). It is not needed to run Carol.

- The clips in `public/` are real recordings of the local stage, made with Playwright on December 27. The cast is invented. Nothing was recorded on a Sprite.
- Three clips run faster than life: conducting (1.4 times), leaving (2 times) and "one by one" (9 times). The ending runs at 1.3 times.
- `public/music.m4a` is Carol's own band, with the choir's chorus on top in two places. `music.py` lays it out from `music/band.py` and `public/chorus.m4a`. The browser recordings have no sound, so you don't hear the notes being poked.
- `src/index.jsx` hangs the clips as screens in a snowy room, using CSS 3D.

## Make it

From the repository's top folder, only if you change the times in the film:

    .venv/bin/python film/music.py

Then:

    cd film
    npm install
    npm run render

The film lands in `film/out/carol-film.mp4`. `npm run preview` opens Remotion's editor.

Remotion needs a Chrome to draw with. If it can't download one, pass yours:

    npm run render -- --browser-executable=/path/to/chrome-headless-shell

## Licence

Remotion is not open source. Its licence lets individuals and very small companies use it free, and asks larger companies to pay. Read remotion.dev/license before you use it at work. The font is Merienda, under the SIL Open Font License (`public/OFL.txt`).
