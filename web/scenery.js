// The two places: a snowy night outside the house, and the ballroom behind the door.
// Each is painted once on a canvas and then left alone, so all this detail costs nothing while the choir moves.
const TAU = Math.PI * 2;
const BULBS = ['255,95,162', '255,190,70', '124,224,255', '255,236,190', '255,80,64', '125,230,100'];

function chance(seed) {  // the same picture every time
  let n = seed * 9301 + 49297;
  return (low = 0, high = 1) => { n = (n * 16807 + 11) % 2147483647; return low + (n % 100000) / 100000 * (high - low); };
}

function fade(c, box, stops) {
  const g = c.createLinearGradient(...box);
  stops.forEach(([at, colour]) => g.addColorStop(at, colour));
  return g;
}

function glow(c, x, y, r, rgb, strength, flat = 1) {
  c.save();
  c.globalCompositeOperation = 'lighter';
  c.translate(x, y);
  c.scale(1, flat);
  const g = c.createRadialGradient(0, 0, 0, 0, 0, r);
  [[0, 1], [.15, .62], [.4, .24], [.7, .06], [1, 0]].forEach(([at, k]) => g.addColorStop(at, `rgba(${rgb},${strength * k})`));
  c.fillStyle = g;
  c.fillRect(-r, -r, r * 2, r * 2);
  c.restore();
}

function shadow(c, x, y, r, strength, flat = .2) {
  c.save();
  c.translate(x, y);
  c.scale(1, flat);
  const g = c.createRadialGradient(0, 0, 0, 0, 0, r);
  g.addColorStop(0, `rgba(8,4,14,${strength})`);
  g.addColorStop(1, 'rgba(8,4,14,0)');
  c.fillStyle = g;
  c.fillRect(-r, -r, r * 2, r * 2);
  c.restore();
}

function box(c, x, y, w, h, fill) { c.fillStyle = fill; c.fillRect(x, y, w, h); }

function poly(c, points, fill) {
  c.beginPath();
  points.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y));
  c.closePath();
  c.fillStyle = fill;
  c.fill();
}

function ball(c, x, y, r, [light, mid, dark]) {
  const g = c.createRadialGradient(x - r * .35, y - r * .4, r * .05, x, y, r);
  g.addColorStop(0, '#fff');
  g.addColorStop(.18, light);
  g.addColorStop(.6, mid);
  g.addColorStop(1, dark);
  c.fillStyle = g;
  c.beginPath();
  c.arc(x, y, r, 0, TAU);
  c.fill();
}
const GLASS = [['#ff9aa2', '#c3122f', '#4d0410'], ['#ffe9a6', '#d99a1c', '#6b4204'], ['#ffc3dc', '#e2417f', '#6d1139'], ['#fff', '#d9cfc0', '#81766a']];

// A fir, built from drooping branches. `snow` is how much has settled on it, 0 to 1
function fir(c, x, base, tall, next, {colours = ['#071a18', '#0d2b26', '#17423a'], snow = 0, wide = .27} = {}) {
  const rows = Math.max(9, Math.min(64, tall / 4.5)), thick = Math.max(.8, tall / 120);
  box(c, x - tall * .018, base - tall * .1, tall * .036, tall * .1, '#1d120d');
  c.lineCap = 'round';
  colours.forEach((colour, layer) => {
    c.strokeStyle = colour;
    c.lineWidth = thick * (2.5 - layer * .65);
    c.beginPath();
    for (let row = 0; row < rows; row++) {
      const down = (row + .4) / rows, y = base - tall + tall * .94 * down;
      const reach = tall * wide * (down ** .85) * (.76 + .24 * ((row * 5 % rows) / rows)) * (1 - layer * .06);
      for (let i = 0; i < 9 + reach / 9; i++) {
        const out = next(-1, 1), from = out * .55;
        c.moveTo(x + from * reach, y + Math.abs(from) * reach * .16);
        c.quadraticCurveTo(x + out * reach * .8, y + Math.abs(out) * reach * .2, x + out * reach, y + Math.abs(out) * reach * .36 + next(0, tall / rows));
      }
    }
    c.stroke();
  });
  if (!snow) return;
  for (const [colour, width, share] of [['rgba(120,146,204,.8)', 1.7, 2.6], ['rgba(186,205,244,.9)', 1.15, 2.4], ['rgba(244,248,255,.95)', .7, 2]]) {
    c.strokeStyle = colour;
    c.lineWidth = thick * width;
    c.beginPath();
    for (let row = 0; row < rows; row += .8) {
      const down = (row + .4) / rows, y = base - tall + tall * .94 * down, reach = tall * wide * down ** .85;
      for (let i = 0; i < (3 + reach / 11) * snow * share; i++) {
        const out = next(-.95, .9), length = next(.03, .11) * reach + thick, drop = next(0, tall / rows);
        c.moveTo(x + out * reach, y + Math.abs(out) * reach * .24 + drop - thick);
        c.lineTo(x + out * reach + length * Math.sign(out || 1), y + Math.abs(out) * reach * .24 + length * .42 + drop - thick);
      }
    }
    c.stroke();
  }
}

function fairyLights(c, x, base, tall, next, count, wide = .25) {
  for (let i = 0; i < count; i++) {
    const down = Math.sqrt(next(.02, .93)), out = next(-.86, .86), at = [x + out * tall * wide * down ** .85, base - tall + tall * .94 * down + Math.abs(out) * tall * .045];
    glow(c, ...at, Math.max(5, tall * .042), BULBS[i % 6], .8);
    box(c, at[0] - 1, at[1] - 1, 2, 2, '#fffdf2');
  }
}

function star(c, x, y, r) {
  glow(c, x, y, r * 5.5, '255,214,120', .85);
  const points = Array.from({length: 10}, (_, i) => [x + Math.sin(i * TAU / 10) * (i % 2 ? r * .42 : r), y - Math.cos(i * TAU / 10) * (i % 2 ? r * .42 : r)]);
  poly(c, points, '#ffe9a8');
  for (let i = 0; i < 10; i += 2) poly(c, [[x, y], points[i], points[i + 1]], '#f0b93c');
}

function vignette(c, w, h, rgb, strength) {
  c.save();
  c.scale(w / 2, h / 2);
  const g = c.createRadialGradient(1, .95, .45, 1, 1, 1.5);
  g.addColorStop(0, `rgba(${rgb},0)`);
  g.addColorStop(1, `rgba(${rgb},${strength})`);
  c.fillStyle = g;
  c.fillRect(0, 0, 2, 2);
  c.restore();
}

function ready(canvas, like = canvas) {  // `like` lends its size to a canvas that is not on the page
  const w = like.clientWidth, h = like.clientHeight, sharp = Math.min(devicePixelRatio || 1, 2, Math.sqrt(9e6 / (w * h)));
  canvas.width = Math.round(w * sharp);
  canvas.height = Math.round(h * sharp);
  const c = canvas.getContext('2d');
  c.setTransform(sharp, 0, 0, sharp, 0, 0);
  return [c, w, h, sharp];
}

// ---- Outside
// One street, drawn by one hand: flat brand colours, and the same Coal line that is round everything on the door
const COAL = '#1B1410';

function inked(c, wide, trace, fill) {
  c.beginPath();
  trace();
  c.closePath();
  if (fill) { c.fillStyle = fill; c.fill(); }
  c.strokeStyle = COAL;
  c.lineWidth = wide;
  c.lineJoin = c.lineCap = 'round';
  c.stroke();
}

