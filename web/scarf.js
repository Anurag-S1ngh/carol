import {detuning} from './reply.js';

// Each pattern uses the same waiting thresholds as the choir.
const bands = {
  0: ['#06775c', 'heart', [0x66, 0xff, 0xff, 0x7e, 0x3c, 0x18, 0]],
  25: ['#bc173f', 'tree', [0x18, 0x3c, 0x18, 0x7e, 0x3c, 0xff, 0x18]],
  50: ['#6b2b86', 'letter', [0xff, 0xc3, 0xa5, 0x99, 0x81, 0x81, 0xff]],
  90: ['#095679', 'snowflake', [0x99, 0x5a, 0x3c, 0xff, 0x3c, 0x5a, 0x99]]
};

// A row runs across the scarf, from the top of the picture to the bottom.
export function knitChart(days) {
  const [, name, pattern] = bands[detuning(days)];
  const colour = {heart: 'green', tree: 'red', letter: 'purple', snowflake: 'blue'}[name];
  const rows = Array.from({length: 12}, (_, x) => Array.from({length: 17}, (_, y) => {
    const edge = Math.min(y, 16 - y);
    if (edge === 1 || (edge === 3 && x % 2 === 0)) return 'G';
    return edge >= 5 && x >= 2 && x < 10 && (pattern[y - 5] & (1 << (x - 2))) ? 'C' : '.';
  }).join(''));
  return {name, colour, rows};
}

function chartTable({name, colour, rows}) {
  const table = document.createElement('table');
  table.createCaption().textContent = `${name} · ${colour}`;
  rows.forEach((stitches, i) => {
    const row = table.insertRow(), number = document.createElement('th');
    number.scope = 'row';
    number.textContent = i + 1;
    row.append(number);
    const cell = row.insertCell();
    cell.textContent = stitches;
    const positions = symbol => [...stitches].flatMap((s, j) => s === symbol ? [j + 1] : []).join(', ');
    cell.setAttribute('aria-label', `Gold at ${positions('G')}. Cream at ${positions('C') || 'no stitches'}.`);
  });
  return table;
}

export function knit(canvas, days) {
  const charts = days.map(knitChart);
  const cols = 12 * days.length, wool = '#ffefca', gold = '#ffb829';
  canvas.width = (cols + 8) * 12;
  canvas.height = 17 * 12;
  const ctx = canvas.getContext('2d');
  ctx.lineCap = 'round';
  for (let x = -4; x < cols + 4; x++) {
    const [base] = bands[detuning(days[Math.max(0, Math.min(days.length - 1, Math.floor(x / 12)))])];
    for (let y = 0; y < 17; y++) {
      const edge = Math.min(y, 16 - y);
      const fringe = x < 0 || x >= cols;
      if (fringe && (y % 2 || edge === 0 || ((x === -4 || x === cols + 3) && y % 4))) continue;
      const colour = fringe ? (y % 4 ? base : gold)
        : {C: wool, G: gold, '.': base}[charts[Math.floor(x / 12)].rows[x % 12][y]];
      ctx.save();
      ctx.translate((x + 4) * 12, y * 12);
      ctx.fillStyle = colour;
      ctx.fillRect(0, 0, 12, 12);
      ctx.lineWidth = 5;
      for (const shade of ['#1c10264d', '#ffffff36']) {
        ctx.strokeStyle = shade;
        ctx.beginPath();
        ctx.moveTo(1, 1);
        ctx.lineTo(6, 10);
        ctx.lineTo(11, 1);
        ctx.stroke();
        ctx.translate(0, -2);
        ctx.lineWidth = 2;
      }
      ctx.restore();
    }
  }
  return charts;
}

export function openScarf(waits, kind) {
  const dialog = document.getElementById('scarf'), canvas = dialog.querySelector('canvas');
  const days = waits.map(w => w.days).sort((a, b) => b - a).slice(0, 8);
  const charts = knit(canvas, days);
  dialog.querySelector('#patch-order').textContent = charts.map(c => c.name).join(' → ');
  const unique = new Map(charts.map(c => [c.name, c]));
  dialog.querySelector('#stitch-charts').replaceChildren(...Array.from(unique.values(), chartTable));
  dialog.querySelector('#print-scarf').onclick = () => window.print();
  dialog.querySelector('details').open = false;
  dialog.querySelector('strong').textContent = kind === 'past'
    ? `${waits.length} past ${waits.length === 1 ? 'wait' : 'waits'} ended`
    : `${waits.length} ${kind} ${waits.length === 1 ? 'reply' : 'replies'}`;
  dialog.querySelector('ol').replaceChildren(...days.map(day => {
    const item = document.createElement('li');
    item.textContent = `${day} days · ${bands[detuning(day)][1]}`;
    return item;
  }));
  dialog.querySelector('small').textContent = kind === 'past'
    ? 'Only same-conversation replies after 3–365 days in the mail checked. One group reply can end several waits.'
    : kind === 'pretend' ? 'These replies belong to the invented cast.' : 'Only replies found in Sent count. Days reflect the wait when the show began.';
  dialog.showModal();
}

export function saveScarf() {
  downloadPattern(document.querySelector('#scarf canvas'), 'carol-scarf.png');
}

export function downloadPattern(canvas, filename) {
  const link = document.createElement('a');
  link.download = filename;
  link.href = canvas.toDataURL();
  link.click();
}
