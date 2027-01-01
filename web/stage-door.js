const $ = id => document.getElementById(id);
const NAMES = {audition: 'Audition', singing: 'On stage', wings: 'In the wings', quiet: 'Never sung', answered: 'Answered',
  elsewhere: 'Answered elsewhere', let_go: 'Let go', not_a_person: 'Not a person'};
const clock = text => text ? text.replace('T', ' ').replace(/:\d\dZ$/, '') : '';

const PITCHES = ['C', 'C♯', 'D', 'D♯', 'E', 'F', 'F♯', 'G', 'G♯', 'A', 'A♯', 'B'];
const pitch = note => PITCHES[note % 12] + (Math.floor(note / 12) - 1);
const singers = n => `${n} ${n === 1 ? 'singer' : 'singers'}`;
const result = n => n.running ? 'Rehearsing' : n.ok ? 'Finished' : `Failed ${n.error || 'before it ended'}`;
const callList = calls => Object.entries(calls).filter(([, count]) => count).map(([name, count]) => `${name}: ${count}`).join(', ');

function recent(nights) {
  const latest = nights[0], calls = {};
  const finished = nights.filter(n => n.ok).length, running = nights.filter(n => n.running).length;
  for (const night of nights) {
    for (const [name, count] of Object.entries(night.calls)) calls[name] = (calls[name] || 0) + count;
  }
  $('results').textContent = latest
    ? `${finished} finished · ${nights.length - finished - running} failed · ${running} in progress`
    : 'No rehearsals logged yet.';
  $('latest').textContent = latest ? `Last started ${clock(latest.started_at)} UTC · ${result(latest)}` : '';
  $('attempts').textContent = latest ? `Recorded calls · ${callList(calls) || 'none recorded'}` : '';
  $('recent').hidden = false;
}

function boxed(box) {
  $('box').hidden = !box.length;
  $('box').textContent = box.length ? `Box · ${[...box].reverse().map(b => `${b.kind.slice(4)}${b.detail ? `, ${b.detail}` : ''}`).join(' · ')} · ${clock(box[0].at)} UTC` : '';
}

function row(table, ...cells) {
  const line = document.createElement('tr'), heads = $(table).tHead.rows[0].cells;
  cells.forEach((text, i) => { const cell = document.createElement('td'); cell.textContent = text; cell.dataset.head = heads[i].textContent; line.append(cell); });
  return line;
}

async function decide(id, yes, person = false) {
  const reply = await fetch(`/api/audition/${id}`, {method: 'POST', body: JSON.stringify({yes, person}),
    headers: {'X-Carol': '1', 'Content-Type': 'application/json'}});
  await load();
  ($('auditions').querySelector('button') || $('rehearse')).focus();  // the button you pressed is gone
  $('status').textContent = reply.ok ? (yes ? 'They sing after the next rehearsal, tonight or when you press Rehearse now.' : 'Removed. They won\'t come back.') : 'That went wrong. Try again.';
}

function audition(person) {
  const card = document.createElement('article'), who = document.createElement('strong'), words = document.createElement('p');
  who.textContent = `${person.name}, ${person.days} days`;
  words.textContent = `“${person.quote}”${person.status_reason ? ` (${person.status_reason})` : ''}`;
  card.append(who, words, ...[['Yes, they are waiting', true], ['Not waiting now', false, true], ['Not a person', false, false]].map(([text, yes, real]) => {
    const button = document.createElement('button');
    button.textContent = text;
    button.setAttribute('aria-label', `${text}: ${person.name}`);
    button.addEventListener('click', () => decide(person.id, yes, real));
    return button;
  }));
  return card;
}

const look = async () => { const reply = await fetch('/api/stage-door'); if (!reply.ok) throw 0; return reply.json(); };
const RUNNING = 'Rehearsing. This can take a few minutes. Keep this page open.';
let following = false;

async function follow(after, words = RUNNING) {  // until the newest rehearsal, later than `after`, has ended
  $('rehearsing').textContent = words;
  if (following) return;
  following = true;
  for (let tries = 0; tries < 320; tries++) {  // sixteen minutes
    await new Promise(done => setTimeout(done, 3000));
    const newest = await look().then(door => door.nights[0], () => null);
    if (!newest || newest.id === after || newest.running) continue;
    await load();
    $('rehearsing').textContent = newest.ok ? 'Finished. The choir is ready at the front of house.' : 'That rehearsal failed. The last good show stays up.';
    break;
  }
  following = false;
}

