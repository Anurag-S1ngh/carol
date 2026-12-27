// This morning's programme, on one sheet of A4. Printing leaves out the buttons.
import {drawSinger} from './draw.js';

const $ = id => document.getElementById(id);
const make = (tag, text, className = '') => Object.assign(document.createElement(tag), {textContent: text, className});
const people = n => `${n} ${n === 1 ? 'person' : 'people'}`;
const tuning = cents => !cents ? 'In tune, for now' : `${Math.abs(cents)} cents ${cents < 0 ? 'flat' : 'sharp'}`;

function entry(singer) {
  const item = document.createElement('li'), words = document.createElement('div'), portrait = drawSinger(singer);
  portrait.setAttribute('aria-hidden', 'true');
  words.append(make('h2', singer.name), make('p', `“${singer.verse}”`, 'verse'),
    make('p', `${singer.days} ${singer.days === 1 ? 'day' : 'days'} waiting. ${tuning(singer.cents_off)}.`),
    make('p', 'Answered', 'box'));  // a box to tick with a pen
  item.append(portrait, words);
  return item;
}

async function start() {
  let show;
  try {
    const reply = await fetch('/api/programme');
    if (!reply.ok) throw 0;
    show = await reply.json();
  } catch { $('status').textContent = 'The programme could not be read. Reload the page.'; return; }
  if (!show.singers.length) {
    $('status').textContent = show.wings || show.auditions ? 'No programme yet. They are still rehearsing.' : 'No programme today. Nobody is waiting for you.';
    return;
  }
  const all = show.singers.length + show.wings;
  $('date').textContent = new Date(`${show.night}T12:00:00Z`).toLocaleDateString('en-GB', {weekday: 'long', day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC'});
  $('billing').textContent = `${people(all)} you haven't answered. One night only, every night.`;
  $('singers').append(...show.singers.map(entry));
  $('refrain').textContent = show.singers.length === 1 ? show.refrain_alone : show.refrain;
  $('wings').hidden = !show.wings;
  $('wings').textContent = `${people(show.wings)} in the wings.`;
  $('owner').textContent = show.invented ? 'This choir is invented. No real mail is anywhere near it.'
    : 'These are real people and their words. Mind where you leave this.';
  $('credit').textContent = show.credit || '';
  document.querySelector('main').hidden = false;
  $('status').textContent = '';
  $('print').disabled = false;
}

$('print').addEventListener('click', () => print());
start();
