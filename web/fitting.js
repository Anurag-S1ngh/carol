import {answered, detuning, sweater} from './gmail.js';
import {downloadPattern, knit} from './scarf.js';
import {drawFootprints, drawSinger} from './draw.js';

const $ = id => document.getElementById(id);
const MEERA = 'meera@invented.example', DAY = 86400000;
const now = Date.UTC(2026, 11, 31);
const letters = {
  draft: ['DRAFT', MEERA, now, 'A draft is still in your pocket.'],
  cc: ['SENT', 'gus@invented.example', now, 'Gus got the reply. Meera only got a copy.'],
  old: ['SENT', MEERA, now - 121 * DAY, 'That letter went out before she asked.'],
  reply: ['SENT', MEERA, now, 'Found in Sent, addressed to Meera after she wrote.']
};

let voice, gone = false;
function listen() {
  if (!voice) return;
  const sample = $('sample');
  const clip = voice.levels[detuning($('days').valueAsNumber)].solo;
  if (gone) { sample.pause(); sample.currentTime = 0; }
  if (clip !== sample.getAttribute('src')) sample.src = clip;
  $('listen').hidden = gone;
}

const earned = new Map();

function sampler(days) {
  const band = detuning(days);
  const added = gone && !earned.has(band);
  if (added) earned.set(band, days);
  for (const button of $('patches').children) {
    const level = detuning(Number(button.value)), done = earned.has(level);
    button.classList.toggle('earned', done);
    button.setAttribute('aria-pressed', level === band);
    const label = button.querySelector('span');
    const text = done ? '✓ Knitted' : 'Try this wait';
    if (label.textContent !== text) label.textContent = text;
  }
  $('view-scarf').hidden = !earned.size;
  if (!added) return gone ? ' That patch is already knitted.' : '';
  const canvas = $('swatch').querySelector('canvas');
  const waits = [...earned.values()];
  canvas.hidden = $('sampler-reset').hidden = false;
  $('sampler-save').hidden = waits.length !== $('patches').children.length;
  const names = knit(canvas, waits).map(chart => chart.name);
  $('patch-progress').textContent = `${names.length} of 4 · ${names.join(' → ')}`;
  return ` You knitted a ${names.at(-1)} (${names.length} of 4).`;
}

function tryLetter(choice) {
  const days = $('days').valueAsNumber;
  const [label, to, date, why] = letters[choice];
  const message = {labelIds: [label], internalDate: String(date), payload: {headers: [
    {name: 'To', value: to}, {name: 'Cc', value: choice === 'cc' ? MEERA : ''}
  ]}};
  gone = answered(message, MEERA, now - days * DAY);
  if (gone) $('wool').replaceChildren(drawFootprints());
  else if (!$('wool').querySelector('.figure')) $('wool').replaceChildren(drawSinger({id: 'w1', sweater: sweater(days, 1, 0)}));
  listen();
  $('verdict').textContent = why + (gone ? ' Meera went home.' : ' Meera stays.') + sampler(days);
  for (const button of $('letters').children) button.setAttribute('aria-pressed', button.value === choice);
}

export async function fit() {
  let previous;
  function wait() {
    const days = $('days').valueAsNumber, cents = detuning(days);
    const knit = sweater(days, 1, 0);
    $('age').textContent = days;
    $('stitches').textContent = `${knit.bulbs} ${knit.bulbs === 1 ? 'bulb' : 'bulbs'} · ${knit.fit} · ${cents ? cents + ' cents off key' : 'in tune'}`;
    $('days').setAttribute('aria-valuetext', `${days} days, ${$('stitches').textContent}`);
    if (previous?.bulbs !== knit.bulbs || previous.fit !== knit.fit) $('wool').replaceChildren();
    previous = knit;
    tryLetter('draft');
  }
  function choose(days) {
    $('days').value = days;
    wait();
    $('days').focus();
  }
  for (const [days, range] of [[3, '3–6'], [7, '7–29'], [30, '30–89'], [90, '90–120']]) {
    const button = document.createElement('button'), patch = document.createElement('canvas');
    button.value = days;
    patch.setAttribute('aria-hidden', 'true');
    const [chart] = knit(patch, [days]);
    const title = document.createElement('b');
    title.textContent = chart.name;
    button.append(patch, title, range + ' days', document.createElement('span'));
    button.addEventListener('click', () => choose(days));
    $('patches').append(button);
  }
  $('sampler-save').onclick = () => downloadPattern($('swatch').querySelector('canvas'), 'carol-sampler.png');
  const empty = $('patch-progress').textContent;
  $('sampler-reset').onclick = () => {
    earned.clear();
    $('swatch').querySelector('canvas').hidden = $('sampler-save').hidden = $('sampler-reset').hidden = true;
    $('patch-progress').textContent = empty;
    choose(41);
  };
  $('days').addEventListener('input', wait);
  for (const button of $('letters').children) button.addEventListener('click', () => tryLetter(button.value));
  wait();
  $('fitting').hidden = false;
  try {
    const response = await fetch('/api/yours');
    if (!response.ok) return;
    const songs = await response.json();
    voice = songs.people[songs.seats[1][0]];
    $('lyric').textContent = `“${voice.verse}” · CHiAKi (DiffSinger)`;
    listen();
  } catch { /* The letter check works without the recordings. */ }
}