// A fir cut from felt: three or four tiers with ragged hems, stitched with needles, and snow on each
function feltFir(c, x, base, tall, ink, next, {green = ['#0F5132', '#1a6b43', '#0a3822'], snow = '#dfe3f2'} = {}) {
  const tiers = tall > 70 ? 4 : 3, wide = tall * .27, lean = next(-.02, .02) * tall;
  inked(c, ink, () => c.rect(x - tall * .03, base - tall * .1, tall * .06, tall * .1), '#4a2a18');
  for (let i = tiers - 1; i >= 0; i--) {
    const top = base - tall + tall * .9 * i / tiers * .86, foot = base - tall * .07 - tall * .9 * (tiers - 1 - i) / tiers * .8, out = wide * (.42 + .58 * (i + 1) / tiers), at = x + lean * (1 - i / tiers);
    const hem = Array.from({length: 7}, (_, k) => [at + out - out * 2 * k / 6, foot - (k % 2 ? 0 : tall * .035) - Math.abs(k - 3) * tall * .008]);
    inked(c, ink, () => {
      c.moveTo(at, top);
      c.quadraticCurveTo(at + out * .34, top + (foot - top) * .62, ...hem[0]);
      for (let k = 1; k < 7; k++) c.quadraticCurveTo((hem[k - 1][0] + hem[k][0]) / 2, Math.max(hem[k - 1][1], hem[k][1]) + tall * .03, ...hem[k]);
      c.quadraticCurveTo(at - out * .34, top + (foot - top) * .62, at, top);
    }, fade(c, [at - out, 0, at + out, 0], [[0, green[2]], [.55, green[0]], [1, green[1]]]));
    c.save();
    c.clip();
    c.lineWidth = Math.max(.8, ink * .6);
    c.strokeStyle = green[1];
    c.beginPath();
    for (let k = 0; k < tall / 9; k++) {
      const down = next(.3, .95), px = at + next(-.8, .8) * out * down, py = top + (foot - top) * down, long = tall * .035;
      c.moveTo(px, py);
      c.lineTo(px + (px < at ? -long : long) * .6, py + long);
    }
    c.stroke();
    c.restore();
    const cap = (foot - top) * (i ? .42 : .5);  // snow, slipping off to one side
    inked(c, ink * .8, () => {
      c.moveTo(at, top - ink);
      c.quadraticCurveTo(at + out * .16, top + cap * .55, at + out * .36, top + cap);
      c.quadraticCurveTo(at + out * .2, top + cap * 1.25, at + out * .1, top + cap * .85);
      c.quadraticCurveTo(at - out * .06, top + cap * 1.4, at - out * .16, top + cap * .85);
      c.quadraticCurveTo(at - out * .3, top + cap * 1.15, at - out * .36, top + cap * .95);
      c.quadraticCurveTo(at - out * .14, top + cap * .5, at, top - ink);
    }, snow);
  }
}

function sky(c, w, horizon, asleep, next) {  // Coal, then plum, then the last of the light
  box(c, 0, 0, w, horizon + 2, fade(c, [0, 0, 0, horizon], asleep
    ? [[0, '#0d090c'], [.5, '#1c1222'], [1, '#33233d']] : [[0, '#150e14'], [.45, '#2a1629'], [.8, '#4a2138'], [1, '#74323f']]));
  for (let i = 0; i < w * horizon / 5200; i++) {
    const y = next() ** 1.4 * horizon * .8;
    c.globalAlpha = next(.35, .9) * (1 - y / horizon);
    c.fillStyle = i % 4 ? '#FFF1CF' : '#E9A820';
    c.beginPath();
    c.arc(next(0, w), y, next(.7, 1.7), 0, TAU);
    c.fill();
  }
  c.globalAlpha = 1;
}

function moon(c, x, y, r, ink, asleep) {
  glow(c, x, y, r * 5, '255,226,170', asleep ? .3 : .38);
  inked(c, ink, () => c.arc(x, y, r, 0, TAU), '#FFF1CF');
  c.fillStyle = '#ecd8a8';
  for (const [dx, dy, k] of [[-.35, -.2, .2], [.3, .34, .26], [.34, -.4, .12], [-.2, .5, .1]]) { c.beginPath(); c.arc(x + dx * r, y + dy * r, k * r, 0, TAU); c.fill(); }
}

function hills(c, w, base, tall, ink, colours, next) {  // round and quilted, with a snow line
  const a = next(0, TAU), b = next(0, TAU), at = x => base - tall * (.62 + .26 * Math.sin(x / (tall * 1.5) + a) + .12 * Math.sin(x / (tall * .62) + b));
  const trace = lift => () => { c.moveTo(-9, base + 9); for (let x = -9; x <= w + 9; x += 6) c.lineTo(x, at(x) + lift); c.lineTo(w + 9, base + 9); };
  inked(c, ink, trace(0), colours[1]);
  c.save();
  c.clip();
  inked(c, 0.01, trace(tall * .1), colours[0]);
  c.setLineDash([ink * 3.5, ink * 3]);
  c.lineWidth = Math.max(1, ink * .55);
  c.strokeStyle = colours[2];
  for (let k = 1; k < 5; k++) { c.beginPath(); for (let x = -9; x <= w + 9; x += 6) c.lineTo(x, at(x) + tall * (.1 + k * .19)); c.stroke(); }
  c.restore();
}

function village(c, from, to, base, size, ink, asleep, next) {
  const homes = [];
  for (let x = from; x < to; x += size * next(1.7, 3)) homes.push([x, size * next(.85, 1.2)]);
  homes.forEach(([x, s], i) => {
    const church = i === Math.floor(homes.length * .55), y = base + next(-2, 5), dark = asleep && i % 4;
    if (church) {
      inked(c, ink, () => c.rect(x + s * .3, y - s * 1.7, s * .4, s * 1.7), '#7d1526');
      inked(c, ink, () => { c.moveTo(x + s * .18, y - s * 1.66); c.lineTo(x + s * .5, y - s * 2.7); c.lineTo(x + s * .82, y - s * 1.66); }, '#e6e2ea');
    }
    inked(c, ink, () => c.rect(x, y - s * .66, s, s * .66), church ? '#7d1526' : ['#0F5132', '#8f1a2c', '#5c2a45'][i % 3]);
    inked(c, ink, () => { c.moveTo(x - s * .16, y - s * .58); c.lineTo(x + s * .5, y - s * 1.18); c.lineTo(x + s * 1.16, y - s * .58); }, '#e6e2ea');
    for (const at of church ? [.4] : [.16, .6]) {
      const up = church ? 1.45 : .44;
      inked(c, ink * .7, () => c.rect(x + s * at, y - s * up, s * .22, s * .24), dark ? '#2b1c33' : '#E9A820');
      if (!dark) glow(c, x + s * (at + .11), y - s * (up - .12), s * .8, '255,178,80', .5);
    }
    if (i === 1) inked(c, ink * .7, () => c.rect(x + s * .42, y - s * .3, s * .16, s * .3), '#FF5FA2');  // somebody painted their door pink
  });
}

