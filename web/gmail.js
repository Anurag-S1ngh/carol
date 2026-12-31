// A visitor's own inbox, read by their own browser. Google hands over who wrote and when, never the words.
// Nothing here talks to Carol's server, and nothing is kept: close the tab and it is gone.
const SCOPE = 'https://www.googleapis.com/auth/gmail.metadata';
const API = 'https://gmail.googleapis.com/gmail/v1/users/me/', DAY = 864e5;
const HEADERS = ['From', 'To', 'Cc', 'List-Id', 'List-Unsubscribe', 'Auto-Submitted', 'Precedence'];
const MESSAGE = 'id,threadId,labelIds,internalDate,payload/headers';  // named one by one, so Google leaves out the preview text
const AUTOMATIC = /no[-_.]?reply|do[-_.]?not[-_.]?reply|notification|newsletter|mailer-daemon|^support$|^billing$/;  // as in app/waiting.py
export const MOST = 4;
const THREADS = 100, SENT = 80, TALKS = 40;  // Google allows 6000 units a minute. A conversation costs 40, a message 20

// Signing in

let token = null, client = null;

export function prepare(id) {  // loads Google's own script, and only once the visitor has asked to connect
  prepare.ready ||= new Promise((done, fail) => {
    const script = document.createElement('script');
    script.src = 'https://accounts.google.com/gsi/client';
    script.onload = done;
    script.onerror = () => { prepare.ready = null; script.remove(); fail(new Error("Google's sign-in didn't load. Check for an ad blocker, then try again.")); };
    document.head.append(script);
  }).then(() => { client = id; });
  return prepare.ready;
}

export async function signIn(resume = false) {
  const fresh = await new Promise((done, fail) => {
    const oauth = window.google.accounts.oauth2;
    oauth.initTokenClient({client_id: client, scope: SCOPE, include_granted_scopes: false,
      callback: answer => {
        if (answer.error || !oauth.hasGrantedAllScopes(answer, SCOPE)) return fail(new Error("Google didn't get your permission, so Carol can't look."));
        done(answer.access_token);
      },
      error_callback: problem => fail(new Error(problem.type === 'popup_failed_to_open' ? 'Your browser blocked the Google window. Allow it, then try again.'
        : 'The Google window was closed. Nothing was connected.'))}).requestAccessToken();
  });
  if (resume && await mailbox(fresh) !== mail) throw new Error('Choose the same Google account you used for this choir.');
  token = fresh;
}

export function handBack() {  // tell Google that Carol is done with this mailbox
  if (!token) return Promise.resolve(false);
  const old = token;
  token = null;
  return new Promise(done => { setTimeout(() => done(false), 4000); window.google.accounts.oauth2.revoke(old, answer => done(!!answer.successful)); });
}
// The tab is closing, so there is no time to wait for an answer
export const letGo = () => { if (token) navigator.sendBeacon('https://oauth2.googleapis.com/revoke', new URLSearchParams({token})); token = null; };

export class SignedOut extends Error {}

async function ask(path, query = {}, access = token) {
  const url = new URL(API + path);
  for (const [key, value] of Object.entries(query)) for (const one of [value].flat()) url.searchParams.append(key, one);
  for (let tries = 0; ; tries++) {
    const reply = await fetch(url, {headers: {Authorization: `Bearer ${access}`}, referrerPolicy: 'no-referrer'});
    if (reply.ok) return reply.json();
    if (reply.status === 401) {
      if (access === token) token = null;
      throw new SignedOut('Google signed you out.');
    }
    const problem = await reply.json().catch(() => ({})), why = problem.error?.errors?.[0]?.reason || '';
    if (reply.status === 403 && !/rateLimit|quota/i.test(why)) throw new Error('Google said no. This account may not allow outside apps. A personal Gmail should work.');
    if (![403, 429, 500, 502, 503].includes(reply.status) || tries > 5)  // waits just over a minute in all, which is how long Google's limit lasts
      throw new Error("Google didn't answer. Try again in a minute.");
    await new Promise(done => setTimeout(done, 1000 * 2 ** tries * (1 + Math.random() / 2)));
  }
}

const mailbox = async access => (await ask('profile', {fields: 'emailAddress'}, access)).emailAddress.toLowerCase();
const letter = (path, fields) => ask(path, {format: 'metadata', metadataHeaders: HEADERS, fields});
const conversation = id => letter(`threads/${id}`, `id,messages(${MESSAGE})`);

