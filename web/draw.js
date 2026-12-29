// Everything here is drawn in SVG. No images, no markup strings.
const YARN = [  // body, pattern, motif
  ['#0F5132', '#B3122B', '#FFF1CF'], ['#FF5FA2', '#E9A820', '#0F5132'],
  ['#E9A820', '#FF5FA2', '#8E0E22'], ['#FFF1CF', '#0F5132', '#D81E5B'],
  ['#6B2D8C', '#E9A820', '#FF9CC7'], ['#137C8B', '#FF5FA2', '#FFE08A']];
const BULBS = ['#FF5FA2', '#E9A820', '#7CE0FF', '#FFF1CF', '#FF4336', '#7DDB5B'];
const COAL = '#1B1410';
const MOTIFS = {
  camera: '..###......|.#########.|###########|####...####|###.###.###|###.###.###|####...####|###########|...........',
  telephone: '.#########.|###.....###|###.....###|....###....|..#######..|.###...###.|.##.###.##.|.###...###.|.#########.',
  house: '.....#.....|....###....|...#####...|..#######..|.#########.|..#######..|..##...##..|..##...##..|..##...##..',
  bowl: '...#..#....|..#..#.....|...#..#....|...........|###########|.#########.|.#########.|..#######..|....###....',
  book: '...........|####...####|#####.#####|#.###.###.#|#####.#####|#.###.###.#|#####.#####|.####.####.|.....#.....',
  note: '....######.|....######.|....#....#.|....#....#.|....#....#.|..###..###.|.####.####.|.####.####.|..##...##..',
  cake: '.....#.....|.....#.....|..#######..|..#######..|...........|.#########.|.#########.|###########|###########',
  boat: '.....#.....|.....##....|.....###...|...#.####..|..##.#####.|.###.#.....|###########|.#########.|..#######..',
  cup: '..#..#.....|...#..#....|...........|.#######...|.########..|.#######.#.|.########..|..#####....|.#######...',
  heart: '..##...##..|.####.####.|###########|###########|.#########.|..#######..|...#####...|....###....|.....#.....',
  chess: '..#.#.#.#..|..#######..|..#######..|...#####...|...#####...|...#####...|..#######..|.#########.|###########',
  envelope: '###########|##.......##|#.#.....#.#|#..#...#..#|#...#.#...#|#....#....#|#.........#|###########|...........'};
const PATTERNS = [
  (x, y) => y % 5 === 0,
  (x, y) => (x + y) % 6 === 0 || (x - y + 60) % 6 === 0,
  (x, y) => y % 4 === 0 && x % 3 === 0,
  (x, y) => (y % 8) === [0, 1, 2, 3, 2, 1][x % 6]];

export function el(name, attributes = {}, ...children) {
  const node = document.createElementNS('http://www.w3.org/2000/svg', name);
  for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
  node.append(...children);
  return node;
}

function knitted(columns, rows, colourAt, dark) {
  const paths = new Map();
  for (let y = 0; y < rows; y++) for (let x = 0; x < columns; x++) {
    const colour = colourAt(x, y);
    if (!colour) continue;
    paths.set(colour, (paths.get(colour) || '') + `M${x * 6 + .3} ${y * 5}l2.7 2.6 2.7-2.6v3l-2.7 2.6-2.7-2.6z`);
  }
  const group = el('g');
  const back = [];
  for (let y = 0; y < rows; y++) for (let x = 0; x < columns; x++) if (colourAt(x, y)) back.push(`M${x * 6} ${y * 5}h6v6h-6z`);
  group.append(el('path', {d: back.join(''), fill: dark}));
  for (const [fill, d] of paths) group.append(el('path', {d, fill}));
  return group;
}

// A small repeatable shuffle, so a drawing is the same every time
function shuffler(seed) {
  let n = seed * 9301 + 49297;
  return (low = 0, high = 1) => { n = (n * 16807 + 11) % 2147483647; return low + (n % 10000) / 10000 * (high - low); };
}

function gradient(id, stops, attributes = {cx: '38%', cy: '30%', r: '78%'}, kind = 'radialGradient') {
  return el(kind, {id, ...attributes}, ...stops.map(([offset, colour]) => el('stop', {offset, 'stop-color': colour})));
}