// One more person waiting for an answer. They wrote it down
function snowman(c, x, base, s, ink) {
  shadow(c, x, base, s * .5, .4);
  const snow = r => fade(c, [x - r, 0, x + r, 0], [[0, '#b9bdd6'], [.6, '#e9eaf4'], [1, '#fff3da']]), ball = (y, r) => inked(c, ink, () => c.arc(x, base - y * s, r * s, 0, TAU), snow(r * s));
  ball(.3, .33);
  ball(.8, .25);
  c.lineWidth = ink * 1.3;
  for (const [tx, ty] of [[.6, .92], [-.42, .62]]) { c.beginPath(); c.moveTo(x + Math.sign(tx) * s * .22, base - s * .82); c.lineTo(x + tx * s, base - ty * s); c.stroke(); }
  c.save();
  c.translate(x + s * .68, base - s * .98);
  c.rotate(-.16);
  inked(c, ink, () => c.rect(-s * .17, -s * .12, s * .34, s * .24), '#FFF1CF');
  c.beginPath();
  c.moveTo(-s * .17, -s * .12);
  c.lineTo(0, s * .03);
  c.lineTo(s * .17, -s * .12);
  c.lineWidth = ink * .8;
  c.stroke();
  c.restore();
  ball(1.2, .2);
  inked(c, ink, () => { c.moveTo(x - s * .19, base - s * 1.06); c.quadraticCurveTo(x, base - s * .94, x + s * .2, base - s * 1.08); c.lineTo(x + s * .18, base - s * .97); c.quadraticCurveTo(x, base - s * .84, x - s * .2, base - s * .95); }, '#FF5FA2');
  inked(c, ink, () => { c.moveTo(x - s * .12, base - s * .94); c.lineTo(x - s * .02, base - s * .92); c.lineTo(x - s * .05, base - s * .62); c.lineTo(x - s * .18, base - s * .65); }, '#FF5FA2');
  c.fillStyle = COAL;
  for (const [dx, y, r] of [[.03, 1.26, .026], [.13, 1.26, .026], [.02, .8, .024], [.02, .68, .024]]) { c.beginPath(); c.arc(x + dx * s, base - y * s, r * s, 0, TAU); c.fill(); }
  inked(c, ink * .8, () => { c.moveTo(x + s * .09, base - s * 1.22); c.lineTo(x + s * .32, base - s * 1.17); c.lineTo(x + s * .09, base - s * 1.15); }, '#E9A820');
  inked(c, ink, () => { c.moveTo(x - s * .19, base - s * 1.32); c.quadraticCurveTo(x - s * .1, base - s * 1.62, x - s * .26, base - s * 1.66); c.quadraticCurveTo(x + s * .14, base - s * 1.76, x + s * .18, base - s * 1.32); }, '#B3122B');
  inked(c, ink, () => c.roundRect(x - s * .22, base - s * 1.37, s * .43, s * .09, s * .04), '#FFF1CF');
}

function drift(c, w, h, y, wave, colours, next, ink = 0) {
  const a = next(0, TAU), b = next(0, TAU), at = x => y + Math.sin(x / 210 + a) * wave + Math.sin(x / 83 + b) * wave * .3;
  const line = [];
  for (let x = 0; x <= w + 8; x += 8) line.push([x, at(x)]);
  poly(c, [...line, [w + 8, h], [0, h]], fade(c, [0, y - wave, 0, y + 150], colours));
  c.strokeStyle = ink ? COAL : 'rgba(255,246,227,.4)';
  c.lineWidth = ink || 1.5;
  c.beginPath();
  line.forEach(([x, up], i) => i ? c.lineTo(x, up) : c.moveTo(x, up));
  c.stroke();
}

function stone(c, x, y, w, h, light = '#cdbfae', dark = '#7a6668', ink = 0) {
  box(c, x, y, w, h, fade(c, [x, 0, x + w, 0], [[0, light], [.3, '#ddd0bd'], [1, dark]]));
  box(c, x, y, w, 1.5, 'rgba(255,255,255,.4)');
  box(c, x, y + h - 2, w, 2, 'rgba(27,20,16,.45)');
  if (ink) inked(c, ink, () => c.rect(x, y, w, h));
}

function snowOn(c, x, y, w, deep, next) {  // a soft cap, with icicles under it
  c.fillStyle = 'rgba(205,222,255,.85)';
  for (let at = x + 4; at < x + w - 4; at += next(7, 19)) {
    const long = next(deep * .5, deep * 2.1), wide = next(1.4, 3);
    poly(c, [[at - wide, y], [at + wide, y], [at, y + long]], fade(c, [0, y, 0, y + long], [[0, 'rgba(240,236,244,.95)'], [1, 'rgba(205,200,222,.4)']]));
  }
  const line = [[x - 4, y + 2]], steps = Math.max(4, w / 24);
  for (let i = 0; i <= steps; i++) line.push([x + w * i / steps, y - deep * (.72 + .28 * Math.sin(i * 1.7 + x)) * (i === 0 || i >= steps ? .45 : 1)]);
  line.push([x + w + 4, y + 2]);
  c.beginPath();
  c.moveTo(...line[0]);
  for (let i = 1; i < line.length - 1; i++) c.quadraticCurveTo(...line[i], (line[i][0] + line[i + 1][0]) / 2, (line[i][1] + line[i + 1][1]) / 2);
  c.lineTo(...line.at(-1));
  c.closePath();
  c.fillStyle = fade(c, [0, y - deep, 0, y + 2], [[0, '#fdfaf6'], [.6, '#dcd8e6'], [1, '#9d98b6']]);
  c.fill();
}

function lantern(c, x, y, s, asleep) {
  c.strokeStyle = COAL;
  c.lineWidth = s * .09;
  c.beginPath();
  c.arc(x, y - s * .82, s * .2, Math.PI, 0);
  c.stroke();
  poly(c, [[x - s * .42, y - s * .5], [x - s * .14, y - s * .8], [x + s * .14, y - s * .8], [x + s * .42, y - s * .5]], COAL);
  poly(c, [[x - s * .34, y - s * .48], [x + s * .34, y - s * .48], [x + s * .24, y + s * .5], [x - s * .24, y + s * .5]], asleep ? '#2b1c33' : fade(c, [0, y - s * .5, 0, y + s * .5], [[0, '#ffb545'], [.55, '#fff3c4'], [1, '#ff9d2e']]));
  c.lineWidth = s * .055;
  c.beginPath();
  for (const [a, b] of [[-.34, -.24], [0, 0], [.34, .24]]) { c.moveTo(x + s * a, y - s * .48); c.lineTo(x + s * b, y + s * .5); }
  c.stroke();
  box(c, x - s * .31, y + s * .48, s * .62, s * .1, COAL);
  poly(c, [[x - s * .15, y + s * .58], [x + s * .15, y + s * .58], [x, y + s * .82]], COAL);
  poly(c, [[x - s * .4, y - s * .51], [x - s * .13, y - s * .84], [x + s * .13, y - s * .84], [x + s * .4, y - s * .51]], '#e6e2ea');
  if (!asleep) { glow(c, x, y, s * 1.3, '255,214,130', .85); glow(c, x, y, s * 6, '255,150,60', .5); }
}