async function each(items, work, progress) {
  const found = [], line = items.entries();
  let done = 0, stopped = false;
  await Promise.all(Array.from({length: 8}, async () => {
    for (const [i, item] of line) {
      if (stopped) break;
      try {
        found[i] = await work(item);
        if (!stopped) progress?.(++done, items.length);
      } catch (error) {
        stopped = true;
        if (error instanceof SignedOut || tired(error)) throw error;
        throw new Error("Carol couldn't finish checking your mail. Please try again.");
      }
    }
  }));
  return found.filter(Boolean);
}
const tired = error => /^Google (said no|didn't answer)/.test(error.message);

// Reading what came back

const header = (message, name) => message.payload?.headers?.find(h => h.name.toLowerCase() === name.toLowerCase())?.value || '';
const when = message => Number(message.internalDate);
const has = (message, label) => (message.labelIds || []).includes(label);
const isMine = message => has(message, 'SENT') && !has(message, 'DRAFT');  // Gmail sets SENT itself. A sender can be forged

function decode(text) {  // names like =?utf-8?Q?Zo=C3=AB?=
  return text.replace(/(\?=)\s+(=\?)/g, '$1$2').replace(/=\?([\w-]+)(?:\*\w+)?\?([bq])\?([^?]*)\?=/gi, (whole, set, kind, body) => {
    try {
      const raw = kind.toLowerCase() === 'b' ? atob(body) : body.replace(/_/g, ' ').replace(/=([\da-f]{2})/gi, (_, hex) => String.fromCharCode(parseInt(hex, 16)));
      return new TextDecoder(set).decode(Uint8Array.from(raw, c => c.charCodeAt(0)));
    } catch { return whole; }
  });
}

export function addresses(line) {
  return (line.match(/(?:"(?:\\.|[^"\\])*"|[^,"])+/g) || []).map(entry => {
    const [, name, address] = entry.match(/^(.*)<([^<>]*)>\s*$/s) || [null, '', entry];
    return {name: name.trim().replace(/^"|"$/g, '').replace(/\\(.)/g, '$1'), address: address.trim().toLowerCase()};
  }).filter(({address}) => /^[\w.+'-]+@[\w.-]+$/.test(address));
}
const listed = (message, ...names) => names.flatMap(name => addresses(header(message, name)).map(a => a.address));

export function firstName(name, address) {
  const full = decode(name).replace(/[\p{Cc}\p{Cf}]/gu, c => '\u200c\u200d'.includes(c) ? c : ''), comma = full.indexOf(',');  // some programs write "Kapoor, Meera"
  const word = (comma < 0 ? full : `${full.slice(comma + 1)} ${full.slice(0, comma)}`).trim().split(/\s+/)[0];
  if (word && !word.includes('@')) return [...word].slice(0, 24).join('');
  const start = address.split(/[@._+-]/)[0];
  return [...start[0].toUpperCase() + start.slice(1)].slice(0, 24).join('');
}

// You sent it, and to them, after they wrote. A copy (Cc) is not an answer
export const answered = (message, address, since) => isMine(message) && when(message) > since && listed(message, 'To').includes(address);

function chronological(thread) {
  return (thread.messages || []).filter(m => !has(m, 'DRAFT') && !has(m, 'TRASH') && m.internalDate && Number.isFinite(when(m)))
    .sort((a, b) => when(a) - when(b));
}

function personalSender(message, me) {
  const from = addresses(header(message, 'From'))[0], to = listed(message, 'To', 'Cc');
  if (!from || me.has(from.address) || AUTOMATIC.test(from.address.split('@')[0])) return null;
  if (header(message, 'List-Id') || header(message, 'List-Unsubscribe') || /bulk|list|junk/i.test(header(message, 'Precedence'))) return null;
  if (!/^(no)?$/i.test(header(message, 'Auto-Submitted').trim())) return null;
  if (to.length > 10 || !to.some(address => me.has(address))) return null;
  return from;
}

// Replay only the conversations already open in this tab. A direct reply closes the
// whole wait, even when it was too short or too long to count. Keep only its length.
export function answeredWaits(threads, me) {
  const waits = [], counted = new Set();
  for (const thread of threads) {
    const pending = new Map();
    for (const message of chronological(thread)) {
      if (!isMine(message)) {
        const from = personalSender(message, me);
        if (from && !pending.has(from.address)) pending.set(from.address, when(message));
        continue;
      }
      for (const address of listed(message, 'To')) {
        const since = pending.get(address);
        if (since === undefined || !answered(message, address, since)) continue;
        pending.delete(address);
        const days = Math.floor((when(message) - since) / DAY);
        const episode = JSON.stringify([thread.id, address, since]);
        if (days < 3 || days > 365 || counted.has(episode)) continue;
        counted.add(episode);
        waits.push({days});
      }
    }
  }
  return waits;
}

// The person waiting in this conversation, or null. The same rules as candidate() in app/waiting.py, without the words
export function waiting(thread, me, sent, now) {
  const messages = chronological(thread), newest = messages.at(-1);
  if (!newest || isMine(newest)) return null;
  const from = personalSender(newest, me);
  if (!from) return null;
  const last = Math.max(0, ...[...messages, ...sent].filter(m => answered(m, from.address, 0)).map(when));
  const theirs = messages.filter(m => !isMine(m) && when(m) > last && addresses(header(m, 'From'))[0]?.address === from.address);
  if (!theirs.length) return null;
  const since = when(theirs[0]), days = Math.floor((now - since) / DAY);
  if (days < 3 || days > 365) return null;
  const before = [...messages, ...sent].some(m => isMine(m) && when(m) < since && listed(m, 'To', 'Cc').includes(from.address));
  return {name: firstName(from.name, from.address), address: from.address, thread: thread.id, since, days, letters: theirs.length, before};
}

export function people(threads, me, sent, now) {
  const found = new Map();
  for (const thread of threads) {
    const person = waiting(thread, me, sent, now), other = person && found.get(person.address);
    if (person && (!other || person.since < other.since)) found.set(person.address, person);
  }
  return [...found.values()].map(p => ({...p, known: p.before || p.letters > 1})).sort((a, b) => b.known - a.known || b.before - a.before || b.days - a.days);
}

// Looking

let me, mail = '', sent = [], threads = [], next, labels;
const seen = new Map();  // your sent mail that has been read already

async function readSent(most) {
  const page = await ask('messages', {labelIds: 'SENT', maxResults: most, fields: 'messages/id'});
  for (const m of await each((page.messages || []).filter(m => !seen.has(m.id)), m => letter(`messages/${m.id}`, MESSAGE))) seen.set(m.id, m);
  sent = [...seen.values()];
}

export async function look(progress, now = Date.now(), further = false) {
  if (!further) {
    threads = []; next = undefined; seen.clear();
    mail = await mailbox(token);
    await readSent(SENT);
    me = new Set([mail, ...sent.filter(isMine).flatMap(m => listed(m, 'From'))]);  // you may send from more than one address
  }
  const list = where => ask('threads', {labelIds: where, maxResults: THREADS, fields: 'threads/id,nextPageToken', ...(next && {pageToken: next})});
  if (!further) labels = ['INBOX', 'CATEGORY_PERSONAL'];
  let page = await list(labels);
  if (!further && !page.threads) page = await list(labels = ['INBOX']);  // no Primary tab in this inbox
  // In a busy inbox 100 conversations can be one day, so the ones you wrote in lately are opened too
  const talks = further ? [] : [...new Set(sent.map(m => m.threadId).filter(Boolean))].slice(0, TALKS);
  const found = [...new Set([...talks, ...(page.threads || []).map(t => t.id)])].filter(id => !threads.some(t => t.id === id));
  const opened = await each(found, conversation, progress);
  threads.push(...opened.filter(t => t.messages?.some(m => has(m, 'INBOX'))));  // archived means you are done with it
  next = page.nextPageToken;
  return {people: people(threads, me, sent, now), answeredWaits: answeredWaits(threads, me), looked: threads.length, more: !!next};
}

export async function check(singer) {  // have you written back?
  await readSent(10);
  const counts = m => answered(m, singer.address, singer.since);
  if (sent.some(counts)) return true;
  const thread = await conversation(singer.thread);
  return thread.messages.some(counts);
}

export const link = singer => `https://mail.google.com/mail/?authuser=${encodeURIComponent(mail)}#all/${encodeURIComponent(singer.thread)}`;

// Dressing them

export const detuning = days => days < 7 ? 0 : days < 30 ? 25 : days < 90 ? 50 : 90;

export function sweater(days, letters, seat) {
  return {motif: 'envelope', bulbs: Math.floor(days / 7), threads: letters - 1, pattern: seat, colours: (seat * 2 + 1) % 6,
    fit: days < 30 ? 'too big' : days < 90 ? 'worn' : 'unravelling'};
}

export function choir(chosen, songs) {
  const used = {};
  return songs.seats[chosen.length].map((voice, i) => {
    const p = chosen[i], song = songs.people[voice], level = detuning(p.days);
    const again = used[level] = (used[level] ?? -1) + 1;
    return {...p, id: `y${i + 5}`,  // draw.js reads the number: faces 5 to 8, so nobody looks like the invented cast
      verse: song.verse, verse_times: song.verse_times, notes: song.notes, ...song.levels[level],
      sweater: sweater(p.days, p.letters, i),
      intro: songs.intros[level][again % 2], farewell: songs.farewells[level]};
  });
}
