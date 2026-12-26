// Everything here is drawn stitch by stitch in SVG. No images, no markup strings.
const YARN = [  // body, pattern, motif
  ['#0F5132', '#B3122B', '#FFF1CF'], ['#FF5FA2', '#E9A820', '#0F5132'],
  ['#E9A820', '#FF5FA2', '#8E0E22'], ['#FFF1CF', '#0F5132', '#D81E5B'],
  ['#6B2D8C', '#E9A820', '#FF9CC7'], ['#137C8B', '#FF5FA2', '#FFE08A']];
const WOOL = ['#C98D5E', '#F0C9A0', '#8A5636', '#E3AE82', '#A9714A', '#F6DCC0'];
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

export function drawSinger(singer) {
  const {motif, bulbs, threads, pattern, colours, fit} = singer.sweater;
  const [body, trim, picture] = YARN[colours];
  const id = Number(singer.id.slice(1));
  const skin = WOOL[id % WOOL.length];
  const columns = fit === 'too big' ? 23 : 19, rows = fit === 'too big' ? 25 : 21;
  const art = MOTIFS[motif].split('|'), artX = (columns - 11) / 2 | 0, artY = 5;
  const left = 100 - columns * 3, top = 108;
  const colourAt = (x, y) => {
    if (fit === 'unravelling' && y > rows - 5 && (x * 7 + y * 3 + id) % 5 < y - rows + 5) return null;
    if (y < 1 || y >= rows - 2) return x % 2 ? trim : body;
    if (art[y - artY]?.[x - artX] === '#') return picture;
    if (y >= artY - 1 && y <= artY + 9 && x >= artX - 1 && x <= artX + 11) return body;
    return PATTERNS[pattern](x, y) ? trim : body;
  };
  const figure = el('g', {class: 'figure'});
  const svg = el('svg', {viewBox: '0 0 200 300', 'aria-hidden': 'true'}, figure);
  const put = (...nodes) => figure.append(...nodes);

  for (const x of [80, 120]) put(
    el('path', {d: `M${x} 220v56`, stroke: '#33415c', 'stroke-width': 17, 'stroke-linecap': 'round'}),
    el('ellipse', {cx: x + (x < 100 ? -5 : 5), cy: 285, rx: 17, ry: 9, fill: COAL}));

  const long = fit === 'too big' ? 19 : 14;
  for (const side of [-1, 1]) {
    const sleeve = knitted(6, long, (x, y) => y >= long - 2 ? trim : PATTERNS[pattern](x, y) ? trim : body, COAL);
    const arm = el('g', {class: side > 0 ? 'arm-wave' : ''},
      el('circle', {cx: 18, cy: long * 5 + 6, r: fit === 'too big' ? 6 : 10, fill: skin}), sleeve);
    const x = side < 0 ? left - 14 : left + columns * 6 - 22;
    put(el('g', {transform: `translate(${x} ${top + 6}) rotate(${side * -13} 18 0)`}, arm));
  }
  const sweater = el('g', {transform: `translate(${left} ${top})`}, knitted(columns, rows, colourAt, COAL));
  put(sweater);

  // One bulb for each week waiting. Hung from the hem upwards
  const shown = Math.min(bulbs, 40), each = 8, wide = columns * 6 - 16;
  for (let row = 0; row * each < shown; row++) {
    const inRow = Math.min(each, shown - row * each), y = rows * 5 - 16 - row * 19;
    const spots = Array.from({length: inRow}, (_, i) => [8 + wide * (i + .5) / inRow, y + (i % 2 ? 5 : 0)]);
    sweater.append(el('path', {d: `M2 ${y - 5}` + spots.map(([x, at]) => `L${x} ${at - 3}`).join('') + `L${columns * 6 - 2} ${y - 5}`,
      fill: 'none', stroke: COAL, 'stroke-width': 2}));
    spots.forEach(([x, at], i) => {
      const bulb = el('ellipse', {cx: x, cy: at + 3, rx: 4.6, ry: 6.4, class: 'bulb',
        fill: BULBS[(i + row) % BULBS.length], stroke: COAL, 'stroke-width': 1.3});
      bulb.style.animationDelay = `${-((i * 7 + row * 3 + id) % 13) / 5}s`;
      sweater.append(bulb);
    });
  }
  // A loose thread for every time they wrote again
  const loose = Math.min(threads + (fit === 'unravelling' ? 1 : 0), 6);
  for (let i = 0; i < loose; i++) {
    const x = 14 + (i * 31 + id * 11) % (columns * 6 - 24);
    sweater.append(el('path', {d: `M${x} ${rows * 5 - 3}q-9 11 1 17t-3 19q-7 6 3 11`, fill: 'none', stroke: i % 2 ? trim : body, 'stroke-width': 3.4, 'stroke-linecap': 'round'}));
  }

  // Head, hat and an expression
  const worry = Math.min(9, singer.days / 14);
  put(el('ellipse', {cx: 58, cy: 72, rx: 7, ry: 10, fill: skin}), el('ellipse', {cx: 142, cy: 72, rx: 7, ry: 10, fill: skin}),
    el('ellipse', {cx: 100, cy: 70, rx: 43, ry: 44, fill: skin, stroke: COAL, 'stroke-width': 2.5}));
  for (const x of [83, 117]) put(
    el('circle', {cx: x, cy: 66, r: 9, fill: '#fff', stroke: COAL, 'stroke-width': 2}),
    el('circle', {cx: x, cy: 67, r: 4, fill: COAL, class: 'pupil'}),
    el('path', {d: x < 100 ? `M71 ${52 + worry}L92 ${54 - worry}` : `M129 ${52 + worry}L108 ${54 - worry}`, stroke: COAL, 'stroke-width': 4, 'stroke-linecap': 'round'}));
  put(el('circle', {cx: 70, cy: 83, r: 7, fill: '#FF5FA2', opacity: .75}), el('circle', {cx: 130, cy: 83, r: 7, fill: '#FF5FA2', opacity: .75}),
    el('circle', {cx: 100, cy: 78, r: 6, fill: id % 2 ? '#E23B4E' : '#D9803F'}),
    el('ellipse', {cx: 100, cy: 97, rx: 12, ry: 9, fill: '#5b0c18', stroke: COAL, 'stroke-width': 2, class: 'mouth'}));
  const hat = knitted(15, 7, (x, y) => x < (6 - y) || x > 8 + y ? null : y > 4 ? (x % 2 ? trim : picture) : PATTERNS[(pattern + 1) % 4](x, y) ? trim : body, COAL);
  hat.setAttribute('transform', 'translate(55 12)');
  put(hat, el('circle', {cx: 100, cy: 11, r: 12, fill: picture, stroke: COAL, 'stroke-width': 2, 'stroke-dasharray': '3 2'}));
  return svg;
}

