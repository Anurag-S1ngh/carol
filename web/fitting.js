import {answered, detuning, sweater} from './gmail.js';
import {downloadPattern, knit, knitChart} from './scarf.js';
import {drawFootprints, drawSinger} from './draw.js';

const $ = id => document.getElementById(id);
const MEERA = 'meera@invented.example', DAY = 86400000;
const now = Date.UTC(2026, 11, 31, 9);
const letters = {
  draft: ['DRAFT', MEERA, now, 'A draft is still in your pocket.'],
  cc: ['SENT', 'gus@invented.example', now, 'Gus got the reply. Meera only got a copy.', MEERA],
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

const GUS = 'gus@invented.example';
const challenges = {
  3: ['Heart · Both letters are addressed to Meera. Which one left your mailbox?',
      ['Draft', 'DRAFT', MEERA, now, 'The draft never left your mailbox.'],
      ['Sent', 'SENT', MEERA, now, 'You sent it directly to Meera.']],
  7: ['Tree · Both letters were sent. Where must Meera appear?',
      ['To Meera', 'SENT', MEERA, now, 'Meera is a direct recipient.'],
      ['Cc Meera', 'SENT', GUS, now, 'A copy to Meera does not count.', MEERA]],
  30: ['Letter · Gus also wants the photos. Which sent message answers Meera?',
       ['To Gus only', 'SENT', GUS, now, 'Only Gus got this one.'],
       ['To Gus and Meera', 'SENT', GUS + ', ' + MEERA, now, 'Both names are in To. A group reply counts.']],
  90: ['Snowflake · Meera wrote 90 days ago. Which direct reply came strictly later?',
       ['Sent today', 'SENT', MEERA, now, 'You answered 90 days later.'],
       ['Same timestamp', 'SENT', MEERA, now - 90 * DAY, 'The same timestamp cannot prove a later reply.']]
};

const earned = new Map();

function sampler(days, solved = false) {
  const band = detuning(days);
  const added = solved && !earned.has(band);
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
  if (!added) return solved ? ` The ${knitChart(days).name} patch is already knitted.` : '';
  const canvas = $('swatch').querySelector('canvas');
  const waits = [...earned.values()];
  canvas.hidden = $('sampler-reset').hidden = false;
  $('sampler-save').hidden = waits.length !== $('patches').children.length;
  const names = knit(canvas, waits).map(chart => chart.name);
  $('patch-progress').textContent = `${names.length} of 4 · ${names.join(' → ')}`;
  return ` You knitted a ${names.at(-1)} (${names.length} of 4).`;
}

function tryLetter(button, [label, to, date, why, cc = '']) {
  const days = $('days').valueAsNumber;
  const message = {labelIds: [label], internalDate: String(date), payload: {headers: [
    {name: 'To', value: to}, {name: 'Cc', value: cc}
  ]}};
  gone = answered(message, MEERA, now - days * DAY);
  if (gone) $('wool').replaceChildren(drawFootprints());
  else if (!$('wool').querySelector('.figure')) $('wool').replaceChildren(drawSinger({id: 'w1', sweater: sweater(days, 1, 0)}));
  listen();
  const reward = sampler(days, gone && button.parentElement === $('choices'));
  $('verdict').textContent = why + (gone ? ' Meera went home.' : ' Meera stays.') + reward;
  for (const option of button.parentElement.children) option.setAttribute('aria-pressed', option === button);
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
    $('challenge').hidden = true;
    $('letters').hidden = false;
    tryLetter($('letters').firstElementChild, letters.draft);
  }
  function choose(days, practice = false) {
    $('days').value = days;
    wait();
    if (!practice) return $('days').focus();
    const [question, ...options] = challenges[days];
    $('letters').hidden = true;
    $('challenge').hidden = false;
    $('question').textContent = question;
    $('verdict').textContent = '';
    $('choices').replaceChildren(...options.map(([text, ...letter]) => {
      const button = document.createElement('button');
      button.textContent = text;
      button.setAttribute('aria-pressed', 'false');
      button.onclick = () => tryLetter(button, letter);
      return button;
    }));
    $('choices').firstElementChild.focus();
  }
  for (const [days, range] of [[3, '3–6'], [7, '7–29'], [30, '30–89'], [90, '90–120']]) {
    const button = document.createElement('button'), patch = document.createElement('canvas');
    button.value = days;
    patch.setAttribute('aria-hidden', 'true');
    const [chart] = knit(patch, [days]);
    const title = document.createElement('b');
    title.textContent = chart.name;
    button.append(patch, title, range + ' days', document.createElement('span'));
    button.addEventListener('click', () => choose(days, true));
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
  for (const button of $('letters').children) button.addEventListener('click', () => tryLetter(button, letters[button.value]));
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