function house(c, w, h, door, ground, narrow, asleep, next) {
  const d = door.w, ink = d * .0065, left = narrow ? -10 : door.x - d * .7, top = narrow ? door.y - d * .44 : -10, tall = ground - top;
  const row = Math.max(8, door.h / 36), long = row * 2.5;
  c.save();
  c.beginPath();
  c.rect(left, top, w - left + 10, tall);
  c.clip();
  box(c, left, top, w - left + 10, tall, '#2a171b');
  for (let y = top, n = 0; y < ground; y += row, n++) for (let x = left - (n % 2) * long / 2; x < w; x += long) {
    const k = next(.72, 1.16);
    box(c, x + 1, y + 1, long - 2, row - 2, `rgb(${122 * k},${48 * k + next(0, 10)},${42 * k + next(0, 8)})`);
    box(c, x + 1, y + 1, long - 2, 1, 'rgba(255,205,190,.16)');
    if (next() < .05) box(c, x + 1, y, long * next(.4, .95), 2, 'rgba(226,236,255,.75)');
  }
  box(c, left, top, w - left + 10, tall, asleep ? 'rgba(20,12,28,.66)' : fade(c, [0, top, 0, ground], [[0, 'rgba(27,14,24,.62)'], [.5, 'rgba(27,14,24,.34)'], [1, 'rgba(27,14,24,.44)']]));
  if (!narrow) for (let y = top, n = 0; y < ground; y += row * 3, n++) stone(c, left, y, row * (n % 2 ? 3 : 4.4), row * 3 - 1.5, '#9b8c86', '#5d4a50', ink);
  c.restore();

  // Tall windows, if there is a wall for them
  const room = w - (door.x + d * 1.75);
  if (!narrow && room > d * .4) {
    const wide = Math.min(room * .6, d * .5), x = door.x + d * 1.75 + (room - wide) / 2, y = door.y + door.h * .1, high = door.h * .55;
    stone(c, x - 12, y - 12, wide + 24, high + 24, undefined, undefined, ink);
    box(c, x, y, wide, high, asleep ? '#121c3a' : fade(c, [0, y, 0, y + high], [[0, '#ff9e36'], [.6, '#ffdd8c'], [1, '#ffb84d']]));
    for (let i = 1; i < 3; i++) box(c, x + wide * i / 3 - 2, y, 4, high, '#e9e1d6');
    for (let i = 1; i < 4; i++) box(c, x, y + high * i / 4 - 2, wide, 4, '#e9e1d6');
    snowOn(c, x - 18, y + high + 8, wide + 36, 12, next);
    if (!asleep) glow(c, x + wide / 2, y + high / 2, wide * 2, '255,160,70', .4);
  }

  // Stone pillars, and a ledge for the snow
  const beam = door.y - d * .24, post = d * .16;
  for (const x of [door.x - d * .33, door.x + d * 1.33 - post]) {
    stone(c, x, beam, post, ground - beam, undefined, undefined, ink);
    for (let i = 1; i < 5; i++) box(c, x + post * i / 5, beam + d * .12, 1.6, ground - beam - d * .24, 'rgba(27,20,16,.35)');
    stone(c, x - post * .16, beam, post * 1.32, d * .06, undefined, undefined, ink);
    stone(c, x - post * .16, ground - d * .1, post * 1.32, d * .1, undefined, undefined, ink);
  }
  stone(c, door.x - d * .4, beam - d * .1, d * 1.8, d * .12, undefined, undefined, ink);
  for (let x = door.x - d * .37; x < door.x + d * 1.36; x += d * .05) box(c, x, beam - d * .015, d * .026, d * .03, '#84716f');
  stone(c, door.x - d * .45, beam - d * .13, d * 1.9, d * .045, undefined, undefined, ink);
  if (narrow) {  // the edge of the roof
    box(c, 0, top - 6, w, 14, '#3a2622');
    snowOn(c, -10, top - 2, w + 20, d * .1, next);
  }
  snowOn(c, door.x - d * .46, beam - d * .13, d * 1.92, d * .055, next);
}

// With `apart`, two more canvases, the picture comes in three sheets for hall.js: sky here, then the village, then the house
export function paintNight(canvas, door, asleep, apart) {
  let [c, w, h] = ready(canvas);
  const [mid, near] = apart ? apart.map(sheet => ready(sheet, canvas)[0]) : [c, c], next = chance(3), narrow = w < 900 && w < innerHeight * 1.2;
  const ground = door.y + door.h, horizon = ground - Math.min(door.h * .2, 90);
  const ink = Math.max(1.4, door.w * .0065);
  sky(c, w, horizon, asleep, next);
  const edge = narrow ? w : door.x - door.w * .7, size = Math.min(w, innerHeight) * .055;
  const high = [narrow ? w * .87 : edge - size * 1.5, narrow ? Math.max(64, door.y * .22) : innerHeight * .13];
  moon(c, ...high, size * (narrow ? .7 : .8), ink, asleep);
  hills(c, w, horizon + 8, Math.min(horizon * .34, 210), ink, ['#173c30', '#8d8ba6', '#2a5443'], next);
  hills(c, w, horizon + 10, Math.min(horizon * .19, 120), ink, ['#0F5132', '#b3b0c4', '#2a7350'], next);
  c = mid;
  drift(c, w, h, horizon + 2, 5, [[0, '#8f8ba8'], [1, '#a5a1bb']], next, ink);
  village(c, narrow ? 0 : edge * .5, edge * .93, horizon + 14, Math.max(17, innerHeight * .034), ink, asleep, next);
  drift(c, w, h, horizon + 28, 7, [[0, '#a09cb8'], [1, '#aeabc4']], next, ink);
  for (let x = edge * .04; x < edge; x += next(58, 120)) if (Math.abs(x - edge * .5) > edge * .2) feltFir(c, x, horizon + next(34, 50), next(56, 96), ink, next);
  c = near;
  house(c, w, h, door, ground, narrow, asleep, next);
  drift(c, w, h, ground + door.h * .03, 8, [[0, '#aeabc6'], [.5, '#bfbdd4'], [1, '#9894b2']], next, ink);

  // Steps, worn and swept
  const d = door.w;
  for (const [out, down] of [[.34, .02], [.46, .075]]) {
    const y = ground + door.h * down, tall = door.h * .055;
    shadow(c, door.x + d / 2, y + tall, d * (.7 + out), .5, .07);
    stone(c, door.x - d * out, y, d * (1 + out * 2), tall, '#c3b5a8', '#7a6668', ink);
    box(c, door.x - d * out, y, d * (1 + out * 2), tall * .3, '#ebe9f2');
  }
  drift(c, w, h, ground + door.h * .15, 6, [[0, '#b9b6cf'], [.6, '#c6c4da'], [1, '#908ba9']], next, ink);
  for (const side of [-1, 1]) {  // little trees in urns
    const x = door.x + d / 2 + side * d * .93, base = ground + door.h * .12, tall = door.h * .42;
    shadow(c, x, base + 3, d * .24, .5);
    feltFir(c, x, base - d * .13, tall, ink, next);
    if (!asleep) fairyLights(c, x, base - d * .13, tall, next, 9, .2);
    inked(c, ink, () => { c.moveTo(x - d * .1, base - d * .16); c.lineTo(x + d * .1, base - d * .16); c.lineTo(x + d * .065, base); c.lineTo(x - d * .065, base); }, fade(c, [x - d * .1, 0, x + d * .1, 0], [[0, '#c4243c'], [1, '#6d0c1c']]));
    inked(c, ink, () => c.rect(x - d * .12, base - d * .19, d * .24, d * .04), '#c4243c');
    lantern(c, door.x + d / 2 + side * d * .9 - side * d * .02, door.y + door.h * .27, d * .15, asleep);
  }
  if (!asleep) {
    glow(c, door.x + d / 2, ground + door.h * .1, d * 1.5, '255,165,80', .5, .22);
    if (!narrow) glow(c, edge + d * .1, ground + door.h * .16, d * 1.5, '233,150,40', .5, .2);  // it reaches round the corner, onto the street's snow
    glow(c, door.x + d / 2, door.y + door.h * .45, d * 1.15, '255,170,80', .22);
  }
  if (!narrow) {
    for (const [x, tall] of [[w * .012, .44], [w * .062, .24]]) feltFir(c, x, ground + door.h * (.36 - tall * .2), innerHeight * tall, ink, next);
    if (h - ground > door.h * .3) snowman(c, edge * .84, ground + door.h * .33, d * .29, ink);
  }
  for (let i = 0; i < w / 8; i++) {  // snow glitters
    c.globalAlpha = next(.3, 1);
    box(c, next(0, w), next(ground + door.h * .16, h), 1.3, 1.3, i % 5 ? '#fff' : '#ffe3b3');
  }
  c.globalAlpha = 1;
  vignette(c, w, h, '20,11,16', asleep ? .7 : .5);
  if (!narrow) box(c, w * .84, 0, w * .16, h, fade(c, [w * .84, 0, w, 0], [[0, 'rgba(27,14,20,0)'], [1, 'rgba(27,14,20,.6)']]));  // the edge of the house falls away, so the door is what you see
}

// ---- Inside

const GOLD = [[0, '#6d4309'], [.25, '#d9a336'], [.45, '#fff0b8'], [.65, '#c98c1f'], [1, '#5a3605']];
const goldBar = (c, x, y, w, h) => box(c, x, y, w, h, fade(c, w > h ? [0, y, 0, y + h] : [x, 0, x + w, 0], GOLD));