export function drawAunt() {
  const svg = el('svg', {viewBox: '0 0 200 190'});
  const put = (...nodes) => svg.append(...nodes);
  put(el('path', {d: 'M24 112Q2 126 12 146M176 104Q196 88 184 62', fill: 'none', stroke: '#6b3517', 'stroke-width': 9, 'stroke-linecap': 'round'}),
    el('path', {d: 'M184 64L166 14', stroke: '#fff', 'stroke-width': 5, 'stroke-linecap': 'round'}), el('circle', {cx: 166, cy: 13, r: 5, fill: '#E9A820'}),
    el('path', {d: 'M22 62h156l-10 104q-2 12-14 12H46q-12 0-14-12z', fill: '#7B431D', stroke: COAL, 'stroke-width': 3}));
  for (let i = 0; i < 24; i++) put(el('rect', {x: 38 + (i * 47) % 122, y: 126 + (i * 29) % 44, width: 9, height: 7, rx: 2,
    fill: ['#C8102E', '#2E9E4F', '#E9A820', '#3a1c0a'][i % 4], transform: `rotate(${i * 37 % 90} ${42 + (i * 47) % 122} ${130 + (i * 29) % 44})`}));
  put(el('path', {d: 'M14 58q0-26 30-26h112q30 0 30 26v10q-6 20-16 6-8-12-16 8-9 18-18-2-7-14-16 0-9 20-19 0-8-12-16 2-9 16-18-2-8-12-15 0-10 16-22-4-9 8-16-8z', fill: '#FFF1CF', stroke: COAL, 'stroke-width': 3}));
  for (const x of [76, 124]) put(el('circle', {cx: x, cy: 92, r: 14, fill: '#C8102E', stroke: COAL, 'stroke-width': 3}),
    el('circle', {cx: x - 4, cy: 87, r: 4, fill: '#fff'}), el('path', {d: `M${x - 17} 82q17-16 34 0`, fill: 'none', stroke: '#137C8B', 'stroke-width': 7}),
    el('path', {d: `M${x - 13} 74l-5-9M${x} 70v-10M${x + 13} 74l5-9`, stroke: COAL, 'stroke-width': 3}));
  put(el('path', {d: 'M80 120q10-9 20-2 10-7 20 2-20 22-40 0z', fill: '#FF5FA2', stroke: COAL, 'stroke-width': 3}));
  [['#FF5FA2', 34, 46], ['#7CE0FF', 62, 42], ['#7DDB5B', 100, 40], ['#FF4336', 138, 42], ['#E9A820', 166, 46]].forEach(([fill, x, y]) =>
    put(el('path', {d: `M${x - 9} ${y}l5-8h8l5 8-9 11z`, fill, stroke: COAL, 'stroke-width': 2})));
  put(el('circle', {cx: 100, cy: 20, r: 13, fill: '#C8102E', stroke: COAL, 'stroke-width': 3}), el('path', {d: 'M100 8q4-9 14-7', fill: 'none', stroke: '#2E9E4F', 'stroke-width': 4}));
  return svg;
}

