// Each voice is its own track, so one can leave while the rest carry on.
let context, master, choir, muted = false;
const saved = new Map(), playing = new Set();

export function unlock() {
  if (!context && window.AudioContext) {
    context = new AudioContext();
    master = context.createGain();
    master.gain.value = muted ? 0 : 1;
    master.connect(context.destination);
    choir = context.createGain();
    choir.gain.value = Math.SQRT2;  // a panned voice comes out 3 dB quieter. This puts it back
    choir.connect(master);
  }
  context?.resume().catch(() => {});
}

export function setMuted(value) {
  muted = value;
  if (master) master.gain.value = muted ? 0 : 1;
}

export function load(url) {
  if (!context) return Promise.resolve(null);
  if (!saved.has(url)) saved.set(url, fetch(url)
    .then(reply => { if (!reply.ok) throw new Error(reply.status); return reply.arrayBuffer(); })
    .then(bytes => context.decodeAudioData(bytes))
    .catch(() => { saved.delete(url); return null; }));  // captions carry on without it
  return saved.get(url);
}

function ring(notes, loud) {
  if (!context) return;
  notes.forEach(([pitch, wait]) => {
    const bell = context.createOscillator(), gain = context.createGain(), at = context.currentTime + wait;
    bell.type = 'triangle';
    bell.frequency.value = pitch;
    gain.gain.setValueAtTime(.0001, at);
    gain.gain.exponentialRampToValueAtTime(loud, at + .015);
    gain.gain.exponentialRampToValueAtTime(.0001, at + 1.3);
    bell.connect(gain).connect(master);
    bell.start(at);
    bell.stop(at + 1.4);
  });
}

// One "la" from a poked singer. `cents` puts it as far off the note as they sing.
export function la(hz, cents) {
  if (!context) return;
  const voice = context.createOscillator(), wobble = context.createOscillator(), depth = context.createGain();
  const mouth = context.createBiquadFilter(), gain = context.createGain(), at = context.currentTime;
  voice.type = 'sawtooth';
  voice.frequency.setValueAtTime(hz * 2 ** (cents / 1200) * .94, at);  // they scoop up to it
  voice.frequency.exponentialRampToValueAtTime(hz * 2 ** (cents / 1200), at + .09);
  wobble.frequency.value = 6;
  depth.gain.value = hz * .012;
  wobble.connect(depth).connect(voice.frequency);
  mouth.type = 'bandpass';
  mouth.frequency.value = 1000;  // roughly an "ah"
  mouth.Q.value = 1.1;
  gain.gain.setValueAtTime(.0001, at);
  gain.gain.exponentialRampToValueAtTime(.3, at + .04);
  gain.gain.exponentialRampToValueAtTime(.0001, at + .6);
  voice.connect(mouth).connect(gain).connect(master);
  [voice, wobble].forEach(o => { o.start(at); o.stop(at + .65); });
}

export const doorbell = () => ring([[659, 0], [523, .55]], .32);
export const chime = () => ring([[784, .9], [988, 1.02], [1175, 1.14], [1568, 1.28]], .1);  // as the letter lands

// Start tracks together. `places` puts a voice between -1, left, and 1, right. `ended` settles when they finish, or when stop() is called.
export async function play(tracks, silentSeconds, places = {}) {
  const buffers = await Promise.all(Object.values(tracks).map(load));
  const gains = {}, sources = [], at = (context?.currentTime || 0) + .06;
  let length = 0;
  Object.keys(tracks).forEach((key, i) => {
    if (!buffers[i]) return;
    const source = context.createBufferSource(), gain = context.createGain();
    source.buffer = buffers[i];
    source.connect(gain);
    if (places[key] === undefined) gain.connect(master);
    else {
      const side = context.createStereoPanner();
      side.pan.value = places[key];
      gain.connect(side).connect(choir);
    }
    source.start(at);
    gains[key] = gain;
    sources.push(source);
    length = Math.max(length, buffers[i].duration);
  });
  const show = {fade(key, seconds, to = 0) {
    const gain = gains[key]?.gain;
    if (!gain) return;
    gain.setValueAtTime(gain.value, context.currentTime);
    gain.linearRampToValueAtTime(to, context.currentTime + seconds);
  }};
  show.ended = new Promise(done => {
    const finish = () => {
      clearTimeout(timer);
      playing.delete(finish);
      Object.values(gains).forEach(({gain}) => {  // stopping dead in mid-note clicks
        const loud = gain.value;
        gain.cancelScheduledValues(context.currentTime);
        gain.setValueAtTime(loud, context.currentTime);
        gain.setTargetAtTime(0, context.currentTime, .008);
      });
      sources.forEach(s => s.stop(context.currentTime + .06));
      done();
    };
    const timer = setTimeout(finish, (length || silentSeconds) * 1000 + 120);
    playing.add(finish);
  });
  return show;
}

export function stop() { [...playing].forEach(finish => finish()); }
