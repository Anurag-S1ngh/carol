import {answered, detuning, sweater} from './gmail.js';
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
  $('verdict').textContent = why + (gone ? ' Meera went home.' : ' Meera stays.');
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
