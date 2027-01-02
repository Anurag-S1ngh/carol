// The rules a visitor's browser uses to decide who is waiting. Run by tests/test_yours.py. All mail here is invented.
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {addresses, answered, answeredWaits, check, choir, firstName, look, people, signIn, waiting} from '../web/gmail.js';

const NOW = Date.parse('2026-12-30T12:00:00Z'), DAY = 864e5, ME = new Set(['me@home.example']);
let made = 0;
const mail = (from, to, days, {labels = ['INBOX'], ...headers} = {}) => ({id: `m${++made}`, labelIds: labels, internalDate: String(NOW - days * DAY),
  payload: {headers: [['From', from], ['To', to], ...Object.entries(headers)].map(([name, value]) => ({name, value}))}});
const mine = (to, days, more = {}) => mail('Me <me@home.example>', to, days, {labels: ['SENT'], ...more});
const thread = (...messages) => ({id: `t${made}`, messages});
const who = (messages, sent = []) => waiting(thread(...messages), ME, sent, NOW);
const MEERA = 'Meera Kapoor <meera@friend.example>', TO_ME = 'me@home.example';

test('someone you never answered is waiting, since their first letter', () => {
  const found = who([mail(MEERA, TO_ME, 41), mail(MEERA, TO_ME, 20)]);
  assert.deepEqual([found.name, found.address, found.days, found.letters], ['Meera', 'meera@friend.example', 41, 2]);
});
test('your reply ends it, and a later letter starts it again', () => {
  assert.equal(who([mail(MEERA, TO_ME, 41), mine(MEERA, 40)]), null);
  assert.equal(who([mail(MEERA, TO_ME, 41), mine(MEERA, 40), mail(MEERA, TO_ME, 9)]).days, 9);
});
test('a reply in another conversation counts too', () => {
  assert.equal(who([mail(MEERA, TO_ME, 41)], [mine(MEERA, 12)]), null);
  assert.equal(who([mail(MEERA, TO_ME, 41)], [mine(MEERA, 60)]).before, true);
});
test('a draft, a copy or a forged sender is not an answer', () => {
  assert.equal(who([mail(MEERA, TO_ME, 41), mine(MEERA, 3, {labels: ['DRAFT']})]).days, 41);
  assert.equal(who([mail(MEERA, TO_ME, 41)], [mine('else@friend.example', 12, {Cc: MEERA})]).days, 41);
  assert.equal(answered(mail('Me <me@home.example>', MEERA, 1), 'meera@friend.example', NOW - 41 * DAY), false);
  assert.equal(answered(mine(MEERA, 1), 'meera@friend.example', NOW - 41 * DAY), true);
  assert.equal(answered(mine(MEERA, 50), 'meera@friend.example', NOW - 41 * DAY), false);
});
test('machines, lists, crowds and strangers to your address stay out', () => {
  for (const from of ['no-reply@shop.example', 'Billing <billing@shop.example>', 'newsletter@shop.example']) assert.equal(who([mail(from, TO_ME, 9)]), null, from);
  for (const more of [{'List-Unsubscribe': '<x>'}, {'List-Id': 'x'}, {'Auto-Submitted': 'auto-generated'}, {Precedence: 'bulk'}])
    assert.equal(who([mail(MEERA, TO_ME, 9, more)]), null, JSON.stringify(more));
  assert.equal(who([mail(MEERA, TO_ME, 9, {'Auto-Submitted': 'no'})]).days, 9);
  assert.equal(who([mail(MEERA, Array.from({length: 11}, (_, i) => `a${i}@x.example`).concat(TO_ME).join(', '), 9)]), null);
  assert.equal(who([mail(MEERA, 'team@work.example', 9)]), null);
});
test('three days is the shortest wait, a year the longest', () => {
  assert.equal(who([mail(MEERA, TO_ME, 2.9)]), null);
  assert.equal(who([mail(MEERA, TO_ME, 3)]).days, 3);
  assert.equal(who([mail(MEERA, TO_ME, 366)]), null);
});
test('names survive commas, quotes and encoding, and hostile ones are only text', () => {
  assert.deepEqual(addresses('"Kapoor, Meera" <Meera@Friend.example>, gus@friend.example'),
    [{name: 'Kapoor, Meera', address: 'meera@friend.example'}, {name: '', address: 'gus@friend.example'}]);
  assert.equal(firstName('Kapoor, Meera', 'x@y.example'), 'Meera');
  assert.equal(firstName('=?UTF-8?B?Wm/DqyBCZWxs?=', 'x@y.example'), 'Zoë');
  assert.equal(firstName('=?utf-8?Q?Zo=C3=AB_Bell?=', 'x@y.example'), 'Zoë');
  assert.equal(firstName('', 'gus.b@friend.example'), 'Gus');
  assert.equal(firstName('x'.repeat(90), 'x@y.example').length, 24);
  assert.deepEqual(addresses('nonsense'), []);
  assert.equal(waiting({id: 't', messages: [{id: 'm'}]}, ME, [], NOW), null);
  assert.equal(waiting({id: 't'}, ME, [], NOW), null);
});
test('one person sings once, and people you have written to come first', () => {
  const found = people([thread(mail('Gus <gus@friend.example>', TO_ME, 90)), thread(mail(MEERA, TO_ME, 5)), thread(mail(MEERA, TO_ME, 41))], ME, [mine(MEERA, 200)], NOW);
  assert.deepEqual(found.map(p => [p.name, p.days, p.known]), [['Meera', 41, true], ['Gus', 90, false]]);
});