function damask(c, w, h) {  // silk wallpaper: the pattern only shows where it catches the light
  const tile = document.createElement('canvas'), t = tile.getContext('2d');
  tile.width = 52;
  tile.height = 84;
  t.strokeStyle = t.fillStyle = 'rgba(255,170,130,.13)';
  t.lineWidth = 2;
  for (const [x, y] of [[26, 42], [0, 0], [52, 0], [0, 84], [52, 84]]) for (const s of [-1, 1]) {
    t.beginPath();
    t.moveTo(x, y - 30);
    t.bezierCurveTo(x + s * 22, y - 14, x + s * 20, y + 10, x, y + 24);
    t.bezierCurveTo(x + s * 9, y + 6, x + s * 10, y - 8, x, y - 30);
    t.fill();
    t.beginPath();
    t.arc(x + s * 17, y + 14, 6, 0, TAU);
    t.stroke();
  }
  c.fillStyle = c.createPattern(tile, 'repeat');
  c.fillRect(0, 0, w, h);
}

function arch(c, x, y, w, h) {  // x is the middle, y is the top
  c.beginPath();
  c.moveTo(x - w / 2, y + h);
  c.lineTo(x - w / 2, y + w / 2);
  c.arc(x, y + w / 2, w / 2, Math.PI, 0);
  c.lineTo(x + w / 2, y + h);
  c.closePath();
}

function windowOut(c, x, y, w, h, next) {
  for (const [out, fill] of [[14, fade(c, [x - w / 2 - 14, 0, x + w / 2 + 14, 0], GOLD)], [10, '#5b0d18'], [7, fade(c, [x - w / 2, 0, x + w / 2, 0], [[0, '#a58d6c'], [.4, '#fff3da'], [1, '#8f7757']])]]) {
    arch(c, x, y - out, w + out * 2, h + out);
    c.fillStyle = fill;
    c.fill();
  }
  c.save();
  arch(c, x, y, w, h);
  c.clip();
  box(c, x - w / 2, y, w, h, fade(c, [0, y, 0, y + h], [[0, '#0a1a45'], [.55, '#2f4a8f'], [.8, '#7d8fc9'], [1, '#c9d7f7']]));
  glow(c, x + w * .18, y + w * .42, w * .8, '190,210,255', .5);
  for (let i = 0; i < 9; i++) fir(c, x - w / 2 + w * i / 8, y + h * .9, next(h * .16, h * .36), next, {colours: ['#13254a', '#1f3865'], snow: .7});
  box(c, x - w / 2, y + h * .88, w, h * .12, '#dbe5fb');
  c.fillStyle = 'rgba(255,255,255,.85)';
  for (let i = 0; i < w * h / 160; i++) { c.beginPath(); c.arc(x + next(-.5, .5) * w, y + next() * h, next(.4, 1.7), 0, TAU); c.fill(); }
  const bar = Math.max(2.5, w * .03);
  for (const at of [-1 / 6, 1 / 6]) box(c, x + w * at - bar / 2, y, bar, h, '#e6d5b4');
  for (let at = y + w / 2; at < y + h; at += Math.max(34, h * .21)) box(c, x - w / 2, at - bar / 2, w, bar, '#e6d5b4');
  for (const side of [-1, 1]) {  // frost in the corners
    const g = c.createRadialGradient(x + side * w / 2, y + h, 0, x + side * w / 2, y + h, w * .5);
    g.addColorStop(0, 'rgba(255,255,255,.75)');
    g.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = g;
    c.fillRect(x - w / 2, y, w, h);
  }
  c.restore();
}

function velvet(c, x, y, w, h, side) {  // one curtain, tied back
  const folds = 6;
  for (let i = 0; i < folds; i++) {
    const a = i / folds, b = (i + 1) / folds, tie = y + h * .62;
    c.beginPath();
    c.moveTo(x + side * a * w, y);
    c.bezierCurveTo(x + side * a * w, y + h * .35, x + side * a * w * .38, tie - h * .12, x + side * a * w * .34, tie);
    c.quadraticCurveTo(x + side * a * w * .4, y + h * .8, x + side * a * w * .62, y + h);
    c.lineTo(x + side * b * w * .62, y + h);
    c.quadraticCurveTo(x + side * b * w * .4, y + h * .8, x + side * b * w * .34, tie);
    c.bezierCurveTo(x + side * b * w * .38, tie - h * .12, x + side * b * w, y + h * .35, x + side * b * w, y);
    c.closePath();
    c.fillStyle = fade(c, [x + side * a * w * .7, 0, x + side * b * w * .7 + side, 0], [[0, '#3a0510'], [.45, '#c02038'], [.62, '#e2485a'], [1, '#4c0814']]);
    c.fill();
  }
  goldBar(c, Math.min(x, x + side * w * .38), y + h * .61, w * .38, Math.max(4, h * .018));
}

function swag(c, x1, x2, y, sag, next) {
  const at = t => [x1 + (x2 - x1) * t, y + Math.sin(t * Math.PI) * sag], long = x2 - x1;
  for (const [colour, width] of [['#06200f', 3], ['#12502a', 2], ['#3f9a55', 1.1]]) {
    c.strokeStyle = colour;
    c.lineWidth = width;
    c.beginPath();
    for (let i = 0; i < long * 1.6; i++) {
      const [x, up] = at(next()), turn = next(0, TAU), far = next(5, 14);
      c.moveTo(x, up);
      c.lineTo(x + Math.cos(turn) * far, up + Math.sin(turn) * far * .8);
    }
    c.stroke();
  }
  const count = Math.round(long / 26);
  for (let i = 1; i < count; i++) {
    const [x, up] = at(i / count);
    if (i % 2) ball(c, x, up + 5, 6 + i % 3, GLASS[i % 4]);
    else { glow(c, x, up + 3, 24, '255,196,96', .9); ball(c, x, up + 3, 2, ['#fff', '#fff3c9', '#ffd070']); }
  }
}

function pillar(c, x, top, base, w) {
  shadow(c, x + w * .7, (top + base) / 2, w * 1.3, .35, (base - top) / w / 2);
  box(c, x - w / 2, top, w, base - top, fade(c, [x - w / 2, 0, x + w / 2, 0], [[0, '#8c7455'], [.28, '#fff4dd'], [.6, '#dcc6a0'], [1, '#6e583d']]));
  for (let i = 1; i < 6; i++) box(c, x - w / 2 + w * i / 6, top + w * .7, Math.max(1, w * .05), base - top - w * 1.2, 'rgba(88,58,24,.32)');
  goldBar(c, x - w * .66, top, w * 1.32, w * .2);
  goldBar(c, x - w * .58, top + w * .24, w * 1.16, w * .32);
  for (const side of [-1, 1]) ball(c, x + side * w * .5, top + w * .42, w * .19, ['#fff0b8', '#d9a336', '#5a3605']);
  goldBar(c, x - w * .6, base - w * .34, w * 1.2, w * .34);
}

function candles(c, x, y, s) {
  c.strokeStyle = '#d9a336';
  c.lineWidth = Math.max(2, s * .09);
  for (const at of [-1, 0, 1]) {
    c.beginPath();
    c.moveTo(x, y + s * .7);
    c.quadraticCurveTo(x + at * s * .62, y + s * .75, x + at * s * .62, y + s * .1);
    c.stroke();
    box(c, x + at * s * .62 - s * .07, y - s * .34, s * .14, s * .44, '#fff6e0');
    flame(c, x + at * s * .62, y - s * .36, s * .2);
  }
  glow(c, x, y - s * .3, s * 5.5, '255,160,64', .3);
}

