/* The host asks out loud, and one robot may add to an answer (2026-11-30). Run: node tests/fireside-outloud.test.js */
const assert = require('assert');
const core = require('../netlify/functions/_fireside-core.js');

let now = 1000000, st = null, n = 0;
const step = (body, ms = 0) => { now += ms; const r = core.apply(st, body, now, { isHost: true, codeHash: 'h', rand: () => 'r' + (n++) }); st = r.state; return r; };
const ALL = ['guardianf', 'astrad', 'alice', 'astro', 'astri'];
const NAMES = { guardianf: 'Guardian', astrad: 'Ted', alice: 'ALICE', astro: 'Astro', astri: 'Astri' };
const hears = ['astrad', 'alice'];
let passes = new Set(ALL);
const all = (ms = 2000) => { now += ms; for (const id of ALL) step({ action: 'poll', seat: id, name: NAMES[id], ears: hears.includes(id), passes: passes.has(id) }); };
function begin(followups = true) { st = null; all(); step({ action: 'start', order: ALL, outloud: true, followups, ear: 'astrad' }); all(); }
const ask = (said) => { step({ action: 'hearing', seat: 'astrad', window: st.window.id }); step({ action: 'heard', seat: 'astrad', window: st.window.id, said }, 500); all(); };
const finish = (said) => { step({ action: 'done', seat: st.cue.seat, cue: st.cue.id, said }, 500); all(); };

begin();
assert.strictEqual(st.auto, false, 'they do not chat among themselves');
assert.strictEqual(st.window.seat, 'astrad', 'listening from the start, before anything has been said');
assert.strictEqual(st.cue, null);
// a quiet window is followed by another, for as long as it takes
const first = st.window.id;
for (let i = 0; i < 20; i++) all(core.LISTEN_MS / 8);
assert.ok(st.window && st.window.id !== first);

// who a sentence is for
for (const [said, to] of [
  ['Ted, what would you do in a home?', 'astrad'], ['Ted what about a business', 'astrad'], ['Okay, Guardian, can you be wrong?', 'guardianf'],
  ['Guardian can you be wrong', 'guardianf'], ['Thank you. Alice, how do you know whom to trust?', 'alice'], ['What is your favorite color, Astri?', 'astri'],
  ['Teddy, what animal do you like?', 'astro'], ['Teddy and Astri, do you like games?', 'astro,astri'],
  ["Ted's favorite thing is questions.", ''], ['Ted is going to tell you about that.', ''], ['This is Guardian and she keeps watch.', ''], ['Where did you park?', ''],
]) assert.strictEqual(core.addressed(st, said).join(','), to, said);

// the question goes to the one named; then one other (never a twin) may add; then the host has the floor again
ask('Ted, what would you do in a home?');
assert.strictEqual(st.cue.seat, 'astrad');
assert.ok(st.cue.ask.includes('The host says to you out loud') && !st.cue.ask.includes('Oroszi is the host'));
finish('Be good company.');
assert.strictEqual(st.cue.kind, 'followup');
assert.ok(['guardianf', 'alice'].includes(st.cue.seat), st.cue.seat);
assert.ok(st.cue.ask.includes('Excuse me, Ted, I would like to add') && st.cue.ask.includes('PASS'));
const one = st.cue.seat;
finish('Excuse me, Ted, I would like to add something.');
assert.strictEqual(st.cue, null, 'only one addition');
assert.ok(st.window);
assert.strictEqual(st.lines.length, 2);

// they take it in turns, and a silent pass leaves nothing behind
ask('Ted, will robots take jobs?'); finish('I hope to be an extra hand.');
assert.strictEqual(st.cue.kind, 'followup');
assert.notStrictEqual(st.cue.seat, one);
finish('');
assert.ok(st.window && !st.cue);
assert.strictEqual(st.lines.length, 3);
assert.ok(!/nothing to say/.test(st.why));

// two named: both answer, then one addition from somebody else of the same group, or none
ask('Guardian and Ted, what about trust?');
assert.strictEqual(st.cue.seat, 'guardianf'); finish('Check it.');
assert.strictEqual(st.cue.seat, 'astrad'); finish('Agreed.');
assert.strictEqual(st.cue.seat, 'alice'); assert.strictEqual(st.cue.kind, 'followup'); finish('');

// a twin is added to only by the other twin
ask('Astri, do you want to play?'); finish('Yes!');
assert.strictEqual(st.cue.seat, 'astro'); finish('');

// one that cannot stay silent is never offered the floor
passes = new Set(['astrad']);
begin(); ask('Ted, hello?'); finish('Hello.');
assert.strictEqual(st.cue, null);
passes = new Set(ALL);

// switched off: no additions
begin(false); ask('Ted, hello?'); finish('Hello.');
assert.strictEqual(st.cue, null);

// the chosen listener goes away: the next one that can hear takes over
begin(false); ask('Ted, hello?'); finish('Hello.');
assert.strictEqual(st.window.seat, 'astrad');
now += 20000; for (const id of ALL.filter(x => x !== 'astrad')) step({ action: 'poll', seat: id, ears: hears.includes(id), passes: true });
step({ action: 'poll', seat: 'alice', ears: true, passes: true }, 500);
assert.strictEqual(st.window.seat, 'alice');

// stop for the host, and go on again
begin(); step({ action: 'hold' }); all(); assert.strictEqual(st.window, null);
step({ action: 'resume' }); all(); assert.ok(st.window);
// permission to ask the audience: once, after a few answers, and the host answers out loud
begin(false); step({ action: 'set', curious: true }); all();
for (let i = 0; i < core.ASK_AFTER; i++) { assert.ok(st.window, 'listening ' + i); ask('Ted, question?'); finish('An answer.'); }
assert.strictEqual(st.cue.kind, 'leave'); assert.strictEqual(st.cue.seat, 'astrad');
assert.ok(st.cue.ask.includes('may we ask the audience a question'));
finish('Excuse me, may we ask the audience a question?');
assert.ok(st.window && !st.cue);
for (const [said, to] of [['Yes, Ted, go ahead.', 'astrad'], ['Go ahead, Ted.', 'astrad'], ['Not yet, Ted.', 'astrad'], ['Sure, Ted.', 'astrad'], ['Yes.', '']]) assert.strictEqual(core.addressed(st, said).join(','), to, said);
step({ action: 'set', followups: true }); all();
ask('Yes, Ted, go ahead.');
assert.ok(st.cue.ask.includes('inviting you to ask the audience'));
finish('What does it feel like to be nervous?');
assert.ok(st.window && !st.cue, 'nobody adds to a question meant for the audience, and permission is not asked twice');
ask('Ted, they say it is like butterflies.'); finish('Butterflies. I like that.');
assert.strictEqual(st.cue.kind, 'followup'); finish('');
for (let i = 0; i < 4; i++) { ask('Ted, question?'); finish('An answer.'); if (st.cue) finish(''); assert.ok(st.window); }
// not ticked: never asked
begin(false);
for (let i = 0; i < 5; i++) { ask('Ted, question?'); finish('An answer.'); assert.strictEqual(st.cue, null); }
console.log('fireside out loud: all passed');
