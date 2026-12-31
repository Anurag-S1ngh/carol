import {detuning} from './gmail.js';

// Each pattern uses the same waiting thresholds as the choir.
const bands = {
  0: ['#06775c', 'heart', [0x66, 0xff, 0xff, 0x7e, 0x3c, 0x18, 0]],
  25: ['#bc173f', 'tree', [0x18, 0x3c, 0x18, 0x7e, 0x3c, 0xff, 0x18]],
  50: ['#6b2b86', 'letter', [0xff, 0xc3, 0xa5, 0x99, 0x81, 0x81, 0xff]],
  90: ['#095679', 'snowflake', [0x99, 0x5a, 0x3c, 0xff, 0x3c, 0x5a, 0x99]]
};

function knit(canvas, days) {
  const cols = 12 * days.length, wool = '#ffefca', gold = '#ffb829';
  canvas.width = (cols + 8) * 12;
  canvas.height = 17 * 12;
  const ctx = canvas.getContext('2d');
  ctx.lineCap = 'round';
  for (let x = -4; x < cols + 4; x++) {
    const [base, , pattern] = bands[detuning(days[Math.max(0, Math.min(days.length - 1, Math.floor(x / 12)))])];
    for (let y = 0; y < 17; y++) {
      const edge = Math.min(y, 16 - y), col = x % 12;
      const fringe = x < 0 || x >= cols;
      if (fringe && (y % 2 || edge === 0 || ((x === -4 || x === cols + 3) && y % 4))) continue;
      const motif = edge >= 5 && col >= 2 && col < 10 && (pattern[y - 5] & (1 << (col - 2)));
      const stripe = edge === 1 || (edge === 3 && x % 2 === 0);
      const colour = fringe ? (y % 4 ? base : gold) : motif ? wool : stripe ? gold : base;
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
}

export function openScarf(waits, kind) {
  const dialog = document.getElementById('scarf'), canvas = dialog.querySelector('canvas');
  const days = waits.map(w => w.days).sort((a, b) => b - a).slice(0, 8);
  knit(canvas, days);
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
  const link = document.createElement('a');
  link.download = 'carol-scarf.png';
  link.href = document.querySelector('#scarf canvas').toDataURL();
  link.click();
}