test('answered waits count one direct reply per person and episode, not every reminder or follow-up', () => {
  const first = mail(MEERA, TO_ME, 41), reply = mine(MEERA.toUpperCase(), 30);
  const talk = thread(reply, first, mail(MEERA, TO_ME, 40), mine(MEERA, 29), mail(MEERA, TO_ME, 17), mine(MEERA, 10));
  const before = structuredClone(talk);
  assert.deepEqual(answeredWaits([talk, structuredClone(talk)], ME), [{days: 11}, {days: 7}]);
  assert.deepEqual(talk, before);
});
test('a short reply resets the clock, a copy does not, and waits stay in their original thread', () => {
  const gus = 'gus@friend.example';
  const talk = thread(mail(MEERA, TO_ME, 20), mine(MEERA, 19), mail(MEERA, TO_ME, 12), mail(gus, TO_ME, 10),
    mine(gus, 5, {Cc: MEERA}), mine(MEERA, 3));
  assert.deepEqual(answeredWaits([talk, thread(mail(MEERA, TO_ME, 40)), thread(mine(MEERA, 0))], ME),
    [{days: 5}, {days: 9}]);
});
test('one group reply ends two waits when both people are direct recipients', () => {
  const gus = 'gus@friend.example';
  const talk = thread(mail(MEERA, TO_ME, 20), mail(gus, TO_ME, 10), mine(`${MEERA}, ${gus}`, 5));
  assert.deepEqual(answeredWaits([talk], ME), [{days: 15}, {days: 5}]);
});
test('only qualifying personal messages followed by Sent mail count, for three to 365 days', () => {
  const waits = (days, more = {}, sent = {}, to = TO_ME) =>
    answeredWaits([thread(mail(MEERA, to, days, more), mine(MEERA, 0, sent))], ME);
  for (const days of [3, 365]) assert.deepEqual(waits(days), [{days}]);
  for (const days of [2.9, 366, -3]) assert.deepEqual(waits(days), []);
  for (const more of [{'List-Id': 'list'}, {'Auto-Submitted': 'auto-generated'}, {labels: ['TRASH']}])
    assert.deepEqual(waits(9, more), []);
  for (const labels of [['SENT', 'DRAFT'], ['SENT', 'TRASH'], ['INBOX']]) assert.deepEqual(waits(9, {}, {labels}), []);
  assert.deepEqual(waits(9, {}, {}, 'other@home.example'), []);
  assert.deepEqual(answeredWaits([thread(mail('billing@x.example', TO_ME, 4), mine('billing@x.example', 0))], ME), []);
});

const level = cents => ({cents_off: cents, solo: 's', alone: 'a', refrain_parts: {}});
const songs = {people: Object.fromEntries(['juno', 'cora', 'orpheus', 'zeus'].map((n, i) => [n, {verse: n, verse_times: [], notes: [],
  levels: {0: level(0), 25: level(i % 2 ? -25 : 25), 50: level(i % 2 ? -50 : 50), 90: level(i % 2 ? -90 : 90)}}])),
  seats: {1: ['juno'], 2: ['juno', 'zeus'], 3: ['juno', 'cora', 'zeus'], 4: ['juno', 'cora', 'orpheus', 'zeus']},
  intros: {0: ['a', 'b'], 25: ['c', 'd'], 50: ['e', 'f'], 90: ['g', 'h']}, farewells: {0: 'w', 25: 'x', 50: 'y', 90: 'z'}};
