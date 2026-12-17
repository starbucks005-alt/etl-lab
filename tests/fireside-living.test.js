/* The living room (2026-12-17): Astra and Ted talk by themselves when both are on, a person who speaks up is brought in, "quiet" rests them. */
const test = require('node:test');
const assert = require('node:assert');
const core = require('../netlify/functions/_fireside-core.js');

let r = 0;
const rand = () => 'r' + (r++);
const go = (st, body, now) => core.apply(st, body, now, { rand }).state;
const poll = (st, seat, now, extra) => go(st, Object.assign({ action: 'poll', seat, ears: true, passes: true, living: true }, extra || {}), now);

// real robots check in every 20 seconds between chats
function idle(st, from, to, seats, extra) {
  for (let t = from; t <= to; t += 20000) for (const id of seats || ['astra', 'astrad']) st = poll(st, id, t, extra && extra[id]);
  return st;
}

function bothOn(t0) {
  let st = core.fresh();
  st = poll(st, 'astra', t0); st = poll(st, 'astrad', t0 + 1000);
  return st;
}

test('starts by itself only after both have been on a while, then Astra opens', () => {
  const t0 = 1e12;
  let st = bothOn(t0);
  assert.equal(st.on, false);
  st = idle(st, t0 + 20000, t0 + core.LIVING_SETTLE_MS - 5000);
  assert.equal(st.on, false);
  st = poll(st, 'astrad', t0 + core.LIVING_SETTLE_MS + 2000);
  assert.equal(st.on, true);
  assert.equal(st.living, true);
  assert.equal(st.topic, core.LIVING_TOPICS[0]);
  st = poll(st, 'astra', t0 + core.LIVING_SETTLE_MS + 3000);
  assert.ok(st.cue && st.cue.seat === 'astra' && st.cue.kind === 'open');
  assert.match(st.cue.ask, /At home in the lab/);
  assert.match(st.cue.ask, /Start a conversation with Ted/);
  assert.doesNotMatch(st.cue.ask, /two or three short sentences/);
});

test('never starts when one of them is not free, or with only one on', () => {
  const t0 = 1e12;
  let st = core.fresh();
  st = idle(st, t0, t0 + 10 * 60000, null, { astrad: { living: false } });
  assert.equal(st.on, false);
  let one = core.fresh();
  one = idle(one, t0, t0 + 10 * 60000, ['astra']);
  assert.equal(one.on, false);
  let old = core.fresh();                                   // a robot without the living room sends no flag
  for (let t = t0; t <= t0 + 10 * 60000; t += 20000) { old = go(old, { action: 'poll', seat: 'astra' }, t); old = go(old, { action: 'poll', seat: 'astrad' }, t); }
  assert.equal(old.on, false);
});

function started() {
  const t0 = 1e12;
  let st = idle(bothOn(t0), t0 + 20000, t0 + core.LIVING_SETTLE_MS + 20000);
  let t = t0 + core.LIVING_SETTLE_MS + 21000;
  st = poll(st, 'astra', t); st = poll(st, 'astrad', t);
  return { st, t };
}

function speak(st, t) {
  const c = st.cue;
  st = go(st, { action: 'done', seat: c.seat, cue: c.id, said: c.seat + ' says something about the stars.' }, t);
  return st;
}

test('they take turns, and stop to rest after the set number of turns', () => {
  let { st, t } = started();
  const who = [];
  for (let k = 0; k < 40 && st.on; k++) {
    t += 3000;
    st = poll(st, 'astra', t); st = poll(st, 'astrad', t);
    if (st.window) { t += 5000; st = poll(st, 'astra', t); st = poll(st, 'astrad', t); continue; }
    if (st.cue) { who.push(st.cue.seat); st = speak(st, t); }
  }
  assert.equal(st.on, false);
  assert.equal(who.length, core.LIVING_RUN);
  for (let i = 1; i < who.length; i++) assert.notEqual(who[i], who[i - 1]);
  // resting: no new start until the rest is over, then the next topic, opened by Ted
  st = idle(st, t + 20000, t + core.LIVING_REST_MS - 20000);
  assert.equal(st.on, false);
  st = idle(st, t + core.LIVING_REST_MS, t + core.LIVING_REST_MS + 20000);
  assert.equal(st.on, true);
  assert.equal(st.topic, core.LIVING_TOPICS[1]);
  assert.equal(st.order[0], 'astrad');
});

function toWindow(st, t) {
  st = speak(st, t);
  st = poll(st, 'astra', t + 2000); st = poll(st, 'astrad', t + 2000);
  assert.ok(st.window, 'a listening pause after a turn');
  return st;
}

test('a person who speaks up is answered first, and the first time the robot says they are being rude', () => {
  let { st, t } = started();
  st = toWindow(st, t + 1000);
  const w = st.window;
  st = go(st, { action: 'heard', seat: w.seat, window: w.id, said: 'What was the best part of the trip?' }, t + 5000);
  assert.ok(st.cue && st.cue.kind === 'person' && st.cue.seat === w.seat);
  assert.match(st.cue.ask, /we're being rude/);
  assert.match(st.cue.ask, /What was the best part of the trip/);
  const before = st.run;
  st = go(st, { action: 'done', seat: st.cue.seat, cue: st.cue.id, said: 'Oh! Hello there.' }, t + 9000);
  assert.equal(st.run, before);                              // answering a person does not use up their turns
  st = poll(st, 'astra', t + 11000); st = poll(st, 'astrad', t + 11000);
  st = go(st, { action: 'heard', seat: st.window.seat, window: st.window.id, said: 'I am Paul, hi Ted' }, t + 13000);
  assert.equal(st.cue.seat, 'astrad');                       // named, so Ted answers
  assert.doesNotMatch(st.cue.ask, /being rude/);             // only the first time
  assert.match(st.cue.ask, /Someone in the room has joined/);
});

test('"quiet" ends it and they rest for a long while', () => {
  let { st, t } = started();
  st = toWindow(st, t + 1000);
  st = go(st, { action: 'heard', seat: st.window.seat, window: st.window.id, said: 'Okay you two, quiet please' }, t + 5000);
  assert.equal(st.on, false);
  st = idle(st, t + 20000, t + core.LIVING_QUIET_MS - 20000);
  assert.equal(st.on, false);
  st = idle(st, t + core.LIVING_QUIET_MS, t + core.LIVING_QUIET_MS + 20000);
  assert.equal(st.on, true);
});

test('it stops when one of them is switched off', () => {
  let { st, t } = started();
  st = speak(st, t + 1000);
  for (let k = 1; k <= 30; k++) st = poll(st, 'astra', t + 1000 + k * 1000);
  assert.equal(st.on, false);
});

test('a host can start a real fireside chat over the living room, without its code', () => {
  let { st, t } = started();
  const r2 = core.apply(st, { action: 'start', order: ['astra', 'astrad', 'alice'], topic: 'AI' }, t + 1000, { rand, codeHash: 'h' });
  assert.ok(!r2.error);
  assert.equal(r2.state.living, false);
  assert.equal(r2.state.code, 'h');
});