function flame(c, x, y, s) {
  glow(c, x, y - s * .5, s * 3.8, '255,196,105', .85);
  c.beginPath();
  c.moveTo(x, y - s * 1.6);
  c.quadraticCurveTo(x + s * .7, y - s * .3, x, y);
  c.quadraticCurveTo(x - s * .7, y - s * .3, x, y - s * 1.6);
  c.fillStyle = '#fffbe2';
  c.fill();
}

function chandelier(c, x, y, r, next) {
  goldBar(c, x - 1.5, 0, 3, y);
  for (const [down, wide, count] of [[.1, .55, 9], [.62, 1, 15]]) {
    const level = y + r * down;
    for (let i = 0; i <= count * 3; i++) {  // strings of crystal
      const t = i / count / 3 * 2 - 1, high = r * (.5 - .32 * t * t), px = x + t * r * wide;
      for (let j = 0; j < 7; j++) {
        const k = j / 7;
        ball(c, px + (x - px) * k * .85, level + Math.sin(k * 3.1) * high * .55 - k * r * .4, 1.5, ['#fff', '#ffe9c0', next() < .5 ? '#b98a4a' : '#9fc0e8']);
      }
      if (i % 2) ball(c, px, level + r * .13 + (i % 4) * 2, 2.4, ['#fff', '#fff2d6', '#a98252']);
    }
    c.strokeStyle = fade(c, [x - r * wide, 0, x + r * wide, 0], GOLD);
    c.lineWidth = Math.max(3, r * .055);
    c.beginPath();
    c.ellipse(x, level, r * wide, r * .13 * wide, 0, 0, TAU);
    c.stroke();
    for (let i = 0; i < count; i++) {
      const turn = i / count * TAU, px = x + Math.cos(turn) * r * wide, py = level + Math.sin(turn) * r * .13 * wide;
      box(c, px - 1.6, py - r * .17, 3.2, r * .16, '#fff8e8');
      flame(c, px, py - r * .17, r * .07);
    }
  }
  for (let j = 0; j < 9; j++) ball(c, x, y + r * (.8 + j * .045), r * .055 * (1 - j / 11), ['#fff', '#ffeccb', '#a07a48']);
  glow(c, x, y + r * .4, r * 3.2, '255,180,90', .24);
}

function gift(c, x, y, w, h, [light, dark], ribbon) {
  box(c, x, y - h, w, h, fade(c, [x, 0, x + w, 0], [[0, light], [1, dark]]));
  box(c, x - 2, y - h, w + 4, h * .2, light);
  goldBar(c, x + w * .42, y - h, w * .16, h);
  c.strokeStyle = ribbon;
  c.lineWidth = Math.max(2.5, w * .06);
  for (const side of [-1, 1]) { c.beginPath(); c.ellipse(x + w / 2 + side * w * .15, y - h - w * .07, w * .15, w * .08, side * -.5, 0, TAU); c.stroke(); }
}

function christmasTree(c, x, base, tall, next) {
  shadow(c, x, base, tall * .36, .75, .16);
  glow(c, x, base - tall * .45, tall * .6, '255,160,70', .14);
  fir(c, x, base, tall, next, {colours: ['#04160d', '#0b3a20', '#1d6a3a', '#3f9458'], wide: .3});
  for (let i = 0; i < 7; i++) {  // gold beads, wound round it
    const y = base - tall * (.86 - i * .125), wide = tall * .3 * ((base - y > 0 ? 1 - (base - y) / tall : 1)) * .98;
    for (let j = 0; j <= 30; j++) { const t = j / 30; ball(c, x - wide + wide * 2 * t, y + t * tall * .035 + Math.sin(t * Math.PI) * tall * .035, Math.max(1.4, tall * .0052), ['#fff3c0', '#e0a933', '#6e4506']); }
  }
  for (let i = 0; i < 4; i++) {  // and gold tinsel, hung in loops
    const down = .2 + i * .2, y = base - tall + tall * .94 * down, reach = tall * .3 * down ** .85 * .92, slope = tall * (i % 2 ? -.035 : .035);
    tinsel(c, x - reach, y - slope, x + reach, y + slope, tall * .06, tall * .02, next);
  }
  for (let i = 0; i < 52; i++) {
    const down = Math.sqrt(next(.02, .92)), out = next(-.88, .88);
    ball(c, x + out * tall * .28 * down ** .85, base - tall + tall * .94 * down + Math.abs(out) * tall * .05, tall * next(.012, .022), GLASS[i % 4]);
  }
  for (let i = 0; i < 90; i++) {
    const down = Math.sqrt(next(.01, .93)), out = next(-.9, .9), px = x + out * tall * .28 * down ** .85, py = base - tall + tall * .94 * down + Math.abs(out) * tall * .05;
    glow(c, px, py, tall * .032, '255,206,120', .85);
    box(c, px - 1, py - 1, 2, 2, '#fffdf0');
  }
  [[-.3, .15, .12, ['#c8203a', '#5c0716'], '#ffe08a'], [.13, .19, .1, ['#1f7a4c', '#06311c'], '#ffd9e8'], [-.13, .13, .16, ['#f1e2c4', '#a48a5f'], '#c8102e'], [.04, .11, .07, ['#7a4bb0', '#2e1450'], '#ffe08a']]
    .forEach(([at, wide, high, colours, ribbon], i) => gift(c, x + at * tall, base + tall * .025 + i * 2, wide * tall, high * tall, colours, ribbon));
}

function tinsel(c, x1, y1, x2, y2, sag, thick, next) {  // a gold feather garland, brightest where it faces you
  const at = t => [x1 + (x2 - x1) * t, y1 + (y2 - y1) * t + Math.sin(t * Math.PI) * sag];
  for (const [colour, width, reach] of [['#5c3a06', 1.5, 1], ['#b87d14', 1.1, 1], ['#f0c14a', .8, .85], ['#fff0b0', .6, .5]]) {
    c.strokeStyle = colour;
    c.lineWidth = Math.max(.6, thick * .14 * width);
    c.beginPath();
    for (let i = 0; i < (x2 - x1) * 2.2; i++) {
      const [x, y] = at(next()), turn = next(0, TAU), far = thick * reach * next(.4, 1);
      c.moveTo(x, y);
      c.lineTo(x + Math.cos(turn) * far, y + Math.sin(turn) * far);
    }
    c.stroke();
  }
}

// The middle bay is a fireplace. hall.js asks for the same numbers, to make the fire move
export function hearth(w, floor) {
  const small = floor < 300 || w < 700, bays = Math.max(2, Math.round(w / (small ? 210 : 330))) | 1, bay = w / bays, wide = Math.min(bay * 1.2, floor * .8);
  return {small, bays, bay, x: w / 2, wide, shelf: floor * .47, fireW: wide * .66, fireH: floor * .33};
}

function stocking(c, x, y, s) {
  c.save();
  c.translate(x, y);
  c.rotate(.07);
  shadow(c, s * .14, s * .62, s * .55, .5, 1.1);
  c.beginPath();
  c.moveTo(-s * .2, 0);
  c.lineTo(s * .2, 0);
  c.lineTo(s * .2, s * .62);
  c.bezierCurveTo(s * .22, s * .82, -s * .1, s * 1.12, -s * .36, s * 1.06);
  c.bezierCurveTo(-s * .56, s, -s * .5, s * .8, -s * .34, s * .74);
  c.quadraticCurveTo(-s * .2, s * .68, -s * .2, s * .5);
  c.closePath();
  c.fillStyle = fade(c, [-s * .3, 0, s * .25, 0], [[0, '#7d0c1c'], [.5, '#cf2138'], [1, '#6d0918']]);
  c.fill();
  c.save();
  c.clip();
  ball(c, -s * .44, s * .95, s * .17, ['#fff3dc', '#e3cda6', '#a88a5c']);
  ball(c, s * .22, s * .74, s * .15, ['#fff3dc', '#e3cda6', '#a88a5c']);
  c.restore();
  c.beginPath();
  c.roundRect(-s * .27, -s * .06, s * .54, s * .25, s * .08);
  c.fillStyle = fade(c, [0, -s * .06, 0, s * .2], [[0, '#fffaf0'], [1, '#cdbb9c']]);
  c.fill();
  c.restore();
}

