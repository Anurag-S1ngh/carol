import {decorate, drawAunt, drawDoor, drawInside, drawFootprints, drawFrame, drawLetter, drawSinger} from './draw.js';
import {paintHall, paintNight} from './scenery.js';
import * as sound from './sound.js';
import * as depth from './depth.js';
import * as conduct from './conduct.js';
import {openScarf, saveScarf} from './scarf.js';
import * as gmail from './gmail.js';

const $ = id => document.getElementById(id);
const wait = ms => new Promise(done => setTimeout(done, ms));
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const session = sessionStorage.carol ||= crypto.randomUUID();
let show, singers = [], turn = 0;  // `turn` changes whenever a new act takes over
let hall = null;  // the WebGL scenery, once it has loaded and if this machine can draw it

async function api(path, body) {
  const audio = body instanceof Blob;
  const reply = await fetch(path, body === undefined ? {} : {
    method: 'POST', body: audio ? body : JSON.stringify(body),
    headers: {'X-Carol': '1', 'X-Session': session, 'Content-Type': audio ? body.type : 'application/json'}});
  const answer = await reply.json().catch(() => ({}));
  if (!reply.ok) throw new Error(typeof answer.detail === 'string' ? answer.detail : 'That went wrong. Try again.');
  return answer;
}

const voices = n => `${n} ${n === 1 ? 'voice' : 'voices'}`;
const node = singer => $(singer.id);

let following = [];  // timers that move the caption along