const line = (d, stroke, width, more = {}) => el('path', {d, fill: 'none', stroke, 'stroke-width': width, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', ...more});
const shape = (d, fill, width = 2.6, more = {}) => el('path', {d, fill, stroke: COAL, 'stroke-width': width * .5, 'stroke-linejoin': 'round', ...more});
const dot = (cx, cy, r, fill, width = 0) => el('circle', {cx, cy, r, fill, ...(width && {stroke: COAL, 'stroke-width': width * .5})});

// Eight felt puppets. The first four are the invented cast
const LOOKS = [
  {skin: ['#F2B98A', '#D98E5B'], hair: 'waves', colour: '#3A1F16', hat: 'bobble', wide: 42, tall: 45, nose: 'button', extra: 'earrings'},
  {skin: ['#E9A877', '#C67C4C'], hair: 'beard', colour: '#7A4A25', hat: 'sock', wide: 44, tall: 43, nose: 'potato', extra: ''},
  {skin: ['#B97748', '#8F5430'], hair: 'curls', colour: '#241512', hat: 'flaps', wide: 46, tall: 42, nose: 'button', extra: 'freckles'},
  {skin: ['#F8D2B0', '#E3A57C'], hair: 'moustache', colour: '#E9E2D4', hat: 'antlers', wide: 39, tall: 47, nose: 'long', extra: 'glasses'},
  {skin: ['#8E5533', '#673A20'], hair: 'plaits', colour: '#1E1311', hat: 'flaps', wide: 43, tall: 44, nose: 'button', extra: 'glasses'},
  {skin: ['#FAD9BC', '#EBB08C'], hair: 'bob', colour: '#C4502A', hat: 'sock', wide: 41, tall: 45, nose: 'long', extra: 'freckles'},
  {skin: ['#D79A67', '#B37443'], hair: 'curls', colour: '#8C8790', hat: 'bobble', wide: 45, tall: 43, nose: 'potato', extra: 'glasses'},
  {skin: ['#704024', '#4F2B18'], hair: 'beard', colour: '#17100F', hat: 'antlers', wide: 43, tall: 45, nose: 'potato', extra: 'earrings'}];

function hairBehind(style, colour, wide) {
  const left = 100 - wide, right = 100 + wide, g = el('g');
  if (style === 'waves') g.append(shape(`M${left + 4} 44q-22 22-10 44-10 16 2 32 12 10 26 2H${right - 12}q14 8 26-2 12-16 2-32 12-22-10-44z`, colour));
  if (style === 'bob') g.append(shape(`M${left} 46q-16 30-6 60 20 10 34-2h${wide * 2 - 56}q14 12 34 2 10-30-6-60z`, colour));
  if (style === 'curls') for (const [x, y, r] of [[left, 56, 15], [left - 5, 76, 15], [left + 2, 95, 13], [right, 56, 15], [right + 5, 76, 15], [right - 2, 95, 13]]) g.append(dot(x, y, r, colour, 2.6));
  if (style === 'plaits') for (const x of [left - 3, right + 3]) {
    for (let y = 74; y < 142; y += 13) g.append(el('ellipse', {cx: x, cy: y, rx: 10, ry: 9, fill: colour, stroke: COAL, 'stroke-width': 1.32}));
    g.append(shape(`M${x - 9} 146h18l3 16h-24z`, colour), line(`M${x - 8} 145h16`, '#FF5FA2', 6));
  }
  return g;
}

function hatFor(kind, [body, trim, picture], pattern, next) {
  const g = el('g');
  const dome = (columns, rows) => knitted(columns, rows, (x, y) => {
    const across = (x + .5) / columns * 2 - 1, up = 1 - y / rows;
    return across * across + up * up * .93 > 1 ? null : PATTERNS[(pattern + 1) % 4](x, y + 2) ? trim : body;
  }, COAL);
  const place = (node, x, y) => { node.setAttribute('transform', `translate(${x} ${y})`); return node; };
  const brim = () => {
    const band = el('g', {}, el('rect', {x: 52, y: 35, width: 96, height: 17, rx: 8.5, fill: picture, stroke: COAL, 'stroke-width': 1.43}));
    for (let x = 60; x < 144; x += 7) band.append(line(`M${x} 39v9`, COAL, 1.6, {opacity: .35}));
    return band;
  };
  if (kind === 'antlers') {
    for (const side of [-1, 1]) g.append(el('g', {transform: `translate(100 0) scale(${side} 1)`},
      line('M24 38q10-14 8-34M31 22q16 0 20-13M32 12q-10-1-13-10', '#5c3517', 12), line('M24 38q10-14 8-34M31 22q16 0 20-13M32 12q-10-1-13-10', '#B9793F', 10)));
  }
  if (kind === 'flaps') for (const side of [-1, 1]) {
    const x = 100 + side * 47;
    g.append(shape(`M${x - 11} 42h22l-2 36q-9 12-18 0z`, body), line(`M${x} 84q${side * 5} 14 0 30`, trim, 4.5), dot(x, 118, 6, picture, 2));
  }
  if (kind === 'sock') {
    g.append(shape('M56 40Q62-2 112-2q44 2 52 48-14-20-32-16 14 6 12 12z', body), line('M72 18q30-14 62 0M64 30q34-10 74 2', trim, 6), line('M146 14q8 10 12 22', trim, 6));
    pompom(g, 165, 53, 12, picture, next);
  } else {
    g.append(place(dome(15, 8), 55, 2));
    pompom(g, 100, 1, 14, picture, next);
  }
  g.append(brim());
  return g;
}

function pompom(into, x, y, r, colour, next) {
  into.append(dot(x, y, r, colour, 2.6));
  let light = '', dark = '';
  for (let i = 0; i < 26; i++) {
    const turn = i / 26 * Math.PI * 2, from = next(1, r * .5), to = r * next(.8, 1.16);
    const d = `M${x + Math.cos(turn) * from} ${y + Math.sin(turn) * from}L${x + Math.cos(turn) * to} ${y + Math.sin(turn) * to}`;
    if (i % 2) light += d; else dark += d;
  }
  into.append(line(dark, COAL, 1.3, {opacity: .5}), line(light, '#fff', 1.8, {opacity: .55}));
}

// Fairy lights: a dull bulb, and on top of it the same bulb lit. Only the lit one fades, which is cheap to draw
const halos = name => BULBS.map((c, i) => gradient(`${name}${i}`, [['0', '#fff', 0], ['.18', c], ['.45', c], ['1', c]], {cx: '50%', cy: '50%', r: '50%'}));
function fadeOut(svg, name) {
  svg.querySelectorAll(`[id^="${name}"]`).forEach(g => [...g.children].forEach((stop, i) => stop.setAttribute('stop-opacity', [.95, .75, .28, 0][i])));
}
function lit(delay, ...nodes) {
  const g = el('g', {class: 'lit'}, ...nodes);
  g.style.animationDelay = `${-delay}s`;
  return g;
}
const speck = (name, i, x, y) => el('g', {}, dot(x, y, 2.7, BULBS[i % 6], 1.2), lit((i * 7 % 13) / 5, dot(x, y, 15, `url(#${name}${i % 6})`), dot(x, y, 2.6, '#fffdf0')));

export function drawSinger(singer) {
  const {motif, bulbs, threads, pattern, colours, fit} = singer.sweater;
  const wool = YARN[colours], [body, trim, picture] = wool;
  const id = Number(singer.id.slice(1)), next = shuffler(id + 3);
  const look = LOOKS[(id - 1 + LOOKS.length) % LOOKS.length], {wide, tall} = look;
  const big = fit === 'too big';
  const columns = big ? 25 : 21, rows = big ? 25 : 21;
  const art = MOTIFS[motif].split('|'), artX = (columns - 11) / 2 | 0, artY = 6;
  const left = 100 - columns * 3, top = 108;
  const colourAt = (x, y) => {
    const edge = Math.min(x, columns - 1 - x);
    if (edge < 3 - y) return null;  // round shoulders
    if (fit === 'unravelling' && y > rows - 5 && (x * 7 + y * 3 + id) % 5 < y - rows + 5) return null;
    if (y >= rows - 3) return x % 2 ? trim : body;
    if (art[y - artY]?.[x - artX] === '#') return picture;
    if (y >= artY - 1 && y <= artY + 9 && x >= artX - 1 && x <= artX + 11) return body;
    return PATTERNS[pattern](x, y) ? trim : body;
  };
  const figure = el('g', {class: 'figure'}), felt = `felt-${singer.id}`, shade = `shade-${singer.id}`;
  const svg = el('svg', {viewBox: '0 -14 200 314', 'aria-hidden': 'true'},
    el('defs', {}, ...halos(`halo-${singer.id}-`), gradient(felt, [['0', '#fff3e4'], ['.2', look.skin[0]], ['.6', look.skin[0]], ['.9', look.skin[1]], ['1', '#3b1a10']], {cx: '40%', cy: '30%', r: '82%'}),
      gradient(`eye-${singer.id}`, [['0', '#fff'], ['.6', '#f6f1ea'], ['1', '#a99c98']], {cx: '45%', cy: '40%', r: '62%'}), gradient(`iris-${singer.id}`, [['0', '#e2a45a'], ['.6', '#7a4519'], ['1', '#2b1407']], {cx: '50%', cy: '65%', r: '60%'}),
      gradient(`boot-${singer.id}`, [['0', '#a9683f'], ['.45', '#5A2E1B'], ['1', '#1f0c05']]), gradient(`nose-${singer.id}`, [['0', '#ffd9cf'], ['.3', id % 2 ? '#E23B4E' : '#F07A3C'], ['1', id % 2 ? '#7a0f20' : '#8a3208']]),
      gradient(`round-${singer.id}`, [['0', '#fff'], ['.35', '#fff'], ['.6', '#000'], ['1', '#000']], {cx: '38%', cy: '22%', r: '95%'}),
      gradient(shade, [['0', '#000', 0], ['.3', '#000'], ['.7', '#000'], ['1', '#000']], {x1: 0, x2: 1}, 'linearGradient')), figure);
  svg.querySelectorAll(`#${shade} stop`).forEach((stop, i) => stop.setAttribute('stop-opacity', [.42, 0, 0, .5][i]));
  svg.querySelectorAll(`#round-${singer.id} stop`).forEach((stop, i) => stop.setAttribute('stop-opacity', [.2, .05, 0, .36][i]));
  fadeOut(svg, `halo-${singer.id}-`);
  const put = (...nodes) => figure.append(...nodes);

  // Striped stockings and boots with fluffy tops
  for (const x of [79, 121]) {
    const out = x < 100 ? -1 : 1;
    put(line(`M${x} 214v50`, COAL, 20), line(`M${x} 214v50`, trim, 18));
    for (let y = 224; y < 262; y += 11) put(line(`M${x - 7} ${y}h14`, picture, 5, {'stroke-linecap': 'butt'}));
    put(shape(`M${x - 11} 262h22v14q${out > 0 ? 17 : 0} 1 ${out > 0 ? 17 : 0} 15H${x - 11 - (out < 0 ? 17 : 0)}q0-14 ${out < 0 ? 17 : 0}-15z`, `url(#boot-${singer.id})`), line(`M${x - 5} 268v10`, '#fff', 2, {opacity: .35}), el('rect', {x: x - 9, y: 214, width: 18, height: 46, fill: `url(#${shade})`}),
      el('rect', {x: x - 14, y: 256, width: 28, height: 10, rx: 5, fill: '#FFF1CF', stroke: COAL, 'stroke-width': 1.32}));
  }
  put(hairBehind(look.hair, look.colour, wide));

  const long = big ? 19 : 15;
  for (const side of [-1, 1]) {
    const sleeve = knitted(6, long, (x, y) => Math.min(x, 5 - x) < 2 - y ? null : y >= long - 3 ? (x % 2 ? picture : trim) : PATTERNS[pattern](x, y) ? trim : body, COAL);
    const end = long * 5, mitten = el('g', {transform: `translate(18 ${end}) scale(${side * (big ? .72 : 1)} ${big ? .72 : 1})`},
      shape('M-11 -4h22v14q0 14-11 14t-11-14z', picture), shape('M-9 3q-12-3-12 6 1 7 12 5z', picture), line('M-5 6h10M-5 12h10', COAL, 1.5, {opacity: .35}));
    const arm = el('g', {class: side > 0 ? 'arm-wave' : ''}, mitten, sleeve, el('path', {d: `M12 0H24L36 10V${end}H0V10z`, fill: `url(#${shade})`}));
    const x = side < 0 ? left - 10 : left + columns * 6 - 26;
    put(el('g', {transform: `translate(${x} ${top + 13}) rotate(${side * -14} 18 0)`}, arm));
  }
  const sweater = el('g', {transform: `translate(${left} ${top})`}, knitted(columns, rows, colourAt, COAL),
    el('path', {d: `M18 0H${columns * 6 - 18}L${columns * 6} 15V${rows * 5 - (fit === 'unravelling' ? 22 : 0)}H0V15z`, fill: `url(#${shade})`}),
    el('path', {d: `M18 0H${columns * 6 - 18}L${columns * 6} 15V${rows * 5 - (fit === 'unravelling' ? 22 : 0)}H0V15z`, fill: `url(#round-${singer.id})`}),
    el('ellipse', {cx: columns * 3, cy: 9, rx: 44, ry: 13, fill: '#000', opacity: .3}));
  put(sweater);

  // One bulb for each week waiting. Hung from the hem upwards
  const shown = Math.min(bulbs, 40), each = 8, span = columns * 6 - 16;
  for (let row = 0; row * each < shown; row++) {
    const inRow = Math.min(each, shown - row * each), y = rows * 5 - 17 - row * 19;
    const spots = Array.from({length: inRow}, (_, i) => [8 + span * (i + .5) / inRow, y + (i % 2 ? 5 : 0)]);
    sweater.append(line(`M2 ${y - 5}` + spots.map(([x, at]) => `L${x} ${at - 3}`).join('') + `L${columns * 6 - 2} ${y - 5}`, '#173a25', 2.4));
    spots.forEach(([x, at], i) => {
      const colour = BULBS[(i + row) % BULBS.length];
      const glass = `M${x} ${at + 12}q-6-6-4-12h8q2 6-4 12z`;
      sweater.append(el('path', {d: glass, fill: colour, stroke: COAL, 'stroke-width': 1.3}), el('path', {d: glass, fill: '#1b1410', opacity: .45}),
        lit(((i * 7 + row * 3 + id) % 13) / 5, dot(x, at + 5, 19, `url(#halo-${singer.id}-${(i + row) % BULBS.length})`), el('path', {d: glass, fill: colour, stroke: COAL, 'stroke-width': 1}), el('ellipse', {cx: x, cy: at + 5, rx: 1.9, ry: 3.4, fill: '#fff'})),
        el('rect', {x: x - 3, y: at - 4, width: 6, height: 4, fill: '#E9A820', stroke: COAL, 'stroke-width': 1}));
    });
  }
  // A loose thread for every time they wrote again
  const loose = Math.min(threads + (fit === 'unravelling' ? 1 : 0), 6);
  for (let i = 0; i < loose; i++) {
    const x = 14 + (i * 31 + id * 11) % (columns * 6 - 24), d = `M${x} ${rows * 5 - 6}q-9 11 1 17t-3 19q-7 6 3 11`;
    sweater.append(line(d, COAL, 4.2), line(d, i % 2 ? trim : body, 3.2));
  }
  put(el('rect', {x: 73, y: 102, width: 54, height: 17, rx: 8.5, fill: trim, stroke: COAL, 'stroke-width': 1.43}));  // a rolled collar
  for (let x = 80; x < 124; x += 7) put(line(`M${x} 106v9`, COAL, 1.6, {opacity: .35}));

  // The face. Eyelids and eyebrows sink with the wait
  const worry = Math.min(9, singer.days / 13), lid = Math.min(-5, singer.days / 7 - 23);
  for (const side of [-1, 1]) put(el('ellipse', {cx: 100 + side * (wide + 1), cy: 76, rx: 8, ry: 11, fill: look.skin[1], stroke: COAL, 'stroke-width': 1.43}));
  put(el('ellipse', {cx: 100, cy: 72, rx: wide, ry: tall, fill: `url(#${felt})`, stroke: COAL, 'stroke-width': 1.3}));
  put(line(`M${100 - wide + 5} 72a${wide - 5} ${tall - 5} 0 0 0 ${2 * wide - 10} 0`, '#fff', 1.4, {opacity: .4, 'stroke-dasharray': '4 4'}));  // felt is stitched
  for (const side of [-1, 1]) put(el('ellipse', {cx: 100 + side * (wide - 12), cy: 91, rx: 8.5, ry: 6.5, fill: '#FF4F7B', opacity: .5}));
  if (look.extra === 'freckles') for (const [x, y] of [[-25, 86], [-20, 90], [-29, 91], [25, 86], [20, 90], [29, 91]]) put(dot(100 + x, y, 1.5, '#7b3f1f'));

  const mouth = el('g', {class: 'mouth'}, shape('M82 96q18-7 36 0 1 20-18 21-19-1-18-21z', '#4b0812'),
    el('path', {d: 'M89 111q11-9 22 0-4 5-11 5.200t-11-5.200z', fill: '#F0567A'}), el('path', {d: 'M93 94.800h14v5.500H93z', fill: '#fff', stroke: COAL, 'stroke-width': 1}));
  if (look.hair === 'beard') {
    const y = 72 + tall;
    put(shape(`M${100 - wide + 1} 78q3 12 14 12 10-4 21-1h8q11-3 21 1 11 0 14-12 4 28-10 41-13 11-29 12-16-1-29-12-14-13-10-41z`, look.colour),
      line(`M72 104l3 9M84 ${y - 2}l2 9M100 ${y + 1}v8M116 ${y - 2}l-2 9M128 104l-3 9`, '#fff', 1.8, {opacity: .3}));
  }
  put(mouth);
  if (look.hair === 'moustache') put(shape('M100 92q-9-8-20-2-8 5-15 1 4 13 19 11 11-1 16-7 5 6 16 7 15 2 19-11-7 4-15-1-11-6-20 2z', look.colour));

  for (const side of [-1, 1]) {
    const x = 100 + side * 15.5;
    put(el('ellipse', {cx: x, cy: 70, rx: 14, ry: 15, fill: `url(#eye-${singer.id})`, stroke: COAL, 'stroke-width': 1.3}),
      el('g', {class: 'pupil'}, dot(x - side * 2.5, 72, 8, `url(#iris-${singer.id})`, 1.4), dot(x - side * 2.5, 72, 4.4, '#0d0604'), dot(x - side * 2.5 - 2.6, 69, 2.5, '#fff'), dot(x - side * 2.5 + 3, 75, 1.1, '#fff')));
    put(shape(`M${x - 14} 70a14 15 0 0 1 28 0q-14 ${lid} -28 0z`, look.skin[1], 2.2));
    const shut = el('g', {class: 'wink'}, el('ellipse', {cx: x, cy: 70, rx: 14, ry: 15, fill: look.skin[0], stroke: COAL, 'stroke-width': 1.43}), line(`M${x - 11} 74q11 7 22 0`, COAL, 2.6));
    shut.style.animationDelay = `${-id * 1.7}s`;
    put(shut);
    if (look.hair === 'waves' || look.hair === 'plaits' || look.hair === 'bob') put(line(`M${x + side * 11} 62l${side * 6}-5M${x + side * 13} 67l${side * 7}-2`, COAL, 2.6));
    put(line(`M${x + side * 13} ${53 + worry}q${side * -10}-${6 - worry / 3} ${side * -23} ${-worry * .9}`, look.colour === '#E9E2D4' ? '#CFC6B4' : look.colour, 5.5));
  }
  if (look.extra === 'glasses') put(...[-1, 1].map(side => el('circle', {cx: 100 + side * 17, cy: 71, r: 18, fill: '#9BE3FF', 'fill-opacity': .16, stroke: '#D81E5B', 'stroke-width': 4})),
    ...[-1, 1].map(side => line(`M${100 + side * 25} 58l${side * 4} 6`, '#fff', 2.4)));
  const red = `url(#nose-${singer.id})`;
  if (look.nose === 'potato') put(el('ellipse', {cx: 100, cy: 85, rx: 12, ry: 9, fill: red, stroke: COAL, 'stroke-width': 1.32}));
  else if (look.nose === 'long') put(shape('M95 74q-8 16-1 19 8 4 14-1 3-6-4-18z', red, 2.4));
  else put(dot(100, 84, 8, red, 2.4));
  put(dot(97, 81.5, 2.4, '#fff'));
  if (look.extra === 'earrings') for (const side of [-1, 1]) put(el('g', {}, dot(100 + side * (wide + 3), 95, 6.5, '#E9A820', 2.2), dot(100 + side * (wide + 3) - 2, 93, 1.7, '#fff')));
  if (look.hair === 'curls') for (const x of [70, 84, 100, 116, 130]) put(dot(x, 47 + (x % 4 ? 2 : 0), 8.5, look.colour, 2.4));
  if (look.hair === 'waves') put(shape('M60 56q4-16 22-15 20-1 36-1 18 0 22 16-14-8-25-7-10 10-28 6-14-3-27 1z', look.colour, 2.4));
  if (look.hair === 'bob') put(shape('M59 58V42h82v16q-6 3-10-2-8 5-14 0-9 5-17 0-9 5-17 0-7 5-14 0-4 4-10 2z', look.colour, 2.4));
  if (look.hair === 'plaits') put(shape('M59 58q2-18 41-19 39 1 41 19-22-14-41-13-19-1-41 13z', look.colour, 2.4));
  put(hatFor(look.hat, wool, pattern, next));
  return svg;
}

export function drawAunt() {
  const next = shuffler(11);
  const svg = el('svg', {viewBox: '0 -8 200 200'}, el('defs', {}, gradient('cake', [['0', '#9A5528'], ['.6', '#7B3F1B'], ['1', '#4F2610']]),
    gradient('icing', [['0', '#fff'], ['.7', '#FFF1CF'], ['1', '#E8CFA0']]), gradient('cherry', [['0', '#FF6B76'], ['.4', '#C8102E'], ['1', '#7d0719']])));
  const put = (...nodes) => svg.append(...nodes);
  put(line('M24 116Q0 126 10 148M176 108Q198 92 186 62', COAL, 10), line('M24 116Q0 126 10 148M176 108Q198 92 186 62', '#7B3F1B', 8),
    line('M188 64L166 12', COAL, 6), line('M188 64L166 12', '#fff', 4.5), dot(165, 10, 6, '#E9A820', 2.4), dot(10, 150, 8, '#FFF1CF', 2.6), dot(187, 62, 8, '#FFF1CF', 2.6));
  // A pleated paper case
  put(shape('M22 62h156l-7 82H29z', 'url(#cake)', 3));
  for (let i = 0; i < 22; i++) {  // fruit
    const x = 34 + next(0, 126), y = 104 + next(0, 32), colour = ['#C8102E', '#2E9E4F', '#E9A820', '#3a1c0a'][i % 4];
    put(el('rect', {x, y, width: 9, height: 7, rx: 2.5, fill: colour, stroke: COAL, 'stroke-width': 1, transform: `rotate(${next(0, 90)} ${x + 4} ${y + 3})`}));
  }
  let folds = 'M24 138';
  for (let i = 0; i < 16; i++) folds += `l4.750-7 4.750 7`;
  put(shape(`${folds}L160 184H40z`, '#FF5FA2', 3));
  for (let i = 1; i < 16; i++) put(line(`M${24 + i * 9.5} 139L${40 + i * 7.5} 182`, i % 2 ? '#fff' : '#B3122B', 2.4, {opacity: .75}));
  put(shape('M14 58q0-28 30-28h112q30 0 30 28v10q-6 20-16 6-8-12-16 8-9 18-18-2-7-14-16 0-9 20-19 0-8-12-16 2-9 16-18-2-8-12-15 0-10 16-22-4-9 8-16-8z', 'url(#icing)', 3), line('M26 50q3-11 18-12h40', '#fff', 5));
  for (let i = 0; i < 26; i++) {  // sprinkles
    const x = 28 + next(0, 144), y = 40 + next(0, 20), turn = next(0, 6);
    put(line(`M${x} ${y}l${Math.cos(turn) * 5} ${Math.sin(turn) * 5}`, BULBS[i % 6], 2.8));
  }
  for (const [side, x] of [[-1, 74], [1, 126]]) {
    put(dot(x, 92, 17, '#fff', 3), dot(x, 93, 12, 'url(#cherry)', 2.4), dot(x, 95, 4.5, COAL), dot(x - 4, 88, 3.4, '#fff'),
      shape(`M${x - 18} 92a18 18 0 0 1 36 0q-18-11-36 0z`, '#137C8B', 2.6),
      line(`M${x - 15} 79l-6-9M${x - 5} 74l-2-10M${x + 6} 74l3-10M${x + 15} 79l7-9`, COAL, 3.2), line(`M${x + side * 17} ${60}q${side * -16}-9 ${side * -31} 5`, '#4F2610', 5.5));
    put(el('ellipse', {cx: x + side * 14, cy: 113, rx: 9, ry: 5.5, fill: '#FF5FA2', opacity: .75}));
  }
  put(line('M57 92a17 17 0 1 0 34 0a17 17 0 1 0-34 0M109 92a17 17 0 1 0 34 0a17 17 0 1 0-34 0M91 90q9-6 18 0', '#E9A820', 3.4), dot(134, 109, 2, '#3a1c0a'));
  put(el('g', {class: 'lips'}, shape('M78 119q11-10 22-3 11-7 22 3-8 17-22 17t-22-17z', '#D81E5B', 3), line('M82 120q18 6 36 0', COAL, 2.4), line('M88 116q5-3 8-1', '#fff', 2)));
  [['#FF5FA2', 34, 44], ['#7CE0FF', 60, 37], ['#7DDB5B', 140, 37], ['#FF4336', 166, 44]].forEach(([fill, x, y]) =>
    put(shape(`M${x - 9} ${y}l5-8h8l5 8-9 11z`, fill, 2), line(`M${x - 9} ${y}h18M${x - 3} ${y}l3 10 3-10`, '#fff', 1, {opacity: .7})));
  // Holly and a cherry, worn like a hat
  for (const side of [-1, 1]) put(el('g', {transform: `translate(100 0) scale(${side} 1)`},
    shape('M2 28q6-16 18-12 4-8 14-6 5 4 16 4-3 8-7 11-7 2-9 8-8 0-12 4-10-1-20-9z', '#1F8A43', 2.4), line('M6 25l30-9', '#0d4a22', 1.8)));
  put(dot(100, 16, 14, 'url(#cherry)', 3), dot(95, 11, 3.6, '#fff'), line('M100 3q3-10 14-8', '#0d4a22', 4));
  return svg;
}

// Pine needles round a line, in three greens
function pine(along, count, size, next) {
  const greens = ['#0B3D22', '#1C7A40', '#46B562'].map(() => '');
  for (let layer = 0; layer < 3; layer++) for (let i = 0; i < count; i++) {
    const [x, y, turn] = along((i + next()) / count), swing = turn + next(-1.1, 1.1) + (i % 2 ? Math.PI : 0), far = size * next(.6, 1.1) * (1 - layer * .13);
    greens[layer] += `M${x.toFixed(1)} ${y.toFixed(1)}l${(Math.cos(swing) * far).toFixed(1)} ${(Math.sin(swing) * far).toFixed(1)}`;
  }
  return el('g', {}, line(greens[0], '#06220F', 5.5), line(greens[0], '#0B3D22', 3.4), line(greens[1], '#1C7A40', 2.7), line(greens[2], '#46B562', 1.7));
}

const SHINE = [['#F27A8B', '#B3122B', '#5e0614'], ['#FFE08A', '#E9A820', '#955f04'], ['#fff', '#FFF1CF', '#CDAE76'], ['#F27A8B', '#B3122B', '#5e0614'], ['#FFE08A', '#E9A820', '#955f04'], ['#FF9CC7', '#FF5FA2', '#A81E5B']];  // only the brand's own colours, and pink once in six
const shine = name => SHINE.map((colours, i) => gradient(`${name}${i}`, colours.map((c, at) => [[0, .45, 1][at], c]), {cx: '35%', cy: '30%', r: '75%'}));

function bauble(name, i, x, y, r) {
  return el('g', {}, el('rect', {x: x - r * .28, y: y - r * 1.22, width: r * .56, height: r * .34, rx: 1, fill: '#E9A820', stroke: COAL, 'stroke-width': 1.4}),
    dot(x, y, r, `url(#${name}${i % 6})`, 2), i % 3 ? '' : line(`M${x - r * .85} ${y + r * .1}q${r * .85} ${r * .5} ${r * 1.7} 0`, '#fff', 1.8, {opacity: .8}),
    el('ellipse', {cx: x - r * .36, cy: y - r * .4, rx: r * .24, ry: r * .15, fill: '#fff', transform: `rotate(-38 ${x - r * .36} ${y - r * .4})`}));
}

function bow(x, y, size) {
  const g = el('g', {transform: `translate(${x} ${y}) scale(${size})`});
  for (const side of [-1, 1]) g.append(el('g', {transform: `scale(${side} 1)`},
    shape('M2 4Q18 22 20 58L30 48 41 55Q36 20 8 0z', 'url(#satin)', 2.6), line('M10 12Q26 28 30 47', '#fff', 1.6, {opacity: .5}),
    shape('M0 0C14-26 48-32 54-14 59 4 40 22 0 5z', 'url(#satin)', 2.6), shape('M8 1C22-12 40-17 44-8 46 2 32 10 8 3z', '#8E1650', 1.8), line('M14-13Q30-25 44-20', '#fff', 2.6, {opacity: .75})));
  g.append(el('rect', {x: -9, y: -9, width: 18, height: 20, rx: 6, fill: 'url(#satin)', stroke: COAL, 'stroke-width': 1.43}), line('M-3-5v11M3-5v11', '#8E1650', 1.6));
  return g;
}

// A solid slab: the decorated front, and the edge you see when it swings towards you
export function drawDoor() {
  const front = document.createElement('div'), edge = document.createElement('div');
  front.className = 'front';
  edge.className = 'edge';
  front.append(drawFront());
  edge.append(el('svg', {viewBox: '0 0 24 340', preserveAspectRatio: 'none'},
    line('M5 0V340M12 0V150M12 215V340M18 0V340', '#6b3f1f', 1.2, {opacity: .55}), line('M8 20q3 40 0 90M15 230q-3 40 0 90', '#6b3f1f', 1, {opacity: .5}),
    el('rect', {x: 5, y: 168, width: 14, height: 60, rx: 2, fill: '#E9A820', stroke: COAL, 'stroke-width': 1.1}),
    el('rect', {x: 8, y: 186, width: 8, height: 20, rx: 1, fill: '#FFF0B0', stroke: COAL, 'stroke-width': 1.6}), dot(12, 176, 2, COAL), dot(12, 220, 2, COAL)));
  return [front, edge];
}

// The hall behind the door, and who is waiting in it
export function drawInside() {
  const svg = el('svg', {viewBox: '0 0 240 340', preserveAspectRatio: 'none'}, el('defs', {},
    gradient('wall', [['0', '#ffcf86'], ['.35', '#b5303c'], ['1', '#4a0a18']], {cx: '50%', cy: '35%', r: '75%'}),
    gradient('boards', [['0', '#B8691F'], ['1', '#6E3910']], {x1: 0, y1: 0, x2: 0, y2: 1}, 'linearGradient'),
    gradient('jamb', [['0', '#5d2f10'], ['1', '#b87a3d']], {x1: 0, y1: 0, x2: 1, y2: 0}, 'linearGradient')));
  const put = (...nodes) => svg.append(...nodes), thin = {opacity: .5};
  put(el('rect', {width: 240, height: 340, fill: '#8a4b12'}), el('rect', {x: 38, y: 30, width: 164, height: 212, fill: 'url(#wall)'}));
  for (const x of [84, 156]) put(shape(`M${x - 20} 172V78a20 20 0 0 1 40 0V172z`, '#E9C46A', 1.6), el('path', {d: `M${x - 16} 170V78a16 16 0 0 1 32 0V170z`, fill: '#2b4687'}), el('path', {d: `M${x - 16} 170v-22q16-10 32 0v22z`, fill: '#dbe5fb'}), line(`M${x} 62V170M${x - 16} 96h32M${x - 16} 128h32`, '#FFF1CF', 2));
  for (const x of [44, 120, 196]) put(el('rect', {x: x - 5, y: 30, width: 10, height: 146, fill: '#e8d3aa'}), el('rect', {x: x - 7, y: 30, width: 14, height: 9, fill: '#d9a336'}));
  put(el('path', {d: 'M38 176h164v66H38z', fill: '#4f1f0d'}), line('M38 176h164', '#d9a336', 4));
  for (let x = 58; x < 200; x += 28) put(line(`M${x} 184v50`, '#5b2608', 2, thin));
  put(el('path', {d: 'M0 0L38 30V242L0 340z', fill: '#6a1021'}), el('path', {d: 'M240 0L202 30V242L240 340z', fill: '#8c1a2c'}), el('path', {d: 'M0 0H240L202 30H38z', fill: '#7a4212'}),
    el('path', {d: 'M0 340L38 242H202L240 340z', fill: 'url(#boards)'}));
  for (let i = 1; i < 8; i++) put(line(`M${38 + i * 20.5} 242L${i * 30} 340`, '#4a2208', 1.6, thin));
  put(el('path', {d: 'M62 340L84 262H156L178 340z', fill: '#B3122B', stroke: '#4a0710', 'stroke-width': 2}), line('M72 334L91 268H149L168 334', '#FFF1CF', 2.4, {'stroke-dasharray': '5 4'}));
  put(line('M120 14V44', COAL, 2.4), shape('M104 60q2-17 16-17t16 17z', '#0F5132', 2.2), el('ellipse', {cx: 120, cy: 62, rx: 12, ry: 5, fill: '#fffbe0'}), el('circle', {cx: 120, cy: 66, r: 58, fill: '#fff6b8', opacity: .3}));
  // The choir, against the light. They stand to the right, clear of the open door
  for (const [x, y, k, colour] of [[130, 250, .8, '#4b1a33'], [176, 250, .84, '#17402c'], [148, 272, .92, '#7a1624'], [196, 276, .96, '#2a2350']]) put(el('ellipse', {cx: x, cy: y + 3, rx: 24 * k, ry: 5, fill: '#2a1204', opacity: .55}),
    el('g', {transform: `translate(${x} ${y}) scale(${k})`}, line('M-8-20V0M8-20V0', '#24120a', 9), shape('M-21-18Q-27-66-10-74H10Q27-66 21-18z', colour, 2.2), line('M-20-62L-28-34L-10-42M20-62L28-34L10-42', colour, 8),
      shape('M-14-50L0-46 14-50V-30L0-26-14-30z', '#FFF1CF', 2), dot(0, -86, 15, '#7a4526', 2.2), el('ellipse', {cx: 0, cy: -80, rx: 4, ry: 5, fill: '#2a0d06'}), dot(-5, -89, 1.8, COAL), dot(5, -89, 1.8, COAL),
      shape('M-15-92Q-12-114 0-116 12-114 15-92z', colour, 2.2), line('M-15-93H15', '#FFF1CF', 5), dot(0, -117, 4.5, '#FFF1CF', 1.8)));
  // How thick the wall is
  put(shape('M240 0V340L226 328V12z', 'url(#jamb)', 1.8), shape('M0 0V340L14 328V12z', '#4a2510', 1.8), shape('M0 0H240L226 12H14z', '#3c1d0c', 1.8), line('M226 120v18M226 200v24', '#E9A820', 4));
  return svg;
}

function drawFront() {
  const next = shuffler(5);
  const svg = el('svg', {viewBox: '0 0 240 340'}, el('defs', {}, ...shine('ball'), ...halos('wreath'),
    gradient('glow', [['0', '#FFFBE0'], ['.55', '#FFD35C'], ['1', '#E58A12']], {cx: '50%', cy: '85%', r: '95%'}),
    gradient('satin', [['0', '#FF9CC7'], ['.5', '#FF5FA2'], ['1', '#C72B73']], {x1: 0, y1: 0, x2: .3, y2: 1}, 'linearGradient'),
    gradient('brass', [['0', '#FFF0B0'], ['.45', '#E9A820'], ['1', '#8B5905']])));
  const put = (...nodes) => svg.append(...nodes);
  for (const x of [23, 217]) {  // cable stitch down both sides
    put(el('rect', {x: x - 12, y: 0, width: 24, height: 340, fill: '#06301b', opacity: .55}));
    for (let y = -12; y < 340; y += 26) put(line(`M${x - 6} ${y}C${x - 6} ${y + 14} ${x + 6} ${y + 12} ${x + 6} ${y + 26}`, '#0a3d22', 11), line(`M${x - 6} ${y}C${x - 6} ${y + 14} ${x + 6} ${y + 12} ${x + 6} ${y + 26}`, '#2E9E4F', 7),
      line(`M${x + 6} ${y}C${x + 6} ${y + 6} ${x + 3} ${y + 9} ${x + 1} ${y + 11}M${x - 1} ${y + 16}C${x - 5} ${y + 19} ${x - 6} ${y + 22} ${x - 6} ${y + 26}`, '#1C7A40', 7));
  }
  // Two raised panels, lit from the top left
  for (const [y, h] of [[106, 146], [256, 70]]) put(el('rect', {x: 40, y, width: 160, height: h, rx: 4, fill: '#ffffff', opacity: .05}),
    line(`M40 ${y + h}V${y}H200`, '#4fb274', 3, {opacity: .7}), line(`M200 ${y}V${y + h}H40`, '#031a0e', 4, {opacity: .8}));
  // The window. Somebody is in there
  put(shape('M50 92V66a70 50 0 0 1 140 0v26z', 'url(#brass)', 3), shape('M58 85V67a62 43 0 0 1 124 0v18z', 'url(#glow)', 2.4));
  const crowd = el('g', {fill: '#5b2608', opacity: .82, class: 'crowd'}), letters = el('g', {class: 'letters'});
  for (const [x, y, r] of [[80, 74, 10], [106, 68, 12], [135, 70, 11], [161, 75, 9]]) crowd.append(el('circle', {cx: x, cy: y, r}), el('path', {d: `M${x - r - 5} 85q2-9 ${r + 5}-9t${r + 5} 9zM${x - r} ${y - 3}q${r}-${r * 2.2} ${r * 2} 0z`}), el('circle', {cx: x, cy: y - r * 1.25, r: 3.6}));
  put(crowd, el('path', {d: 'M58 85V67a62 43 0 0 1 124 0v18z', fill: '#1b2a4a', class: 'lights-out'}), line('M120 25v60M61 62h118', '#E9A820', 4.5), line('M70 50q10-15 28-18', '#fff', 3.5, {opacity: .8}));

  const cx = 120, cy = 172, ring = 47;
  put(el('circle', {cx, cy: cy + 5, r: ring, fill: 'none', stroke: '#000', 'stroke-width': 30, opacity: .28}),
    pine(at => [cx + Math.cos(at * 6.283) * ring, cy + Math.sin(at * 6.283) * ring, at * 6.283 + .5], 150, 21, next));
  for (let i = 0; i < 7; i++) {  // red berries in threes
    const turn = i / 7 * 6.283 + .3, x = cx + Math.cos(turn) * (ring + 9), y = cy + Math.sin(turn) * (ring + 9);
    for (const [dx, dy] of [[0, 0], [6, 3], [1, 6.5]]) put(dot(x + dx, y + dy, 3.6, '#E0263C', 1.3), dot(x + dx - 1, y + dy - 1, 1, '#fff'));
  }
  for (let i = 0; i < 8; i++) {  // still one bauble too many
    const turn = i / 8 * 6.283 - 1.2;
    const far = ring + [-5, 6, 0][i % 3], ball = bauble('ball', i, cx + Math.cos(turn) * far, cy + Math.sin(turn) * far, [9.5, 7, 11.5][i % 3]);
    put(ball);
  }
  for (let i = 0; i < 8; i++) { const turn = i / 8 * 6.283 + .2, far = ring + [11, -12][i % 2]; put(speck('wreath', i, cx + Math.cos(turn) * far, cy + Math.sin(turn) * far)); }
  fadeOut(svg, 'wreath');

  // Everything you haven't opened, jammed in the letterbox
  for (const [x, y, turn, colour] of [[78, 268, -17, '#FFF1CF'], [104, 262, 6, '#FFD9E8'], [128, 266, -5, '#fff'], [152, 269, 15, '#CFEFFF']]) letters.append(el('g', {transform: `translate(${x} ${y}) rotate(${turn})`},
    shape('M-17 0h34v32h-34z', colour, 2), line('M-17 0L0 13 17 0', COAL, 1.7), dot(0, 13, 4.2, '#C8102E', 1.3)));
  put(letters, el('rect', {x: 58, y: 286, width: 124, height: 27, rx: 6, fill: 'url(#brass)', stroke: COAL, 'stroke-width': 1.65}), el('rect', {x: 68, y: 288, width: 104, height: 9, rx: 3, fill: COAL}),
    line('M80 306h80', '#8B5905', 2.4), dot(64, 306, 2, COAL), dot(176, 306, 2, COAL));
  for (const [x, y, turn, colour] of [[92, 291, -9, '#FFF1CF'], [146, 291, 8, '#FFD9E8']]) put(el('g', {class: 'letters', transform: `translate(${x} ${y}) rotate(${turn})`}, shape('M-15-22h30v23h-30z', colour, 2), line('M-15-22L0-10 15-22', COAL, 1.7)));
  put(el('ellipse', {cx: 220, cy: 212, rx: 12, ry: 21, fill: '#000', opacity: .4}));
  for (const y of [44, 170, 296]) put(el('rect', {x: -1, y: y - 15, width: 9, height: 30, rx: 2, fill: 'url(#brass)', stroke: COAL, 'stroke-width': 1.1}), line(`M0 ${y - 5}h7M0 ${y + 5}h7`, COAL, 1.4));
  put(el('ellipse', {cx: 217, cy: 204, rx: 10, ry: 20, fill: 'url(#brass)', stroke: COAL, 'stroke-width': 1.43}), dot(217, 198, 9, 'url(#brass)', 2.6), dot(214, 195, 2.4, '#fff'), el('path', {d: 'M217 211l3 8h-6z', fill: COAL}));
  return svg;
}

// Round the doorway: a garland, more baubles, a step and a mat
export function drawFrame() {
  const next = shuffler(8);
  const svg = el('svg', {viewBox: '0 0 360 470'}, el('defs', {}, ...shine('hung'), ...halos('twig'), gradient('satin', [['0', '#FF9CC7'], ['.5', '#FF5FA2'], ['1', '#C72B73']], {x1: 0, y1: 0, x2: .3, y2: 1}, 'linearGradient')));
  const put = (...nodes) => svg.append(...nodes);
  put(el('path', {d: 'M22 432h316l12 20H10z', fill: '#cfc3b6', stroke: COAL, 'stroke-width': 1.6}), el('path', {d: 'M10 452h340v10H10z', fill: '#85716f', stroke: COAL, 'stroke-width': 1.6}), line('M22 433h60M280 433h56', '#eef3ff', 4), el('path', {d: 'M84 434h192l9 15H75z', fill: '#14402a', stroke: '#d9a336', 'stroke-width': 1.6}), line('M92 438h176M86 445h188', '#d9a336', .8, {opacity: .6, 'stroke-dasharray': '3 3'}), el('path', {d: 'M96 432H278L316 470H128z', fill: '#FFD35C', class: 'spill'}));
  const along = at => {  // up the left side, over the top, down the right
    const d = at * 1080;
    if (d < 370) return [34 + Math.sin(d / 28) * 4, 420 - d, -1.57];
    if (d < 710) { const t = (d - 370) / 340; return [34 + t * 292, 50 - Math.sin(t * Math.PI) * 24, Math.cos(t * Math.PI) * -.3]; }
    return [326 + Math.sin(d / 28) * 4, 50 + d - 710, 1.57];
  };
  put(pine(along, 420, 25, next));
  for (let i = 0; i < 15; i++) {
    const [x, y] = along((i + .5) / 15), ball = bauble('hung', i, x + (i % 2 ? 7 : -7), y + 4, [10, 13, 8][i % 3]);
    put(ball);
    if (i % 4 === 1) {  // now and then one catches the light
      const star = el('path', {class: 'glint', d: `M${x - 3} ${y - 14}l2.200 6.800 6.800 2.200-6.800 2.200-2.200 6.800-2.200-6.800-6.800-2.200 6.800-2.200z`, fill: '#fff'});
      star.style.animationDelay = `${-i * 1.3}s`;
      put(star);
    }
  }
  for (let i = 0; i < 24; i++) { const [x, y] = along((i + .15) / 24); put(speck('twig', i, x + [9, -10, 1][i % 3], y + [2, -3, 6][i % 3])); }
  fadeOut(svg, 'twig');
  put(bow(180, 30, 1.2));  // the only one
  return svg;
}

export function decorate(snow, lights) {
  for (let i = 0; i < 40; i++) {  // small and faint far away, big and quick up close
    const flake = document.createElement('i'), near = (i * 7 % 10) / 10, words = innerWidth < 1024 || i * 37 % 100 < 42, size = 4 + near * near * (words ? 3 : 8);  // small and few where the words are
    if (words && i % 2) continue;
    Object.assign(flake.style, {left: `${(i * 37 + i % 3 * 5) % 100}%`, width: `${size}px`, height: `${size}px`, opacity: .55 + near * .4,
      animationDuration: `${22 - near * 11}s`, animationDelay: `${-(i * 3.7) % 22}s`});
    flake.style.setProperty('--sway', `${(i % 2 ? 1 : -1) * (20 + i * 11 % 50)}px`);
    snow.append(flake);
  }
  const wire = (name, box, d) => {
    const svg = el('svg', {viewBox: box, preserveAspectRatio: 'none', class: `wire ${name}`});
    svg.append(...[['#06150c', 4], ['#1C7A40', 1.8]].map(([stroke, width]) => line(d, stroke, width, {'vector-effect': 'non-scaling-stroke'})));
    lights.append(svg);
  };
  const bulb = (i, spot, turn, side = '') => {
    const light = document.createElement('i');
    light.className = side;
    Object.assign(light.style, spot);
    light.style.setProperty('--c', BULBS[i % 6]);
    light.style.setProperty('--wait', `${-(i * 7 % 13) / 5}s`);
    light.style.transform = `rotate(${turn}deg)`;
    lights.append(light);
  };
  const across = Array.from({length: 18}, (_, i) => [i * 57 + 16, i % 2 ? 13 : 6]);
  wire('top', '0 0 1000 40', 'M-20 0' + across.map(([x, y], i) => `Q${x - 28} ${i % 2 ? 19 : 17} ${x} ${y}`).join('') + 'L1020 0');
  const down = Array.from({length: 9}, (_, i) => 8 + i * 11);
  for (const name of ['left', 'right']) wire(name, '0 0 24 100', 'M12 0' + down.map((y, i) => `Q${i % 2 ? 18 : 4} ${y - 5} 11 ${y}`).join('') + 'V100');
  across.forEach(([x, y], i) => bulb(i, {left: `calc(${x / 10}% - 7px)`, top: `${y - 1}px`}, i % 2 ? 7 : -8));
  down.forEach((y, i) => { bulb(i + 2, {left: '4px', top: `${y}%`}, -38, 'left'); bulb(i + 5, {right: '4px', top: `${y}%`}, 38, 'right'); });
}

export function drawLetter() {
  return el('svg', {viewBox: '0 0 72 50'}, shape('M3 3h66v44H3z', '#FFFAF0', 3), line('M3 46L28 24M69 46L44 24', COAL, 2), shape('M3 3L36 31 69 3z', '#FFF1CF', 3),
    shape('M36 36q-12-8-8-15 5-5 8 1 3-6 8-1 4 7-8 15z', '#E0263C', 2));
}

export function drawFootprints() {
  const svg = el('svg', {viewBox: '0 0 60 90'});
  [[18, 14], [38, 32], [18, 52], [38, 72]].forEach(([cx, cy]) => svg.append(el('ellipse', {cx, cy, rx: 6, ry: 10, fill: '#8296cb', opacity: .8, stroke: '#eef3ff', 'stroke-width': .8})));
  return svg;
}
