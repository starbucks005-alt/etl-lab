/* A head board's words are never lost, and a robot with no words never keeps the floor (2026-11-28). Run: node tests/fireside-lost-words.test.js */
const assert = require('assert');
const core = require('../netlify/functions/_fireside-core.js');

let now = 1000000, st = null, n = 0;
const step = (body, ms = 0) => { now += ms; const r = core.apply(st, body, now, { isHost: true, codeHash: 'h', rand: () => 'r' + (n++) }); st = r.state; return r; };
const poll = (seat, ms) => step({ action: 'poll', seat }, ms);
const both = (ms = 2000) => { poll('astrad', ms); poll('astro'); };
function begin(max) {
  st = null;
  poll('astrad'); poll('astro');
  step({ action: 'start', order: ['astrad', 'astro'], run_max: max || 12 });
  both();
}
const finish = (said) => step({ action: 'done', seat: st.cue.seat, cue: st.cue.id, said }, 500);

// the words sent at the start of a turn are used when "finished" arrives empty
begin();
assert.strictEqual(st.cue.seat, 'astrad');
finish('Hi Teddy.'); both();
assert.strictEqual(st.cue.seat, 'astro');
step({ action: 'speaking', seat: 'astro', cue: st.cue.id, said: 'Hi Daddy!' });
finish(''); both();
assert.deepStrictEqual(st.lines.map(l => l.text), ['Hi Teddy.', 'Hi Daddy!']);
assert.strictEqual(st.cue.seat, 'astrad');

// a turn with no words at all goes to the other one, even though that one spoke last
begin();
finish('Hi Teddy.'); both();
assert.strictEqual(st.cue.seat, 'astro');
finish(''); both();
assert.strictEqual(st.cue.seat, 'astrad', 'never the same one again at once');
finish('Still with me?'); both();
assert.strictEqual(st.cue.seat, 'astro');

// an empty opening passes too
begin();
finish(''); both();
assert.strictEqual(st.cue.seat, 'astro');

// empty turns count toward the limit, so it always stops
begin(4);
for (let i = 0; i < 10 && st.cue; i++) { finish(''); both(); }
assert.strictEqual(st.paused, true);
assert.strictEqual(st.run, 4);

// a head playing a long line cannot check in, and is not treated as gone; after too long the floor still moves
begin();
finish('Hi Teddy.'); both();
step({ action: 'speaking', seat: 'astro', cue: st.cue.id, said: 'A very long story.' });
const long = st.cue.id;
poll('astrad', 20000);
assert.strictEqual(st.cue.id, long, 'not cut off');
poll('astrad', core.CUE_MAX_MS);
assert.ok(!st.cue || st.cue.id !== long);
console.log('fireside lost words: ok');