test('days decide how badly they sing, at the same steps as music/pitch.py', () => {
  const at = days => Math.abs(choir([{name: 'A', address: 'a@x.example', days, letters: 1, since: 0}], songs)[0].cents_off);
  assert.deepEqual([3, 6, 7, 29, 30, 89, 90, 365].map(at), [0, 0, 25, 25, 50, 50, 90, 90]);
});
test('two singers as late as each other get different introductions', () => {
  const four = choir([40, 50, 60, 70].map((days, i) => ({name: `P${i}`, address: `${i}@x.example`, days, letters: 1, since: 0})), songs);
  assert.deepEqual(four.map(s => s.verse), ['juno', 'cora', 'orpheus', 'zeus']);
  assert.deepEqual(four.map(s => s.intro), ['e', 'f', 'e', 'f']);
  assert.deepEqual(four.map(s => s.id), ['y5', 'y6', 'y7', 'y8']);  // a letter and a number, or draw.js has no face
});

test('it asks Google only for who and when, and never sends anything', async () => {
  const asked = [];
  globalThis.fetch = async (url, options = {}) => {
    asked.push([String(url), options.method || 'GET']);
    const path = new URL(url).pathname.split('/me/')[1], id = path.split('/')[1];
    const body = path === 'profile' ? {emailAddress: 'Me@Home.example'}
      : path === 'messages' ? {messages: [{id: 's1'}]} : path === 'messages/s1' ? mine('x@y.example', 100)
      : path === 'threads' ? {threads: [{id: 'a'}, {id: 'b'}], nextPageToken: 'more'} : {id, messages: [mail(id === 'a' ? MEERA : 'no-reply@x.example', TO_ME, 41)]};
    return {ok: true, status: 200, json: async () => body};
  };
  const found = await look(() => {}, NOW);
  assert.deepEqual([found.people.map(p => p.name), found.looked, found.more], [['Meera'], 2, true]);
  for (const [url, method] of asked) {
    assert.equal(method, 'GET');
    assert.equal(new URL(url).origin, 'https://gmail.googleapis.com');
    assert.doesNotMatch(url, /snippet|format=(full|raw)|Subject/i);
    if (/(messages|threads)\/\w/.test(url)) assert.match(url, /format=metadata.*fields=/);
  }
});

test('a busy inbox does not bury someone you write to', async () => {
  const gus = id => ({id, messages: [mail('Gus <gus@friend.example>', TO_ME, 60), mine('gus@friend.example', 50), mail('Gus <gus@friend.example>', TO_ME, 48)]});
  const archived = {id: 'old', messages: [mail(MEERA, TO_ME, 41, {labels: []})]};
  const opened = [];
  globalThis.fetch = async url => {
    const path = new URL(url).pathname.split('/me/')[1], id = path.split('/')[1];
    if (path.startsWith('threads/')) opened.push(id);
    const body = path === 'profile' ? {emailAddress: 'me@home.example'}
      : path === 'messages' ? {messages: [{id: 's1'}, {id: 's2'}, {id: 's3'}]}
      : path.startsWith('messages/') ? {...mine('gus@friend.example', 50), id, threadId: id === 's3' ? 'old' : 'talk'}
      : path === 'threads' ? {threads: new URL(url).searchParams.get('pageToken') ? [{id: 'talk'}, {id: 'b'}] : [{id: 'a'}], nextPageToken: 'more'}
      : id === 'talk' ? gus(id) : id === 'old' ? archived : {id, messages: [mail('no-reply@x.example', TO_ME, 0)]};
    return {ok: true, status: 200, json: async () => body};
  };
  const first = await look(() => {}, NOW);
  assert.deepEqual(first.people.map(p => [p.name, p.days]), [['Gus', 48]]);
  assert.equal(first.looked, 2);  // what you archived is done with, so it isn't counted
  assert.deepEqual(first.answeredWaits, [{days: 10}]);
  const further = await look(() => {}, NOW, true);
  assert.equal(further.looked, 3);
  assert.deepEqual(further.answeredWaits, [{days: 10}]);
  assert.equal(opened.filter(id => id === 'talk').length, 1);  // never opened twice
});