function bow(c, x, y, s) {
  for (const side of [-1, 1]) {
    c.fillStyle = fade(c, [x, y, x + side * s, y], [[0, '#7d0c1c'], [.6, '#de2f46'], [1, '#8f1023']]);
    c.beginPath();
    c.moveTo(x, y);
    c.bezierCurveTo(x + side * s * .5, y - s * .8, x + side * s * 1.2, y - s * .5, x + side * s, y + s * .05);
    c.quadraticCurveTo(x + side * s * .6, y + s * .4, x, y);
    c.fill();
    poly(c, [[x, y], [x + side * s * .25, y], [x + side * s * .7, y + s * 1.15], [x + side * s * .4, y + s]], '#a81529');
  }
  ball(c, x, y, s * .22, ['#ff8d9a', '#c3122f', '#4d0410']);
}

function fireplace(c, w, floor, top, next) {
  const {x, wide, shelf, fireW, fireH, small} = hearth(w, floor), left = x - wide / 2, mouth = floor - fireH, deep = Math.max(8, floor * .035);
  // The chimney breast, in dark wood, with a wreath on it
  shadow(c, x, (top + floor) / 2, wide * .72, .6, floor / wide);
  box(c, left + wide * .06, top, wide * .88, floor - top, fade(c, [left, 0, left + wide, 0], [[0, '#2a0f08'], [.2, '#5b2816'], [.5, '#6f351d'], [.8, '#5b2816'], [1, '#2a0f08']]));
  c.strokeStyle = '#b07d2c';
  c.lineWidth = 2;
  c.strokeRect(left + wide * .13, top + (shelf - top) * .14, wide * .74, (shelf - top) * .72);
  const round = Math.min((shelf - top) * .25, wide * .17), high = shelf - round * 1.75;
  for (const [colour, width] of [['#06200f', 3], ['#12502a', 2], ['#3f9a55', 1.1]]) {
    c.strokeStyle = colour;
    c.lineWidth = width;
    c.beginPath();
    for (let i = 0; i < round * 11; i++) {
      const turn = next(0, TAU), out = round * next(.78, 1), lean = turn + next(.4, 1.2);
      c.moveTo(x + Math.cos(turn) * out, high + Math.sin(turn) * out);
      c.lineTo(x + Math.cos(turn) * out + Math.cos(lean) * round * .3, high + Math.sin(turn) * out + Math.sin(lean) * round * .3);
    }
    c.stroke();
  }
  for (let i = 0; i < 12; i++) ball(c, x + Math.cos(i * TAU / 12) * round * .9, high + Math.sin(i * TAU / 12) * round * .9, round * .1, GLASS[i % 4]);
  bow(c, x, high + round * .85, round * .42);
  // The surround, in pale stone
  const stoneAt = [[0, '#8b765c'], [.12, '#d6c2a0'], [.5, '#e6d4b3'], [.88, '#d6c2a0'], [1, '#8b765c']];
  box(c, left, shelf, wide, floor - shelf, fade(c, [left, 0, left + wide, 0], stoneAt));
  box(c, left, shelf + deep, wide, mouth - shelf, fade(c, [0, shelf + deep, 0, mouth], [[0, 'rgba(60,30,10,.55)'], [.4, 'rgba(60,30,10,.12)'], [1, 'rgba(120,50,10,.3)']]));
  for (const side of [-1, 1]) for (let i = 0; i < 4; i++) box(c, x + side * (fireW / 2 + (wide - fireW) / 2 * (.24 + i * .17)) - 1, mouth + 6, 2, fireH - 18, 'rgba(90,58,24,.4)');
  // The firebox: brick, lit from below
  box(c, x - fireW / 2 - 4, mouth - 4, fireW + 8, fireH + 4, '#4a2a16');
  box(c, x - fireW / 2, mouth, fireW, fireH, '#1c0a05');
  c.save();
  c.beginPath();
  c.rect(x - fireW / 2, mouth, fireW, fireH);
  c.clip();
  const brick = Math.max(7, fireH / 11);
  for (let row = 0; row * brick < fireH; row++) for (let i = -1; i < fireW / brick / 2.4 + 1; i++)
    box(c, x - fireW / 2 + (i + (row % 2) / 2) * brick * 2.4 + 1, mouth + row * brick + 1, brick * 2.4 - 2, brick - 2, `rgba(${150 + row * 9},${54 + row * 5},24,${next(.28, .5)})`);
  box(c, x - fireW / 2, mouth, fireW, fireH * .5, fade(c, [0, mouth, 0, mouth + fireH * .5], [[0, 'rgba(8,2,0,.85)'], [1, 'rgba(8,2,0,0)']]));
  glow(c, x, floor - fireH * .2, fireW * .7, '255,110,28', .6);
  for (const [colour, tall, count] of [['rgba(226,72,14,.75)', .78, 7], ['rgba(255,150,30,.85)', .6, 6], ['rgba(255,226,120,.95)', .38, 5]]) for (let i = 0; i < count; i++) {
    const at = x + ((i + .5) / count - .5) * fireW * .62, up = fireH * tall * (1 - Math.abs(i + .5 - count / 2) / count * 1.1) * next(.75, 1), fat = fireW * .075, base = floor - fireH * .14, lean = next(-.6, .6) * fat;
    c.beginPath();
    c.moveTo(at + lean, base - up);
    c.bezierCurveTo(at + fat * .2, base - up * .55, at + fat * 1.5, base - up * .3, at + fat * .7, base);
    c.lineTo(at - fat * .7, base);
    c.bezierCurveTo(at - fat * 1.5, base - up * .35, at - fat * .1, base - up * .6, at + lean, base - up);
    c.fillStyle = colour;
    c.fill();
  }
  c.lineCap = 'round';
  for (const [from, to, y] of [[-.34, .3, .1], [-.26, .36, .17], [-.2, .16, .24]]) for (const [colour, width] of [['#8a3a10', .115], ['#1a0803', .09], ['#4a200c', .025]]) {
    c.strokeStyle = colour;
    c.lineWidth = fireH * width;
    c.beginPath();
    c.moveTo(x + from * fireW, floor - fireH * y);
    c.lineTo(x + to * fireW, floor - fireH * (y + .04));
    c.stroke();
  }
  c.restore();
  // The shelf, with a garland, candles and stockings
  box(c, left - wide * .05, shelf - deep * .4, wide * 1.1, deep, fade(c, [0, shelf - deep * .4, 0, shelf + deep * .6], [[0, '#fffaf0'], [.5, '#e2cfae'], [1, '#80684a']]));
  const count = small ? 3 : 5, size = Math.min((mouth - shelf) * 1.5, wide * .19, floor * .17);
  for (let i = 0; i < count; i++) stocking(c, x + (i - (count - 1) / 2) * wide * (small ? .27 : .125), shelf + deep * .8, size);
  for (const side of [-1, 1]) for (const [at, tall] of [[.36, 1], [.43, .7]]) {
    const cx = x + side * wide * at, up = floor * .05 * tall;
    box(c, cx - 3, shelf - deep * .4 - up, 6, up, '#fff6e0');
    flame(c, cx, shelf - deep * .4 - up, Math.max(4, floor * .014));
  }
  swag(c, left - wide * .04, x, shelf - deep * .3, deep * .7, next);
  swag(c, x, left + wide * 1.04, shelf - deep * .3, deep * .7, next);
  glow(c, x, floor - fireH * .3, wide * 1.3, '255,120,36', .15);
}