export function drawDoor() {
  const svg = el('svg', {viewBox: '0 0 240 340'});
  for (let i = 0; i < 26; i++) {  // a wreath with too many baubles
    const turn = i / 26 * Math.PI * 2;
    svg.append(el('ellipse', {cx: 120 + Math.cos(turn) * 62, cy: 118 + Math.sin(turn) * 62, rx: 21, ry: 12, fill: i % 2 ? '#2E9E4F' : '#1d7a3a', stroke: COAL, transform: `rotate(${i * 47} ${120 + Math.cos(turn) * 62} ${118 + Math.sin(turn) * 62})`}));
  }
  for (let i = 0; i < 22; i++) {
    const turn = i / 22 * Math.PI * 2, far = 54 + (i % 3) * 9;
    const bauble = el('circle', {cx: 120 + Math.cos(turn) * far, cy: 118 + Math.sin(turn) * far, r: 8 + i % 3 * 3, fill: BULBS[i % 6], stroke: COAL, 'stroke-width': 2.5, class: 'bulb'});
    bauble.style.animationDelay = `${-i * .37}s`;
    svg.append(bauble);
  }
  svg.append(el('path', {d: 'M120 182q-42-26-44 6 2 28 44 0 42 28 44 0-2-32-44-6zM112 188l-20 46 16-6 8 14 6-50zM128 188l20 46-16-6-8 14-6-50z', fill: '#FF5FA2', stroke: COAL, 'stroke-width': 3}),
    el('circle', {cx: 212, cy: 212, r: 12, fill: '#E9A820', stroke: COAL, 'stroke-width': 3}),
    el('rect', {x: 70, y: 262, width: 100, height: 22, rx: 5, fill: '#E9A820', stroke: COAL, 'stroke-width': 3}), el('path', {d: 'M82 273h76', stroke: COAL, 'stroke-width': 5}));
  return svg;
}

export function decorate(snow, lights) {
  for (let i = 0; i < 22; i++) {
    const flake = document.createElement('i'), size = 12 + (i * 13) % 20;
    Object.assign(flake.style, {left: `${(i * 37) % 100}%`, width: `${size}px`, height: `${size}px`,
      animationDuration: `${13 + (i * 5) % 11}s`, animationDelay: `${-(i * 3.7) % 20}s`});
    snow.append(flake);
  }
  for (let i = 0; i < 34; i++) {
    const bulb = document.createElement('i');
    const spot = i < 18 ? {left: `${i * 5.7 + 1}%`, top: `${i % 2 * 8 + 2}px`}
      : {[i % 2 ? 'left' : 'right']: '3px', top: `${7 + (i - 18) * 5.6}%`};
    Object.assign(bulb.style, spot, {background: BULBS[i % 6], animationDelay: `${-(i * 7 % 13) / 5}s`});
    lights.append(bulb);
  }
}

export function drawFootprints() {
  const svg = el('svg', {viewBox: '0 0 60 90'});
  [[18, 14], [38, 32], [18, 52], [38, 72]].forEach(([cx, cy]) => svg.append(el('ellipse', {cx, cy, rx: 7, ry: 11, fill: '#fffaf0', stroke: '#7f8aa5', 'stroke-width': 2})));
  return svg;
}