async function rehearse() {
  let before, reply;
  try {
    before = (await look()).nights[0];
    reply = await fetch('/api/rehearse', {method: 'POST', headers: {'X-Carol': '1'}});
  } catch { $('rehearsing').textContent = 'That went wrong. Try again.'; return; }
  const busy = reply.status === 409;
  if (!reply.ok && !busy) { $('rehearsing').textContent = 'That went wrong. Try again.'; return; }
  follow(before?.running ? undefined : before?.id, busy ? 'They are already rehearsing. Keep this page open.' : RUNNING);
}

async function load() {
  let door;
  try { door = await look(); } catch { $('status').textContent = 'The log could not be read.'; return; }
  if (door.mode === 'stage') $('status').textContent = 'This cast is invented. Replies by visitors are kept apart and do not change this table.';
  if (door.mode === 'stage') recent(door.nights);
  boxed(door.box);
  if (door.mode === 'stage' && $('fitting').hidden) {
    import('./fitting.js').then(module => module.fit(() => fetch('/api/yours'))).catch(() => {
      $('status').textContent += ' The sweater preview could not load. Refresh to try again.';
    });
  }
  $('tonight').hidden = door.mode !== 'home';
  if (door.nights[0]?.running) follow();
  const sums = door.tally;
  $('tally').hidden = !sums;
  if (sums) {
    $('headline').textContent = `${singers(sums.then)} on day one. ${sums.now} today.`;
    $('sums').textContent = `Day one was ${sums.day_one}, when the first singers joined. Since then: ${sums.answered} answered, with the reply found in Sent. ${sums.closed_by_you} closed by you, which doesn't count as answered. ${sums.joined} joined later.`;
  }
  $('season').hidden = !door.season.length;
  $('words').textContent = `They sing “${door.refrain[0]}” Someone alone sings “${door.refrain[1]}”`;
  $('season').querySelector('ol').replaceChildren(...door.season.map(choir => {
    const line = document.createElement('li');
    line.textContent = `${choir.night}: ${choir.names.join(', ') || 'nobody. The band played alone.'}`;
    return line;
  }));
  const waiting = door.people.filter(p => p.status === 'audition');
  $('auditions').hidden = !waiting.length;
  $('auditions').querySelector('div').replaceChildren(...waiting.map(audition));
  $('people').tBodies[0].replaceChildren(...door.people.filter(p => p.status !== 'audition').map(p => row('people',
    p.name, NAMES[p.status], p.days, p.status === 'quiet' ? 'Not sung' : `${p.cents} cents`, p.notes.map(pitch).join(' ') || (p.status === 'quiet' ? 'Not sung' : 'Not sung yet'), p.quote,
    `Waiting since ${p.since.slice(0, 10)}. ${p.signals.charAt(0).toUpperCase()}${p.signals.slice(1)}`,
    p.closed_at ? `${clock(p.closed_at)}: ${p.status_reason}` : p.status === 'quiet' ? p.status_reason : 'Still waiting', p.decided)));
  $('nights').tBodies[0].replaceChildren(...door.nights.map(n => row('nights',
    clock(n.started_at), result(n), n.seconds?.toFixed(1) ?? '', callList(n.calls) || (n.seconds == null ? 'unknown' : 'none'))));
}
async function thank() {  // whose voice it is, if last night's show has a credit
  try {
    const {credit} = await (await fetch('/api/programme')).json();
    $('credit').textContent = credit || '';
    $('credit').hidden = !credit;
  } catch { /* the rest of the page does not need it */ }
}
$('rehearse').addEventListener('click', rehearse);
load();
thank();

// The page arrives with a little depth: each part tips up into place. Not for reduced motion, and not needed
if (window.gsap && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  window.gsap.from('main > *', {y: 44, rotationX: -16, opacity: 0, transformPerspective: 900, transformOrigin: '50% 0', duration: .6, stagger: .07, ease: 'power3.out', clearProps: 'transform,opacity'});
}