function rug(c, w, top, deep) {  // it lies in front of the fire, seen at the same slant as the boards
  const wide = Math.min(w * .3, 340), out = y => 1 + y * .5;
  const strip = (from, to, k, colour) => poly(c, [[w / 2 - wide * k * out(from), top + deep * from], [w / 2 + wide * k * out(from), top + deep * from], [w / 2 + wide * k * out(to), top + deep * to], [w / 2 - wide * k * out(to), top + deep * to]], colour);
  strip(0, 1, 1, '#a5834c');
  strip(.02, .98, .98, '#3f0d14');
  strip(.07, .93, .91, '#8d6530');
  strip(.085, .915, .895, '#58151d');
  strip(.2, .8, .74, '#8d6530');
  strip(.215, .785, .725, '#360a11');
  for (let row = 0; row < 5; row++) for (let i = -7; i <= 7; i++) {
    const y = .3 + row * .1, x = w / 2 + (i + (row % 2) / 2) * wide * .1 * out(y), s = wide * .026 * out(y), at = top + deep * y;
    if (Math.abs(i + .5) < 7) poly(c, [[x, at - s * .5], [x + s, at], [x, at + s * .5], [x - s, at]], row % 2 ? '#87602b' : '#742531');
  }
}

function floorboards(c, w, h, top, sharp, canvas, next) {
  const deep = h - top, far = top - Math.max(260, top * .9);
  box(c, 0, top, w, deep, fade(c, [0, top, 0, top + 420], [[0, '#7c4318'], [.4, '#5e3012'], [1, '#371a0a']]));
  const rows = [0];
  for (let y = 0, step = 9; y < deep; step *= 1.26) rows.push(y += Math.min(step, 90));
  for (let r = 0; r + 1 < rows.length; r++) {
    const y1 = top + rows[r], y2 = top + rows[r + 1], k1 = (y1 - far) / (top - far), k2 = (y2 - far) / (top - far), wide = 46;
    for (let i = -Math.ceil(w / wide / 2) - 1; i <= w / wide / 2 + 1; i++) {
      const at = i * wide + (r % 2) * wide / 2, light = (i + r) % 2 === 0;
      poly(c, [[w / 2 + at * k1, y1], [w / 2 + (at + wide) * k1, y1], [w / 2 + (at + wide) * k2, y2], [w / 2 + at * k2, y2]], `rgba(${light ? '255,190,110' : '30,8,0'},${next(.03, .15)})`);
    }
    box(c, 0, y1, w, 1, 'rgba(25,8,0,.35)');
  }
  c.save();  // polished, so the room is in it upside down
  c.beginPath();
  c.rect(0, top, w, Math.min(deep, top));
  c.clip();
  c.globalAlpha = .34;
  c.translate(0, top * 2);
  c.scale(1, -1);
  c.drawImage(canvas, 0, 0, w * sharp, top * sharp, 0, 0, w, top);
  c.restore();
  box(c, 0, top, w, deep, fade(c, [0, top, 0, top + Math.min(deep, 380)], [[0, 'rgba(60,26,8,0)'], [1, 'rgba(48,20,6,.86)']]));
}

// With `front`, one more canvas, the trees and the dark corners are painted on it, so hall.js can stand them nearer
export function paintHall(canvas, floor, front) {
  let [c, w, h, sharp] = ready(canvas);
  const next = chance(11), {small, bays, bay} = hearth(w, floor), middle = (bays - 1) / 2;
  const dado = floor * .15, rail = small ? 26 : 34;
  box(c, 0, 0, w, floor, fade(c, [0, 0, 0, floor], [[0, '#2e0d0b'], [.45, '#6e241c'], [1, '#4c1511']]));
  damask(c, w, floor);
  const cornice = rail + (small ? 14 : 24), sill = floor - dado;
  for (let i = 0; i < bays; i++) {
    if (i === middle) continue;  // the fireplace is there
    const x = bay * (i + .5), wide = Math.min(bay * .5, (sill - cornice) * .62), top = cornice + (sill - cornice) * .13;
    windowOut(c, x, top, wide, sill - top - 6, next);
    for (const side of [-1, 1]) velvet(c, x + side * (wide * .5 + 24), top - 16, wide * .42, sill - top + 14, -side);
    goldBar(c, x - wide * .5 - 34, top - 22, wide + 68, 8);
    glow(c, x, (top + sill) / 2, wide * 1.5, '110,150,255', .2);
  }
  // Mahogany below the rail
  box(c, 0, sill, w, dado, fade(c, [0, sill, 0, floor], [[0, '#6b2f14'], [.5, '#4a1c0b'], [1, '#2b0e05']]));
  for (let x = -bay / 6; x < w; x += bay / 3) {
    c.strokeStyle = '#a8761f';
    c.lineWidth = 1.5;
    c.strokeRect(x + 9, sill + dado * .24, bay / 3 - 18, dado * .5);
    box(c, x + 11, sill + dado * .24 + 2, bay / 3 - 22, 2, 'rgba(0,0,0,.4)');
  }
  goldBar(c, 0, sill - 3, w, Math.max(5, dado * .1));
  goldBar(c, 0, floor - Math.max(4, dado * .09), w, Math.max(4, dado * .09));
  const post = Math.max(15, Math.min(bay * .11, 38));
  for (let i = 0; i <= bays; i++) if (Math.abs(i - bays / 2) > 1) pillar(c, bay * i, cornice, floor, post);
  // The cornice
  box(c, 0, 0, w, cornice, fade(c, [0, 0, 0, cornice], [[0, '#3b2a1b'], [.6, '#b89b70'], [1, '#76593a']]));
  fireplace(c, w, floor, cornice, next);
  for (let x = 0; x < w; x += 15) box(c, x, cornice - 9, 8, 6, '#fff1d2');
  goldBar(c, 0, cornice - 3, w, 5);
  goldBar(c, 0, cornice - 15, w, 3);
  for (let i = 0; i < bays; i++) swag(c, bay * i, bay * (i + 1), cornice + 6, small ? 13 : 30, next);
  for (let i = 0; i <= bays; i++) if (Math.abs(i - bays / 2) > 1 && (!small || i % 2)) candles(c, bay * i, cornice + (sill - cornice) * .42, Math.max(13, post * .8));
  if (!small && w > 1000) for (const side of [-1, 1]) chandelier(c, w / 2 + side * Math.min(w * .4, 620), cornice + 26, Math.min(floor * .16, 96), next);
  floorboards(c, w, h, floor, sharp, canvas, next);
  if (h - floor > 60) rug(c, w, floor + 26, Math.min(230, (h - floor) * .6));
  c.save();  // moonlight through each window, lying on the floor
  c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < bays; i++) {
    if (i === middle) continue;
    const x = bay * (i + .5), lean = (x - w / 2) * .35, wide = bay * .22;
    poly(c, [[x - wide, floor], [x + wide, floor], [x + wide * 1.7 + lean, floor + 240], [x - wide * 1.7 + lean, floor + 240]], fade(c, [0, floor, 0, floor + 240], [[0, 'rgba(130,165,255,.2)'], [1, 'rgba(130,165,255,0)']]));
  }
  c.restore();
  glow(c, w / 2, floor + 30, w * .55, '255,140,50', .5, .3);
  if (front) c = ready(front, canvas)[0];
  const trees = w >= 900 && floor > 230, tall = Math.min(floor * .84, 620), x = Math.max(50, (w - 1060) / 4 + 14);
  if (trees) {
    christmasTree(c, x, floor + 34, tall, next);
    christmasTree(c, w - x, floor + 34, tall, next);
  }
  for (let i = 0; i < 26; i++) glow(c, next(0, w), next(cornice, floor), next(4, 15), '255,214,150', next(.08, .3));  // dust in the light
  vignette(c, w, h, '16,5,2', .66);
  if (trees) for (const at of [x, w - x]) star(c, at, floor + 34 - tall * 1.005, tall * .045);
}
