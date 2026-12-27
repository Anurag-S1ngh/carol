# The trailer

A 35 second film made with [Remotion](https://www.remotion.dev). It is not needed to run Carol.

- `public/stage.mp4` is a real recording of the local stage, made with Playwright on December 27. The cast is invented. Nothing was recorded on a Sprite.
- `public/chorus.m4a` is the choir's own chorus, mixed from the files a rehearsal made. The recording has no sound of its own, so the film's sound is this chorus and not what the browser played.
- `src/index.jsx` cuts the recording into four scenes with captions, a title and an end card.

## Make it

    cd film
    npm install
    npm run render

The film lands in `film/out/carol-trailer.mp4`. `npm run preview` opens Remotion's editor.

Remotion needs a Chrome to draw with. If it can't download one, pass yours:

    npm run render -- --browser-executable=/path/to/chrome-headless-shell

## Licence

Remotion is not open source. Its licence lets individuals and very small companies use it free, and asks larger companies to pay. Read remotion.dev/license before you use it at work.