test('a failed metadata request cannot turn into an empty inbox or a missed reply', async () => {
  for (const broken of ['messages/s1', 'threads/a']) {
    globalThis.fetch = async url => {
      const path = url.pathname.split('/me/')[1];
      if (path === broken) throw new TypeError('offline');
      const body = {profile: {emailAddress: TO_ME}, messages: {messages: [{id: 's1'}]},
        'messages/s1': mine(MEERA, 1), threads: {threads: [{id: 'a'}]}, 'threads/a': thread(mail(MEERA, TO_ME, 41))};
      return {ok: true, json: async () => body[path]};
    };
    await assert.rejects(look(() => {}, NOW), /couldn't finish/i);
  }
});

test('a reply buried under newer sent mail still counts in the original conversation', async () => {
  const first = mail(MEERA, TO_ME, 41);
  globalThis.fetch = async url => {
    const path = url.pathname.split('/me/')[1];
    const body = {profile: {emailAddress: TO_ME}, messages: {}, threads: {threads: [{id: 'photos'}]},
      'threads/photos': {id: 'photos', messages: [first]}};
    return {ok: true, json: async () => body[path]};
  };
  const [singer] = (await look(() => {}, NOW)).people;
  for (const [reply, expected] of [[mine(MEERA, 1, {labels: ['DRAFT']}), false], [mine('gus@friend.example', 1, {Cc: MEERA}), false],
    [mine(MEERA, 42), false], [mine(MEERA, 1), true]]) {
    globalThis.fetch = async url => {
      const path = url.pathname.split('/me/')[1];
      if (path === 'messages') return {ok: true, json: async () => ({messages: Array.from({length: 10}, (_, i) => ({id: 'new' + i}))})};
      if (path.startsWith('messages/new')) return {ok: true, json: async () => mine('gus@friend.example', 0)};
      assert.equal(path, 'threads/' + singer.thread);
      assert.equal(url.searchParams.get('format'), 'metadata');
      assert.doesNotMatch(String(url), /snippet|Subject/i);
      return {ok: true, json: async () => thread(first, reply)};
    };
    assert.equal(await check(singer), expected);
  }
});

test('a slow conversation cannot cover up a failed search with a progress message', async () => {
  const updates = [];
  globalThis.fetch = async url => {
    const path = url.pathname.split('/me/')[1];
    if (path === 'threads/broken') throw new TypeError('offline');
    if (path === 'threads/slow') await new Promise(done => setTimeout(done, 20));
    const body = {profile: {emailAddress: TO_ME}, messages: {}, threads: {threads: [{id: 'broken'}, {id: 'slow'}]},
      'threads/slow': thread(mail(MEERA, TO_ME, 41))};
    return {ok: true, json: async () => body[path]};
  };
  await assert.rejects(look(() => updates.push('progress'), NOW), /couldn't finish/i);
  updates.push('retry');
  await new Promise(done => setTimeout(done, 40));
  assert.equal(updates.at(-1), 'retry');
});

test('signing back in with a different mailbox cannot answer for the first one', async () => {
  globalThis.fetch = async url => ({ok: true, json: async () => url.pathname.endsWith('/profile') ? {emailAddress: TO_ME} : {}});
  await look(() => {}, NOW);
  const calls = [];
  let account = 'other@home.example';
  globalThis.window = {google: {accounts: {oauth2: {
    hasGrantedAllScopes: () => true,
    initTokenClient: options => ({requestAccessToken: () => options.callback({access_token: 'pretend'})})
  }}}};
  globalThis.fetch = async url => {
    calls.push(url.pathname.split('/me/')[1]);
    return {ok: true, json: async () => ({emailAddress: account})};
  };
  await assert.rejects(signIn(true), /same.*account/i);
  account = TO_ME.toUpperCase();
  await signIn(true);
  assert.deepEqual(calls, ['profile', 'profile']);
});

test('trailing forwards and copies leave the original wait visible until a direct reply', () => {
  const first = mail(MEERA, TO_ME, 41), forward = mine('gus@friend.example', 8);
  const copy = mine('gus@friend.example', 4, {Cc: MEERA});
  assert.equal(who([first, forward]).days, 41);
  assert.equal(who([first, mine(MEERA, 41), forward]).days, 41);
  assert.equal(who([first, forward, copy]).days, 41);
  assert.equal(who([first, mine(MEERA, 12), forward]), null);
  assert.equal(who([first, forward], [mine(MEERA, 2)]), null);
  assert.equal(who([forward, copy]), null);
});
