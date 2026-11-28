/* A visitor asks out loud in the pause between turns (2026-11-28). Run: node tests/fireside-visitors.test.js */
const assert = require('assert');
const core = require('../netlify/functions/_fireside-core.js');

let now = 1000000, st = null, n = 0, last = null;
const step = (body, ms = 0) => { now += ms; const r = core.apply(st, body, now, { isHost: true, codeHash: 'h', rand: () => 'r' + (n++) }); st = r.state; last = r.reply; return r; };
const both = (ms = 2000) => { step({ action: 'poll', seat: 'astro' }, ms); step({ action: 'poll', seat: 'astrad', ears: true }); };
function begin(visitors) {
  st = null; both();
  step({ action: 'start', order: ['astrad', 'astro'], visitors });
  both();
}
const finish = (said) => step({ action: 'done', seat: st.cue.seat, cue: st.cue.id, said }, 500);

// switched off: no pause, nothing heard
begin(false);
finish('Hi Teddy.'); both();
assert.strictEqual(st.window, null);
assert.strictEqual(st.cue.seat, 'astro');

// switched on: after a turn the robot that can hear is asked to listen, and nobody has the floor
begin(true);
assert.strictEqual(st.cue.seat, 'astrad', 'no pause before anything has been said');
finish('Hi Teddy.'); both();
assert.strictEqual(st.cue, null);
assert.strictEqual(st.window.seat, 'astrad', 'the head board cannot hear, so Ted does');
assert.strictEqual(core.robotView(st, 'astrad', now).listen.id, st.window.id);
assert.strictEqual(core.robotView(st, 'astro', now).listen, null);

// only the one asked to listen can report, and only for that pause
const w = st.window.id;
step({ action: 'heard', seat: 'astro', window: w, said: 'Ted, hello?' });
step({ action: 'heard', seat: 'astrad', window: 'old', said: 'Ted, hello?' });
assert.strictEqual(st.queue.length, 0);
assert.strictEqual(st.window.id, w);

// a question naming the other robot goes to that robot
step({ action: 'hearing', seat: 'astrad', window: w });
step({ action: 'poll', seat: 'astro' }, core.WINDOW_MS + 2000);
assert.strictEqual(st.window.id, w, 'somebody is talking, so the pause is held');
both(0);
step({ action: 'heard', seat: 'astrad', window: w, said: 'Teddy, do you like your shirt?' });
assert.strictEqual(st.window, null);
both();
assert.strictEqual(st.cue.seat, 'astro');
assert.strictEqual(st.cue.kind, 'guest');
assert.ok(st.cue.ask.includes('Someone in the audience asks you: "Teddy, do you like your shirt?"'));

// "Ted" is not found inside "Teddy"
finish('Yes!'); both();
step({ action: 'heard', seat: 'astrad', window: st.window.id, said: 'Ted, how old is he?' });
both();
assert.strictEqual(st.cue.seat, 'astrad');

// talk with no name in it is left alone, and the chat goes on
finish('Three.'); both();
step({ action: 'heard', seat: 'astrad', window: st.window.id, said: 'where did you park' });
assert.strictEqual(st.queue.length, 0);
both();
assert.strictEqual(st.cue.seat, 'astro');
assert.strictEqual(st.cue.kind, 'turn');

// silence: the pause runs out once, then the next one speaks
finish('Okay.'); both();
const quiet = st.window.id;
both(core.WINDOW_MS);
assert.strictEqual(st.window, null);
assert.strictEqual(st.cue.seat, 'astrad');
assert.ok(quiet);

// the host can switch it off during the chat
step({ action: 'set', visitors: false });
finish('Bye.'); both();
assert.strictEqual(st.window, null);
assert.ok(st.cue);

// nobody on stage can hear: no pause
st = null;
step({ action: 'poll', seat: 'astro' }); step({ action: 'poll', seat: 'astri' });
step({ action: 'start', order: ['astro', 'astri'], visitors: true });
step({ action: 'poll', seat: 'astro' }, 2000); step({ action: 'poll', seat: 'astri' });
finish('Hi.');
step({ action: 'poll', seat: 'astro' }, 2000); step({ action: 'poll', seat: 'astri' });
assert.strictEqual(st.window, null);
assert.ok(st.cue);
console.log('fireside visitors: ok');