function caption(who, words) {
  following.forEach(clearTimeout);
  $('who').textContent = who;
  // Every second piece is a word. They are cut up once, here: a screen reader reads each change aloud
  if ($('caption').textContent !== words) $('caption').replaceChildren(...words.split(/(\p{L}+(?:['’]\p{L}+)*)/u)
    .map((piece, i) => i % 2 ? Object.assign(document.createElement('span'), {textContent: piece}) : piece));
  for (const word of $('caption').children) word.className = '';
  $('words').classList.toggle('aunt-says', who === 'Aunt Marzipan');
}

function follow(times) {  // light up each word as it is sung
  const sung = [...$('caption').children];
  if (times?.length !== sung.length) return;
  for (const word of sung) word.className = 'word';
  following = times.map((at, i) => setTimeout(() => {
    sung[i - 1]?.classList.remove('now');
    sung[i].classList.add('sung', 'now');
  }, at * 1000));
}

function pose(active) {  // null: everyone together. A singer: they step forward
  const at = singers.indexOf(active);
  singers.forEach((s, i) => {
    const item = node(s);
    // Eyes go to whoever is performing: the soloist, or Aunt Marzipan up on the left
    item.style.setProperty('--gaze', at >= 0 ? `${Math.sign(at - i) * 4}px` : active === 'nobody' ? '-2.5px' : '0px');
    item.style.setProperty('--tilt', at >= 0 ? (at === i ? '0px' : '1px') : active === 'nobody' ? '-3px' : '0px');
    item.classList.toggle('singing', s === active);
    item.classList.toggle('hushed', !!active && active !== 'nobody' && s !== active);
    item.classList.toggle('together', active === null);
  });
}

// The show

function setScene(scene) {
  document.body.dataset.scene = scene;
  $('porch').hidden = scene === 'show';
  $('show').hidden = scene !== 'show';
  if (scene === 'show') document.querySelector('main').before($('invented')); else $('doorstep').append($('invented'));  // it stays in sight in every scene
  $('doorway').classList.remove('open');
  if (scene !== 'show') depth.leave();
  paint();
}

let painted = '';
function paint() {  // only when something has moved
  const scene = document.body.dataset.scene, canvas = $('scenery'), floor = parseFloat(document.body.style.getPropertyValue('--floor'));
  const at = $('doorway').getBoundingClientRect(), door = {x: at.x, y: at.y + scrollY, w: at.width, h: at.height};
  const key = [scene, canvas.clientWidth, canvas.clientHeight, ...(scene === 'show' ? [floor] : Object.values(door))].map(v => +v ? Math.round(v) : v).join();
  if (key === painted || (scene === 'show' ? !floor : !door.w)) return;
  painted = key;
  if (scene === 'show') paintHall(canvas, floor, hall?.layers[1]); else paintNight(canvas, door, scene === 'silence', hall?.layers);
  hall?.painted(scene, scene === 'show' ? {floor} : {door});
}

// How they sound, in words. Code picked the number from how long they have waited
const tuning = cents => !cents ? 'in tune' : `${{25: 'a bit ', 50: '', 90: 'very '}[Math.abs(cents)] ?? ''}${cents < 0 ? 'flat' : 'sharp'}`;

function layFloor() {  // the floorboards start just above their boots
  const first = document.querySelector('.singer > svg');
  if (first) document.body.style.setProperty('--floor', `${$('choir').getBoundingClientRect().top + scrollY + first.clientHeight * .9}px`);
  paint();
}

const LA = [587.33, 440, 369.99, 293.66];  // a D chord, top to bottom, so any poking sounds like a tune

function poke(s) {  // the choir is an instrument. Each singer is as far off the note as they sing
  const seat = singers.indexOf(s);
  if (seat < 0 || node(s).matches('.bowing, .leaving')) return;
  if ($('skip').disabled) {  // not over a song
    const right = conduct.press(seat);  // while you conduct, the right singer sings the refrain's next note, in tune for once
    sound.la(right || LA[seat % LA.length], right ? 0 : s.cents_off);
  }
  depth.poke(node(s), s.cents_off);
}

function drawChoir() {
  $('choir').replaceChildren(...singers.map(s => {
    const item = document.createElement('li'), card = document.createElement('div');
    const name = document.createElement('h2'), days = document.createElement('p'), answer = document.createElement('button');
    item.id = s.id;
    item.className = 'singer';
    card.className = 'panel';
    name.textContent = s.name;
    days.textContent = `${s.days} days, ${tuning(s.cents_off)}`;
    answer.textContent = 'Answer them';
    answer.setAttribute('aria-label', `Answer them: ${s.name}, waiting ${s.days} days`);
    answer.addEventListener('click', () => openReply(s));
    card.append(name, days, answer);
    const notes = document.createElement('div');
    notes.className = 'notes';
    notes.setAttribute('aria-hidden', 'true');
    notes.style.setProperty('--bend', `${s.cents_off * .6}deg`);  // off-key notes come out crooked
    notes.append(...['♪', '♫', '♪'].map(note => Object.assign(document.createElement('i'), {textContent: note})));
    const figure = drawSinger(s);
    figure.addEventListener('click', () => poke(s));
    item.append(figure, notes, card);
    return item;
  }));
  $('wings').hidden = !show.wings;
  $('wings').textContent = `${show.wings} in the wings`;
  layFloor();
}

function tracksNow() {
  if (singers.length === 1) return {[singers[0].id]: singers[0].alone, band: show.band};
  const parts = show.parts[singers.length];
  return {...Object.fromEntries(singers.map((s, i) => [s.id, s.refrain_parts[parts[i]]])), band: show.band};
}

function places() {  // each voice comes from where its singer stands
  const last = singers.length - 1;
  return last ? Object.fromEntries(singers.map((s, i) => [s.id, 1.2 * i / last - .6])) : {};
}

async function speak(line) {
  caption('Aunt Marzipan', line.caption);
  $('aunt').classList.add('speaking');
  await (await sound.play({aunt: line.audio}, 3.5)).ended;
  $('aunt').classList.remove('speaking');
}

async function refrain() {
  pose(null);
  const alone = singers.length === 1;
  caption(alone ? singers[0].name : 'Everyone', alone ? show.refrain_alone : show.refrain);
  const mine = turn, song = await sound.play(tracksNow(), 10, places());
  if (mine === turn) follow(alone ? show.alone_times : show.refrain_times);
  return song;
}

function rest() {
  pose('nobody');
  $('skip').disabled = true;
  $('encore').disabled = !singers.length;
  conduct.ready(singers.length > 0);
  // The shortest wait is the easiest to answer, and one answer makes the next one easier.
  const easy = singers.length > 1 && singers.reduce((a, b) => (b.days < a.days ? b : a));
  singers.forEach(s => node(s)?.toggleAttribute('data-easy', s === easy));
  caption('Aunt Marzipan', easy ? `Well? Pick one. ${easy.name} has waited least. Start there.`
    : singers.length ? 'Well? Answer them.' : '');
}

async function perform() {
  const mine = ++turn;
  sound.stop();
  conduct.ready(false);
  $('skip').disabled = false;
  $('encore').disabled = true;
  for (const s of singers) {
    pose('nobody');
    await speak(s.intro);
    if (mine !== turn) return;
    pose(s);
    node(s).scrollIntoView({block: 'nearest', behavior: calm ? 'auto' : 'smooth'});
    caption(s.name, s.verse);
    const solo = await sound.play({solo: s.solo}, 7.5);
    if (mine === turn) follow(s.verse_times);
    await solo.ended;
    if (mine !== turn) return;
  }
  await (await refrain()).ended;
  if (mine === turn) rest();
}

// Your letter goes from your hands to theirs
async function deliver(leaver) {
  const item = node(leaver), letter = document.createElement('div');
  caption('Aunt Marzipan', `Post for ${leaver.name}!`);
  pose('nobody');
  item.scrollIntoView({block: 'center', behavior: 'instant'});
  letter.className = 'letter';
  letter.setAttribute('aria-hidden', 'true');
  letter.append(drawLetter());
  item.append(letter);
  sound.chime();
  if (!calm) {
    const to = letter.getBoundingClientRect(), x = innerWidth / 2 - to.x - to.width / 2, y = innerHeight - to.y;
    await letter.animate([{transform: `translate(${x}px, ${y}px) rotate(-30deg) scale(2.6)`}, {transform: `translate(${x * .55}px, ${y * .2 - 130}px) rotate(14deg) scale(1.9)`, offset: .5}, {transform: 'none'}],
      {duration: 1300, easing: 'cubic-bezier(.35, .1, .3, 1)'}).finished;
  }
  item.classList.add('glad');
  await wait(1100);
}

function closeRanks(gone) {  // the others shuffle up instead of jumping
  const before = new Map(singers.map(s => [s, node(s).getBoundingClientRect()]));
  gone.remove();
  layFloor();
  if (!calm) singers.forEach(s => {
    const was = before.get(s), now = node(s).getBoundingClientRect();
    node(s).animate([{transform: `translate(${was.x - now.x}px, ${was.y - now.y}px)`}, {transform: 'none'}], {duration: 650, easing: 'cubic-bezier(.3, 1.3, .5, 1)'});
  });
}

async function bow(leaver) {
  const mine = ++turn;
  sound.stop();
  $('skip').disabled = $('encore').disabled = true;
  conduct.ready(false);
  document.querySelectorAll('.singer button').forEach(b => { b.disabled = true; });
  await deliver(leaver);
  const item = node(leaver), song = await refrain();
  song.fade(leaver.id, .4, singers.length > 1 ? 2 : 1.3);  // they step forward for one last line
  await wait(1800);
  item.classList.add('bowing');
  await wait(1700);
  item.classList.remove('bowing');
  item.classList.add('leaving');
  const seat = singers.indexOf(leaver);  // the others watch their friend go
  singers.forEach((s, i) => s !== leaver && node(s).style.setProperty('--gaze', `${Math.sign(seat - i) * 4}px`));
  song.fade(leaver.id, 3.6);  // the music goes on without them
  if (singers.length === 1) song.fade('band', 3.6, 1.8);  // and fills the room when nobody is left
  await song.ended;
  singers = singers.filter(s => s !== leaver);
  closeRanks(item);
  pose('nobody');
  await wait(calm ? 0 : 900);  // a moment with the gap before she speaks
  await speak(leaver.farewell);
  if (mine !== turn) return;
  if (!singers.length && !show.wings) return silence(true);
  document.querySelectorAll('.singer button').forEach(b => { b.disabled = false; });
  if (singers.length) {
    (document.activeElement === document.body) && document.querySelector('.singer button').focus({preventScroll: true});
    $('skip').disabled = false;
    await (await refrain()).ended;
  }
  if (mine === turn) {
    rest();
    if (!singers.length) caption('Aunt Marzipan', 'The rest come out tomorrow. They are still warming up.');
  }
}

async function silence(justNow) {
  if (justNow && show.amen) {  // older programmes have none
    caption('The band', 'Amen.');
    await (await sound.play({amen: show.amen}, 3)).ended;
  }
  if (justNow) await speak(show.finale);
  sound.stop();
  setScene('silence');
  const more = show.auditions || show.quiet;  // not on stage, but still waiting
  $('count').textContent = more || show.yours ? 'Nobody is left singing.' : 'Nobody is waiting for you.';
  if (more) pointTo(show.auditions ? `${people(show.auditions)} to audition` : `${show.quiet} waiting quietly`);
  $('bell').hidden = true;
  $('after-show').hidden = false;
  $('keepsake').hidden = !completed.size;
  $('again').hidden = $('share').hidden = !show.invented && !show.yours;
  $('write').hidden = !show.invented;
  if (show.yours) {
    $('again').textContent = 'Back to the start';
    gmail.handBack().then(back => { $('invented').textContent = back ? 'Carol has given Google back its key to your mail.' : 'Close this tab and Carol forgets your mail.'; });
  }
  // On the stage it was pretend, so point at the real thing. At home, count what code found
  $('thought').textContent = show.yours ? 'Those were real people.' : show.invented ? 'That was pretend. Who did you think of?'
    : show.answered ? `${people(show.answered)} answered so far. Code found every reply in your sent mail.` : '';
  $('encore').disabled = $('skip').disabled = true;
  if (justNow) $('count').focus();
}

async function openDoor() {
  sound.unlock();
  sound.doorbell();
  $('bell').disabled = true;
  const files = singers.flatMap(s => [s.intro.audio, s.solo]).concat(Object.values(tracksNow()));
  files.forEach(sound.load);
  await wait(900);
  $('doorway').classList.add('open');
  await wait(depth.on ? 1000 : 1900);  // long enough to see who is in the hall
  await depth.through();
  setScene('show');
  drawChoir();
  depth.arrive();
  $('choir').querySelector('button').focus({preventScroll: true});
  perform();
}

// Answering

let answering, recorder, stream, startedAt = 0, latched = false, limit, watching;
const unsent = new Map();  // your words for each person, kept while this page is open
// Fixed first lines. No model writes them, and at home they claim nothing that may be untrue
const STARTERS = {true: ['I saw this and panicked.', 'I have no excuse. Hello.', 'I wrote a reply in my head in October.'],
  false: ["I'm sorry this took so long.", 'I saw your message and kept meaning to answer.', 'Thank you for waiting for me.']};

function keepWords() {
  if (answering) unsent.set(answering.id, {typed: $('typed').value, draft: $('draft').value, drafting: !$('step-draft').hidden});
}
const status = words => { $('reply-status').textContent = words; };

function step(name) {
  $('step-say').hidden = name !== 'say';
  $('step-draft').hidden = name !== 'draft';
  $('step-yours').hidden = name !== 'yours';
}

function openReply(singer) {
  answering = singer;
  turn++;
  sound.stop();
  rest();
  clearInterval(watching);
  $('reply-title').textContent = `Answer ${singer.name}`;
  $('reply-when').textContent = [`They wrote ${singer.days} days ago.`, ...(singer.why || [])].join(' ');
  $('reply-quote').textContent = singer.quote || '';
  $('reply-quote').hidden = !singer.quote;
  const thing = singer.box;
  $('in-box').hidden = !thing;
  $('in-box').textContent = thing ? `Carol looked, and it was in Box the whole time: ${thing.name}${thing.files > 1 ? `, ${thing.files} files` : ''}.`
    + (thing.link ? '' : ' It has no open link yet. Make one in Box if you want to send it.') : '';
  $('add-link').hidden = !thing?.link;
  if (show.yours) $('open-thread').href = gmail.link(singer);
  const face = drawSinger(singer);
  face.setAttribute('viewBox', '38 -12 124 124');
  $('stamp').replaceChildren(face);
  const kept = unsent.get(singer.id) || {typed: '', draft: ''};
  $('typed').value = kept.typed;
  $('draft').value = kept.draft;
  $('heard').textContent = '';
  $('starters').replaceChildren(...STARTERS[show.invented].map(line => {
    const button = document.createElement('button');
    button.className = 'plain';
    button.textContent = line;
    button.addEventListener('click', () => { $('typed').value = `${line} `; $('typed').focus(); });
    return button;
  }));
  $('sent-already').hidden = show.invented || show.yours;
  $('save').textContent = show.invented ? 'Send it (pretend)' : 'Put this draft in Gmail';
  $('after').hidden = true;
  $('other-ways').hidden = show.invented;
  $('other-ways').open = false;
  $('hold').disabled = !(navigator.mediaDevices && window.MediaRecorder);
  if ($('hold').disabled) $('hold-help').textContent = "This browser can't record. Type it instead.";
  step(show.yours ? 'yours' : kept.drafting ? 'draft' : 'say');
  status('');
  $('reply').showModal();
  depth.unfold($('reply'));
}

async function submitWords(body) {
  const asked = answering;
  status(body instanceof Blob ? 'Listening…' : 'Writing it down…');
  $('use-typed').disabled = true;
  try {
    const said = await api(`/api/waiting/${asked.id.slice(1)}/say`, body);
    if (asked !== answering) return;
    $('heard').textContent = `You said: “${said.transcript}”`;
    $('draft').value = said.draft;
    $('after').hidden = true;
    step('draft');
    status('');
    $('draft').focus();
  } catch (error) { status(error.message); } finally { $('use-typed').disabled = false; }
}

async function startRecording() {
  if (recorder) return;
  startedAt = Date.now();
  latched = false;
  const button = $('hold');
  try {
    recorder = 'asking';
    const asked = answering;
    stream = await navigator.mediaDevices.getUserMedia({audio: true});
    if (!$('reply').open || asked !== answering) {  // you closed the letter while the browser was asking
      stream.getTracks().forEach(track => track.stop());
      recorder = null;
      return;
    }
  } catch {
    recorder = null;
    return status('No microphone. Type it instead.');
  }
  const pieces = [];
  recorder = new MediaRecorder(stream);
  recorder.ondataavailable = event => pieces.push(event.data);
  recorder.onstop = () => {
    const kind = recorder.mimeType || 'audio/webm';
    recorder = null;
    clearTimeout(limit);
    stream.getTracks().forEach(track => track.stop());
    button.classList.remove('on');
    button.textContent = 'Hold to talk';
    if ($('reply').open) submitWords(new Blob(pieces, {type: kind.replace('video/', 'audio/')}));
  };
  recorder.start();
  button.classList.add('on');
  button.textContent = 'Listening. Go on.';
  status('');
  limit = setTimeout(stopRecording, show.longest * 1000 - 300);
}
function stopRecording() { if (recorder?.state === 'recording') recorder.stop(); }
function press() { if (recorder?.state === 'recording') { stopRecording(); latched = true; } else startRecording(); }
function release() {  // a quick tap keeps listening until the next tap
  if (latched || !recorder) return;
  if (Date.now() - startedAt > 500) stopRecording();
}

function addLink() {  // you press it, and you still read the letter before anything is saved
  const {name, link} = answering.box, draft = $('draft');
  if (draft.value.includes(link)) return status('The link is already in.');
  draft.value = `${draft.value.trim()}\n\n${name}: ${link}`.trim();
  status('The link is in. Read it before you send it.');
  draft.focus();
}

async function save() {
  const words = $('draft').value, asked = answering;
  $('save').disabled = true;
  try {
    if (show.invented) {
      status('Checking your sent mail.');
      const found = await api(`/api/stage/${session}/send`, {id: Number(asked.id.slice(1)), body: words});
      $('sent').hidden = false;
      $('sent').querySelector('ul').replaceChildren(...found.sent.map(mail => {
        const line = document.createElement('li');
        const to = show.singers.find(s => s.id === `w${mail.waiting_id}`)?.name || 'someone';
        line.textContent = `To ${to}: ${mail.body}`;
        return line;
      }));
      if (found.left) verified(asked);
    } else {
      status('Saving…');
      const {url} = await api(`/api/waiting/${asked.id.slice(1)}/draft`, {body: words});
      $('open').href = url;
      $('after').hidden = false;
      status('Saved as a draft. Nothing has been sent.');
      $('open').focus();
    }
  } catch (error) { status(error.message); } finally { $('save').disabled = false; }
}

const completed = new Map();
function verified(singer) {
  if (!singers.includes(singer)) return;
  if (show.invented || show.yours) completed.set(singer.id, {days: singer.days});
  leave(singer);
}

async function check(asked, loud) {
  if (!singers.includes(asked)) return clearInterval(watching);
  if (loud) status('Checking your sent mail.');
  try {
    if (show.yours ? await gmail.check(asked) : (await api(`/api/waiting/${asked.id.slice(1)}/check`, {})).left) verified(asked);
    else if (loud) status(`No reply found in the mail checked. ${asked.name} stays.`);
  } catch (error) {
    if (!(error instanceof gmail.SignedOut)) { if (loud) status(error.message); return; }
    clearInterval(watching);  // Google's pass lasts an hour
    if (loud) gmail.signIn(true).then(() => check(asked, true), problem => status(problem.message));
    else status('Google signed you out. Press "I wrote back" to sign in again.');
  }
}

function watch() {  // every 15 seconds for five minutes after you open the draft
  const asked = answering, until = Date.now() + 300000;
  clearInterval(watching);
  watching = setInterval(() => { if (Date.now() > until) clearInterval(watching); else check(asked, false); }, 15000);
}

function leave(singer) {
  unsent.delete(singer.id);
  if (!singers.includes(singer)) return;
  clearInterval(watching);
  answering = null;  // so closing the letter keeps none of their words
  $('reply').close();
  bow(singer);
}

const people = n => n === 1 ? '1 person' : `${n} people`;

function pointTo(words) {
  $('next').hidden = false;
  $('next').firstChild.textContent = words;
}

// What the door says when nobody can sing. Never "nobody is waiting" unless Carol looked and found nobody
function closedDoor(failed) {
  if (!show.last && !show.auditions) return ['The choir has not rehearsed yet.', 'Go to the stage door'];
  if (show.auditions) return [`Nobody sings until you say so. ${people(show.auditions)} to audition.`, 'Hold the auditions'];
  if (failed) return ['Last night\'s rehearsal failed, so Carol doesn\'t know who is waiting.', 'See what went wrong'];
  if (show.wings) return [`${voices(show.wings)} warming up. They sing after the next rehearsal.`, 'Rehearse now'];
  if (!show.last.model) return ['Carol couldn\'t look for new people last night. Nobody you chose is waiting.', 'See what went wrong'];
  if (show.quiet) return [`Nobody is singing. ${people(show.quiet)} waiting quietly.`, 'See them at the stage door'];
  return [];
}

async function start() {
  decorate($('snow'), $('lights'));
  depth.title();
  addEventListener('keydown', event => {  // 1 to 4 play the choir, unless you are writing
    const s = singers[+event.key - 1];
    if (!s || $('reply').open || $('show').hidden || event.ctrlKey || event.metaKey || event.altKey || event.target.matches('input, textarea')) return;
    poke(s);
  });
  conduct.setup({singers: () => singers, hall: () => hall, band: () => show.band, unlock: sound.unlock, load: sound.load, play: sound.play, la: sound.la,
    caption, pose, jump: s => depth.poke(node(s), 0)});
  $('aunt').append(drawAunt());
  $('inside').append(drawInside());
  $('door').append(...drawDoor());
  $('frame').append(drawFrame());
  $('footprints').append(drawFootprints());
  try { show = await api('/api/programme'); } catch { $('count').textContent = 'The door is stuck. Reload the page.'; return; }
  singers = [...show.singers];
  $('invented').hidden = !show.invented;  // at home your mail is already here
  $('connect').hidden = $('connect-note').hidden = !show.google;
  if (show.google) $('invented').textContent = 'This choir is invented. Connected mail stays in your browser.';
  $('doorstep').classList.remove('listening');
  $('auditions').textContent = show.auditions ? ` (${show.auditions} to audition)` : '';
  const failed = show.last && !show.last.ok;
  if (!singers.length) {
    const [says, link] = closedDoor(failed);
    if (!says) return silence(false);
    $('count').textContent = says;
    pointTo(link);
    $('bell').hidden = true;
    return;
  }
  const all = singers.length + show.wings;
  $('count').textContent = `${voices(all)} behind this door.` + (failed ? ' Last night\'s rehearsal failed, so this is the show from before.' : '');
  $('bell').disabled = false;
  if (!show.invented) sentSince();
}

// You may have pressed Send in Gmail and come back later. Look once, quietly, while the door is shut
async function sentSince() {
  const home = [];
  await Promise.all(singers.map(async s => {
    try { if ((await api(`/api/waiting/${s.id.slice(1)}/check`, {})).left) home.push(s); } catch { /* the night run will look again */ }
  }));
  if (!home.length || document.body.dataset.scene !== 'door' || $('bell').disabled) return;
  singers = singers.filter(s => !home.includes(s));
  const names = home.map(s => s.name).join(' and ');
  const gone = `Your reply to ${names} was found. ${home.length === 1 ? 'They have' : 'They have all'} gone home.`;
  if (singers.length) $('count').textContent = `${voices(singers.length + show.wings)} behind this door. ${gone}`;
  else if (show.wings) { $('count').textContent = `${gone} ${voices(show.wings)} warming up for tomorrow.`; $('bell').hidden = true; }
  else { await silence(false); $('count').textContent = `${gone} Nobody is waiting for you.`; }
}

// Your own Gmail. This browser reads it, and picks from songs that fit anybody

const yours = words => { $('yours-status').textContent = words; };
const PAGE = 12;
let found = [], pickLimit = PAGE;

async function openYours() {
  $('yours').showModal();
  depth.unfold($('yours'));
  yours('');
  try { await gmail.prepare(show.google); $('sign-in').disabled = false; } catch (error) { yours(error.message); }
}

function offer({people, looked, more, answeredWaits}) {
  const history = $('history');
  history.hidden = !answeredWaits.length;
  history.textContent = `See the scarf · ${answeredWaits.length} past ${answeredWaits.length === 1 ? 'wait' : 'waits'} ended`;
  history.onclick = () => openScarf(answeredWaits, 'past');
  const ticked = new Set([...$('waiting').querySelectorAll(':checked')].map(box => box.value)), first = !found.length;
  found = people;
  pickLimit = PAGE;
  const suggested = first ? found.filter(p => p.known).slice(0, gmail.MOST) : [];
  $('waiting').replaceChildren(...found.map(p => {
    const line = document.createElement('li'), label = document.createElement('label'), box = document.createElement('input'), more = document.createElement('small');
    box.type = 'checkbox';
    box.value = p.address;
    box.checked = ticked.has(p.address) || suggested.includes(p);
    more.textContent = [`${p.days} days`, p.letters > 1 && `wrote ${p.letters} times`, p.before && 'you have written to them before'].filter(Boolean).join(', ');
    label.append(box, Object.assign(document.createElement('span'), {textContent: p.name}), more);
    label.title = p.address;
    line.append(label);
    return line;
  }));
  $('yours-ask').hidden = true;
  $('yours-pick').hidden = false;
  $('yours-pick').querySelector('fieldset').hidden = $('let-in').hidden = !found.length;
  $('further').hidden = !more;
  yours(`Carol looked at ${looked} conversations${found.length ? '.' : more ? ' and found nobody waiting in them. Older mail may hold someone.' : ' and found nobody waiting in them.'}`);
  pickable();
}

function pickable() {
  const boxes = [...$('waiting').querySelectorAll('input')], n = boxes.filter(b => b.checked).length;
  const query = $('find-person').value.trim().toLowerCase();
  let matches = 0, visible = 0;
  boxes.forEach((box, i) => {
    const person = found[i];
    const match = person.name.toLowerCase().includes(query) || person.address.includes(query);
    if (match) matches++;
    const shown = box.checked || (match && matches <= pickLimit);
    if (match && shown) visible++;
    box.closest('li').hidden = !shown;
    box.disabled = !box.checked && n >= gmail.MOST;
  });
  $('show-more').hidden = visible === matches;
  const count = matches ? `${visible} of ${matches} matches` : 'No matches';
  $('pick-count').textContent = `${count} · ${n} of ${gmail.MOST} picked. Picks stay visible.`;
  $('let-in').disabled = !n;
}

async function search(further) {
  $('sign-in').disabled = $('further').disabled = true;
  try {
    if (!further) {
      found = [];
      $('waiting').replaceChildren();
      $('find-person').value = '';
      yours('Waiting for you in the Google window…'); await gmail.signIn();
    }
    yours('Looking through your sent mail…');
    let told = 0;  // a screen reader hears every change, so only say it now and then
    offer(await gmail.look((done, all) => { if (done >= told) { yours(`Looking at conversation ${done} of ${all}…`); told = done + 25; } }, Date.now(), further));
    (found.length ? $('find-person') : $('yours-status')).focus();
  } catch (error) {
    if (error instanceof gmail.SignedOut) { $('yours-pick').hidden = true; $('yours-ask').hidden = false; }
    yours(error.message);
  } finally { $('sign-in').disabled = $('further').disabled = false; }
}

async function letIn() {
  const chosen = found.filter((_, i) => $('waiting').children[i].querySelector('input').checked);
  sound.unlock();
  $('let-in').disabled = true;
  try {
    singers = gmail.choir(chosen, await api('/api/yours'));
    show = {...show, yours: true, invented: false, singers: [...singers], wings: 0, auditions: 0, quiet: 0};
  } catch (error) { yours(error.message); $('let-in').disabled = false; return; }
  $('invented').textContent = 'These people are real. Your mail stays in this browser.';
  $('count').textContent = `${voices(singers.length)} behind this door.`;
  $('connect').hidden = $('connect-note').hidden = true;
  $('yours').close();
  openDoor();
}

async function buildHall() {  // late, so the first picture is never kept waiting. Not for reduced motion
  const flat = () => { hall = null; depth.stage(null); painted = ''; paint(); };
  try { hall = depth.on ? (await import('./hall.js')).start({scenery: $('scenery'), gsap: window.gsap, gone: flat}) : null; } catch { hall = null; }
  if (!hall) return;
  depth.stage(hall);
  painted = '';
  paint();
}

addEventListener('load', () => setTimeout(buildHall, 60));
addEventListener('resize', layFloor);
const settled = new ResizeObserver(paint);  // the house has to stand where the door is
[$('scenery'), $('doorstep'), $('doorway'), $('tagline'), $('invented')].forEach(part => settled.observe(part));
document.fonts.ready.then(paint);
$('bell').addEventListener('click', openDoor);
$('doorway').addEventListener('click', () => $('bell').hidden || $('bell').click());  // people click the door too
$('keepsake').addEventListener('click', () => openScarf([...completed.values()], show.invented ? 'pretend' : 'verified'));
$('save-scarf').addEventListener('click', saveScarf);
$('again').addEventListener('click', () => location.reload());
$('share').addEventListener('click', async () => {
  const link = {title: 'Carol', text: "Every voice in this choir is someone you haven't answered.", url: location.origin + '/'};
  try {
    if (navigator.share) await navigator.share(link);
    else { await navigator.clipboard.writeText(link.url); $('share').textContent = 'Link copied'; }
  } catch { /* you changed your mind */ }
});
$('encore').addEventListener('click', () => { sound.unlock(); perform(); });
$('skip').addEventListener('click', () => { turn++; sound.stop(); $('aunt').classList.remove('speaking'); rest(); });
$('mute').addEventListener('click', () => {
  const on = $('mute').getAttribute('aria-pressed') !== 'true';
  $('mute').setAttribute('aria-pressed', on);
  sound.setMuted(on);
});
$('hold').addEventListener('pointerdown', press);
for (const kind of ['pointerup', 'pointercancel', 'pointerleave']) $('hold').addEventListener(kind, release);
$('hold').addEventListener('keydown', event => { if ([' ', 'Enter'].includes(event.key)) { event.preventDefault(); if (!event.repeat) press(); } });
$('hold').addEventListener('keyup', event => { if ([' ', 'Enter'].includes(event.key)) { event.preventDefault(); release(); } });
$('hold').addEventListener('click', event => { if (!event.detail) press(); });  // a screen reader presses without a pointer or a key
$('use-typed').addEventListener('click', () => submitWords({text: $('typed').value}));
$('save').addEventListener('click', save);
$('add-link').addEventListener('click', addLink);
$('redo').addEventListener('click', () => { step('say'); status(''); $('hold').focus(); });
$('open').addEventListener('click', watch);
$('i-sent-it').addEventListener('click', () => check(answering, true));
$('open-thread').addEventListener('click', watch);
$('wrote-back').addEventListener('click', () => check(answering, true));
$('connect').addEventListener('click', openYours);
$('sign-in').addEventListener('click', () => search(false));
$('further').addEventListener('click', () => search(true));
$('find-person').addEventListener('input', () => { pickLimit = PAGE; pickable(); });
$('find-person').addEventListener('keydown', event => { if (event.key === 'Enter') event.preventDefault(); });
$('show-more').addEventListener('click', () => {
  const hidden = [...$('waiting').querySelectorAll('li[hidden]')];
  pickLimit += PAGE;
  pickable();
  (hidden.find(row => !row.hidden)?.querySelector('input:enabled') || $('find-person')).focus();
});
$('waiting').addEventListener('change', event => {
  pickable();
  if (event.target.closest('li').hidden) $('find-person').focus();
});
$('yours-pick').addEventListener('submit', event => { event.preventDefault(); letIn(); });
$('close-yours').addEventListener('click', async () => { await depth.fold($('yours')); $('yours').close(); });
addEventListener('pagehide', gmail.letGo);
const closeReply = async () => { await depth.fold($('reply')); $('reply').close(); };
$('close-reply').addEventListener('click', closeReply);
$('reply').addEventListener('cancel', event => { if (depth.on) { event.preventDefault(); closeReply(); } });  // Escape folds it too
$('look').addEventListener('click', () => check(answering, true));
$('reply').addEventListener('close', () => { stopRecording(); keepWords(); });
document.querySelectorAll('[data-end]').forEach(button => button.addEventListener('click', async () => {
  try { if (show.yours || (await api(`/api/waiting/${answering.id.slice(1)}/${button.dataset.end}`, {})).left) leave(answering); } catch (error) { status(error.message); }
}));
start();
