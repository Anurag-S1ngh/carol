// Conduct the choir. While they rest, you can play their refrain on them: one singer for each note.
// Nothing is timed, so a keyboard, a screen reader or less motion all work. It is a toy. It decides nothing:
// who sings and who leaves is settled by code on the server, and this file never talks to it.
export const NOTES = [62, 62, 62, 64, 62, 62, 57, 59, 57, 59, 61, 62, 62];  // the top line of the refrain, as music/melody.py has it
const HEIGHT = {64: 0, 62: 1, 61: 2, 59: 2, 57: 3};  // high notes go to the first singers, like the poked notes in show.js
const hz = note => 440 * 2 ** ((note - 57) / 12);  // an octave up, where the poked notes sit
const CHORD = [50, 54, 57, 62];  // D major, the notes the singers are poked on
const SMALL = ['No', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve', 'Thirteen'];
const $ = id => document.getElementById(id);
const wait = ms => new Promise(done => setTimeout(done, ms));

export const seatFor = (note, singers) => Math.min(HEIGHT[note], singers - 1);  // fewer singers share the low notes

let stage, step = -1, wrong = 0, round = 0;  // step -1: nobody is conducting. `round` changes when anything takes over
const badge = Object.assign(document.createElement('b'), {className: 'cue'});
badge.setAttribute('aria-hidden', 'true');

// `given`: singers(), hall(), band(), unlock(), load(url), play(tracks, seconds), la(hz, cents), caption(who, words), pose(who), jump(singer)
export function setup(given) {
  stage = given;
  $('conduct').addEventListener('click', () => (step < 0 ? begin() : end()));
}

function begin() {
  round++;
  step = wrong = 0;
  stage.unlock();
  $('conduct').textContent = 'Stop conducting';
  $('score').hidden = false;
  $('words').classList.add('conducting');  // the count takes the speech bubble, where you are already looking
  draw('');
  $('choir').scrollIntoView({block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'});
}

function end() {
  step = -1;
  $('conduct').textContent = 'Conduct the refrain';
  $('score').hidden = true;
  $('words').classList.remove('conducting');
  $('cue').textContent = '';
  badge.remove();
  stage.hall()?.cue([], 0);
}

// The choir is about to sing, or has just stopped. Either way a game in play is over
export function ready(can) {
  round++;
  if (step >= 0) end();
  $('conduct').disabled = !can;
}

function draw(first) {
  const singers = stage.singers(), seats = NOTES.map(note => seatFor(note, singers.length)), next = singers[seats[step]];
  $('notes').replaceChildren(...seats.slice(step, step + 6).map((seat, i) => Object.assign(document.createElement('li'),  // the next few
    {textContent: seat + 1, className: i ? '' : 'now'})));
  $('tally').textContent = `${step} of ${NOTES.length}${wrong ? `, ${wrong} wrong` : ''}`;
  // The count is for a screen reader: without it, the same singer twice in a row would be read only once
  $('cue').replaceChildren(`${first}Next: singer ${seats[step] + 1}, ${next.name}.`, Object.assign(document.createElement('span'), {textContent: ` Note ${step + 1} of ${NOTES.length}.`}));
  badge.textContent = seats[step] + 1;
  $(next.id).append(badge);
  stage.hall()?.cue(seats.slice(step, step + 4).map(seat => singers[seat].id), step);
}

// A singer was tapped. Returns the pitch to sing if it was the right one, or 0: then they sing their own note
export function press(seat) {
  if (step < 0) return 0;
  if (seat !== seatFor(NOTES[step], stage.singers().length)) {
    wrong++;
    draw('Not that one. ');
    return 0;
  }
  const pitch = hz(NOTES[step++]);
  if (step < NOTES.length) draw(''); else finish();
  return pitch;
}

async function finish() {
  const missed = wrong, mine = ++round;
  end();
  $('conduct').textContent = 'Conduct it again';
  await wait(420);  // let the last note ring
  if (mine !== round) return;
  stage.caption('Aunt Marzipan', missed ? `${SMALL[missed] ?? missed} wrong ${missed === 1 ? 'note' : 'notes'}. Still better than they manage. Now answer one.`
    : `${SMALL[NOTES.length]} notes, none wrong. Better than they manage. Now answer one.`);
  stage.pose(null);  // the whole choir answers
  stage.singers().forEach((singer, i) => setTimeout(() => mine === round && stage.jump(singer), i * 120));
  const band = stage.band(), loaded = band && await stage.load(band);
  if (mine !== round) return;
  if (loaded) {
    const song = await stage.play({band}, 3);
    setTimeout(() => song.fade('band', .9), 2300);  // a few bars, not the whole refrain
  } else CHORD.forEach(note => stage.la(hz(note), 0));
  await wait(3200);
  if (mine === round) stage.pose('nobody');
}
