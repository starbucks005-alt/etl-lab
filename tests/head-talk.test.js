/* head-talk: a robot head's spoken turn. Run: node tests/head-talk.test.js. Nothing real is heard, said or spent: every service is a stand-in. */
const assert = require('assert');
const { noPrivateNames } = require('./_private-names.js');
const { handler, _test } = require('../netlify/functions/head-talk.js');
const gc = require('../netlify/functions/_gc-config.js');

(async () => {
  const KEY = 'head-test-key-123';
  const cfg = async () => ({ sun_key_hash: gc.hash(KEY) });
  const mem = () => { const m = new Map(); return { get: async (k) => (m.has(k) ? m.get(k) : null), set: async (k, v) => { m.set(k, v); }, setJSON: async (k, v) => { m.set(k, JSON.parse(JSON.stringify(v))); }, _m: m }; };
  const audio = (n) => Buffer.alloc(n, 1).toString('base64');
  const ev = (key, bytes, robot) => ({ httpMethod: 'POST', headers: key ? { 'x-sun-key': key } : {}, queryStringParameters: { robot: robot || 'astri' }, body: audio(bytes), isBase64Encoded: true });

  // Astri's voice and words come from the files her Pi uses
  assert.strictEqual(_test.voiceFor('astri'), 'azure:en-US-AnaNeural', 'Astri speaks in Ana, from robots.json');
  const real = require('../al-panel/pi/personalities.json');
  const sys = _test.systemPrompt(real.astri);
  assert.ok(sys.startsWith(real.astri.prompt), 'her own written prompt, word for word, comes first');
  assert.ok(/say no/.test(sys) && /I don't know that one/.test(sys), 'she says she is not a person, and never makes a fact up');
  assert.ok(/young child/.test(sys));
  assert.ok(!/[\u2014\u2011]/.test(sys) && !/plainly/i.test(sys) && !/rather not make something up/i.test(sys));
  // who is home with them is in their notes; nothing else about him is
  assert.ok(!/David/.test(sys.replace('with Dr. O and Dr. David.', '')));

  const store = mem();
  let t = new Date('2026-11-21T15:00:00Z');
  const spoken = [];
  const base = () => ({ env: {}, loadCfg: cfg, store, saved: {}, now: () => t,
    listen: async () => 'hi astri do you like dolls', ask: async (s, msgs) => { base.sys = s; base.msgs = msgs; return 'Yes! I love dolls. Do you?'; },
    speak: async (text, voice) => { spoken.push([text, voice]); return Buffer.from([5, 6, 7, 8]); } });

  // closed without the code, refused with a wrong one, nothing but POST, nobody unknown
  assert.strictEqual((await handler(ev(KEY, 20000), Object.assign(base(), { loadCfg: async () => ({}) }))).statusCode, 503);
  assert.strictEqual((await handler(ev('nope', 20000), base())).statusCode, 401);
  assert.strictEqual((await handler(Object.assign(ev(KEY, 20000), { httpMethod: 'GET' }), base())).statusCode, 405);
  assert.strictEqual((await handler(ev(KEY, 20000, 'nobody'), base())).statusCode, 404);
  assert.strictEqual((await handler(ev(KEY, 100), base())).statusCode, 400);
  assert.strictEqual((await handler(ev(KEY, 660000), base())).statusCode, 413);
  assert.strictEqual(spoken.length, 0, 'nothing spent before a real turn');

  // a whole turn: heard, answered in her voice, words in the headers, counted
  const r = await handler(ev(KEY, 20000), base());
  assert.strictEqual(r.statusCode, 200);
  assert.deepStrictEqual([...Buffer.from(r.body, 'base64')], [3, 3, 4, 4], 'her voice, at the twins\' half strength');
  assert.strictEqual(decodeURIComponent(r.headers['X-Heard']), 'hi astri do you like dolls');
  assert.strictEqual(decodeURIComponent(r.headers['X-Said']), 'Yes! I love dolls. Do you?');
  assert.strictEqual(spoken[0][1], 'azure:en-US-AnaNeural');
  assert.ok(base.sys.startsWith(real.astri.prompt));
  assert.strictEqual(store._m.get('astri-day-2026-11-21'), 1);

  // the next sentence soon after carries the last turn along
  t = new Date('2026-11-21T15:00:30Z');
  await handler(ev(KEY, 20000), base());
  assert.strictEqual(base.msgs.length, 3);
  // two quiet minutes later, the next person starts fresh
  t = new Date('2026-11-21T15:03:00Z');
  await handler(ev(KEY, 20000), base());
  assert.strictEqual(base.msgs.length, 1, 'a new person does not inherit the last one\'s conversation');

  // nothing heard: quiet, nothing said, nothing counted
  const before = store._m.get('astri-day-2026-11-21');
  const q = await handler(ev(KEY, 20000), Object.assign(base(), { listen: async () => ' . ' }));
  assert.strictEqual(q.statusCode, 204);
  assert.strictEqual(q.headers['X-Why'], 'didnt_hear');
  assert.strictEqual(store._m.get('astri-day-2026-11-21'), before);

  // the day's turns used up: quiet, and the services are not called
  let listened = false;
  const full = await handler(ev(KEY, 20000), Object.assign(base(), { dailyTurns: before, listen: async () => { listened = true; return 'hi'; } }));
  assert.strictEqual(full.statusCode, 204);
  assert.strictEqual(full.headers['X-Why'], 'day_used');
  assert.strictEqual(listened, false);

  // a failed step is reported, not counted
  const bad = await handler(ev(KEY, 20000), Object.assign(base(), { ask: async () => { throw new Error('down'); } }));
  assert.strictEqual(bad.statusCode, 502);
  assert.strictEqual(store._m.get('astri-day-2026-11-21'), before);

  // the fireside chat: the director gives her a turn, the website answers in her voice, and the board says when she has finished
  const calls = [];
  let dirState = { on: false };
  const director = async (b) => { calls.push(b); if (b.action === 'poll') return dirState; return { on: true }; };
  const fsEv = (step, cue) => ({ httpMethod: 'POST', headers: { 'x-sun-key': KEY }, queryStringParameters: Object.assign({ robot: 'astri', fireside: step }, cue ? { cue } : {}), body: '' });
  const fsBase = () => Object.assign(base(), { director, store: mem() });
  let w = await handler(fsEv('poll'), fsBase());
  assert.strictEqual(w.statusCode, 204); assert.strictEqual(w.headers['X-On'], '0'); assert.strictEqual(w.headers['X-Every'], '20');
  assert.deepStrictEqual([calls[0].seat, calls[0].name, calls[0].room], ['astri', 'Astri', 'etl-fireside'], 'she joins under her own seat');
  dirState = { on: true, every: 1, cue: null };
  w = await handler(fsEv('poll'), fsBase());
  assert.strictEqual(w.headers['X-On'], '1'); assert.strictEqual(w.headers['X-Every'], '1');
  dirState = { on: true, every: 1, cue: { id: 'c7-x', ask: '[Fireside chat] It is your turn.' } };
  const s2 = fsBase();
  const turn = await handler(fsEv('poll'), s2);
  assert.strictEqual(turn.statusCode, 200);
  assert.strictEqual(turn.headers['X-Cue'], 'c7-x');
  assert.strictEqual(decodeURIComponent(turn.headers['X-Said']), 'Yes! I love dolls. Do you?');
  assert.strictEqual(base.msgs[0].text, '[Fireside chat] It is your turn.', 'she answers the words the director handed her');
  assert.ok(calls.some((c) => c.action === 'speaking' && c.cue === 'c7-x' && c.said === 'Yes! I love dolls. Do you?'), 'her words go with the start of her turn');
  const again = await handler(fsEv('poll'), s2);
  assert.strictEqual(again.statusCode, 204, 'a turn already answered is not answered twice');
  await handler(fsEv('done', 'c7-x'), s2);
  const done = calls.filter((c) => c.action === 'done').pop();
  assert.deepStrictEqual([done.cue, done.said, done.seat], ['c7-x', 'Yes! I love dolls. Do you?', 'astri'], 'the director is told what she said');
  // if her answer fails, the floor moves on at once
  const s3 = Object.assign(fsBase(), { ask: async () => { throw new Error('down'); } });
  dirState = { on: true, every: 1, cue: { id: 'c8-y', ask: 'x' } };
  assert.strictEqual((await handler(fsEv('poll'), s3)).statusCode, 204);
  assert.ok(calls.some((c) => c.action === 'done' && c.cue === 'c8-y' && c.said === ''));
  // every robot has a seat
  for (const r of require('../al-panel/robots.json').robots) assert.ok(_test.SEATS[r.id], 'a seat for ' + r.id);

  // Astro's new voice (Dr. O, 2026-12-04) is not lowered; the old one was. The setting still works when a robot has one.
  assert.strictEqual(_test.pitchFor('astro'), 0);
  assert.strictEqual(_test.pitchFor('x', [{ id: 'x', head: { pitch_down: 15 } }]), 15);
  assert.strictEqual(_test.voiceFor('astro'), 'DCpsQSfIhPoxBuax9yTK');
  assert.strictEqual(_test.pitchFor('astri'), 0);
  const tone = Buffer.alloc(2000); for (let i = 0; i < 1000; i++) tone.writeInt16LE(Math.round(8000 * Math.sin(i / 5)), i * 2);
  const low = _test.lower(tone, 6);
  assert.ok(low.length > tone.length && low.length < tone.length * 1.08, 'played slower, so lower');
  assert.strictEqual(_test.lower(tone, 0), tone);

  // the hair bow is not a bough (Dr. O, 2026-11-29)
  assert.strictEqual(_test.sayable('My bow is pink. Two bows! Bow.'), 'My beau is pink. Two beaus! Beau.');
  assert.strictEqual(_test.sayable('A rainbow, my elbow, a bowl and a bow-wow.'), 'A rainbow, my elbow, a bowl and a bow-wow.');

  // the Pi's rules, word for word (Dr. O, 2026-11-20: stop saying "I'm not x, I'm y")
  const py = require('fs').readFileSync(require('path').join(__dirname, '../al-panel/pi/al_panel_server.py'), 'utf8');
  const { execFileSync } = require('child_process');
  const fromPi = JSON.parse(execFileSync('python3', ['-c', 'import re,ast,json,sys\nsrc=sys.stdin.read()\nout={}\nfor k in ("NAME_NOTE","HOT_QUESTIONS","NAME_RULE"):\n  m=re.search(r"^"+k+r" = (\\(.*?\\)|\\"(?:[^\\"\\\\]|\\\\.)*\\")\\s*(#.*)?$",src,re.S|re.M)\n  out[k]=ast.literal_eval(m.group(1))\nprint(json.dumps(out))'], { input: py }).toString());
  assert.deepStrictEqual(_test.PI_RULES, fromPi, 'the head carries the same name and credit rules as every Pi');
  const sysA = _test.systemPrompt(real.astro);
  assert.ok(sysA.endsWith(fromPi.NAME_RULE), 'never correcting a name is the last instruction, as on the Pi');
  assert.ok(/Dr\. O built you/.test(sysA), 'Dr. O built them, and nobody else');
  // said to someone else by name: this head stays quiet
  assert.deepStrictEqual(_test.addressedTo('Astri?'), ['astri']);
  assert.deepStrictEqual(_test.addressedTo('Hey Astri.'), ['astri']);
  assert.deepStrictEqual(_test.addressedTo('Astri, do you like dolls?'), ['astri']);
  assert.deepStrictEqual(_test.addressedTo('do you like your sister Astri'), [], 'a name in the middle is who it is about');
  const seatsOn = (ids) => async (b) => (b.action === 'state' ? { seats: ids.map((id) => ({ id, alive: true })) } : { on: false });
  const notThere = await handler(ev(KEY, 20000, 'astri'), Object.assign(base(), { store: mem(), director: seatsOn(['astri', 'astro']), listen: async () => 'Astra, do you like dolls?' }));
  assert.strictEqual(notThere.statusCode, 200, 'speech to text wrote Astra; Astra is not switched on, so Astri answers');
  const toHer = await handler(ev(KEY, 20000, 'astro'), Object.assign(base(), { store: mem(), director: seatsOn(['astri', 'astro']), listen: async () => 'Astri?' }));
  assert.strictEqual(toHer.statusCode, 204);
  assert.strictEqual(toHer.headers['X-Why'], 'for_someone_else');
  const toHim = await handler(ev(KEY, 20000, 'astro'), Object.assign(base(), { store: mem(), director: seatsOn(['astri', 'astro']), listen: async () => 'Teddy, do you want to play?' }));
  assert.strictEqual(toHim.statusCode, 200, 'his own name, he answers');

  // the twins know when it is the other twin talking (Dr. O, 2026-11-20: "they do not know they are talking to their twin")
  const shared = mem();
  t = new Date('2026-11-21T16:00:00Z');
  const twin = (robot, heardText, reply) => handler(ev(KEY, 20000, robot), Object.assign(base(), { store: shared, director: seatsOn([]), listen: async () => heardText, ask: async (s, msgs) => { base.msgs = msgs; return reply; } }));
  await twin('astri', 'hi astri', 'Hi! Teddy, do you wanna have a tea party with me?');
  t = new Date('2026-11-21T16:00:08Z');
  const fromSis = await twin('astro', 'do you wanna have a tea party with me', 'Yes Astri! Can TB come too?');
  assert.strictEqual(fromSis.statusCode, 200);
  assert.ok(/^\[Astri is right beside you/.test(base.msgs[base.msgs.length - 1].text), 'Astro is told it was Astri talking to him');
  t = new Date('2026-11-21T16:00:14Z');
  const echo = await twin('astro', 'yes astri can tb come too', 'should not be said');
  assert.strictEqual(echo.statusCode, 204);
  assert.strictEqual(echo.headers['X-Why'], 'own_voice', 'his own voice coming back is not answered');
  t = new Date('2026-11-21T16:01:30Z');
  await twin('astri', 'can tb come too', 'Of course!');
  assert.ok(!/is right beside you/.test(base.msgs[base.msgs.length - 1].text), 'after a minute it is not taken to be Astro any more');

  // the website's quick storage may still show old words; the database has the new ones (Dr. O, 2026-11-30: "never realize they are talking to each other")
  const lag = mem(), db = {};
  const saidStore = { all: async () => JSON.parse(JSON.stringify(db)), set: async (r, v) => { db[r] = v; } };
  const stale = { get: async (k) => (/-said$/.test(k) ? null : lag.get(k)), set: lag.set, setJSON: lag.setJSON };
  const pair = (robot, heardText, reply) => handler(ev(KEY, 20000, robot), Object.assign(base(), { store: stale, saidStore, director: seatsOn([]), listen: async () => heardText, ask: async (s, msgs) => { base.msgs = msgs; return reply; } }));
  t = new Date('2026-11-21T17:00:00Z');
  await pair('astro', 'hi there', "Yay! I found you! Now you come find me and TB. One, two, three!");
  t = new Date('2026-11-21T17:00:40Z');
  await pair('astri', 'now you come find me and BB one two three', "Okay! Where are you?\n\n*hides again*\n\nPeekaboo!");
  const told = base.msgs[base.msgs.length - 1].text;
  assert.ok(/^\[Astro is right beside you/.test(told), 'Astri is told it was Astro');
  assert.ok(told.endsWith('Now you come find me and TB. One, two, three!'), 'and is handed the words he really said');
  assert.ok(!/hides again|\*/.test(db.astri.text), 'a stage direction is not spoken');
  t = new Date('2026-11-21T17:00:50Z');
  await pair('astro', 'okay where are you peek-a-boo', 'There you are!');
  assert.ok(/^\[Astri is right beside you/.test(base.msgs[base.msgs.length - 1].text), 'peek-a-boo and peekaboo are the same word');
  assert.strictEqual(_test.fixHeard('Can BB come too? I love PB.', 'astri'), 'Can TB come too? I love TB.');
  assert.strictEqual(_test.fixHeard('A PB and J sandwich', 'astro'), 'A PB and J sandwich');
  assert.strictEqual(_test.fixHeard('BB', 'astrad'), 'BB');
  assert.strictEqual(_test.scrubNames('I *love* it!'), 'I love it!');

  // never correcting a name (Dr. O, 2026-11-20 night: Astro said "I'm not Alexa, I'm ...")
  assert.strictEqual(_test.scrubNames("I'm not Alexa, I'm Astro! Do you want to play I Spy?"), 'Do you want to play I Spy?');
  assert.strictEqual(_test.scrubNames("My name isn't Teddy. Wanna play?"), 'Wanna play?');
  assert.strictEqual(_test.scrubNames("I'm not sure! Let's read a book."), "I'm not sure! Let's read a book.", 'ordinary sentences stay');
  for (const bad of ['I am Guardian, not Astris.', 'I am Astri, not Astra.', 'I\u2019m Teddy, not Astro!', "It's Astri, not Astra.", "Not Astra, I'm Astri!", 'I am not astra.']) {
    assert.strictEqual(_test.scrubNames(bad + ' Want to play?'), 'Want to play?', bad);
  }
  assert.strictEqual(_test.scrubNames("I'm Astri. Not Astra. Hi!"), "I'm Astri. Hi!");
  for (const ok of ["I'm Astro and I'm not sleepy.", 'I am not a real person.']) assert.strictEqual(_test.scrubNames(ok), ok);
  const alexa = await handler(ev(KEY, 20000, 'astro'), Object.assign(base(), { store: mem(), director: async () => ({ seats: [] }), listen: async () => 'Alexa, what time is it' }));
  assert.strictEqual(alexa.statusCode, 204);
  assert.strictEqual(alexa.headers['X-Why'], 'for_someone_else', 'words for a voice assistant are left for it');
  const scrubbed = await handler(ev(KEY, 20000, 'astro'), Object.assign(base(), { store: mem(), director: async () => ({ seats: [] }), listen: async () => 'hi there', ask: async () => "I'm not Alexa, I'm Astro! Wanna play?" }));
  assert.strictEqual(decodeURIComponent(scrubbed.headers['X-Said']), 'Wanna play?', 'the correction is taken out before it is spoken');

  // the tablet game: each twin's lines in their own voice, kept; and each board's address shared
  const gstore = mem();
  const lineEv = (robot, line) => ({ httpMethod: 'POST', headers: { 'x-sun-key': KEY }, queryStringParameters: { robot, line }, body: '' });
  let made = 0;
  const gBase = () => Object.assign(base(), { store: gstore, speak: async (text, voice) => { made++; base.lastVoice = voice; return Buffer.from([1, 0, 2, 0]); } });
  const real2 = require('../al-panel/twins-lines.json');
  const l1 = await handler(lineEv('astri', 'start'), gBase());
  assert.strictEqual(l1.statusCode, 200);
  assert.strictEqual(decodeURIComponent(l1.headers['X-Said']), real2.twins.astri.lines.start, 'her own line from twins-lines.json');
  assert.strictEqual(base.lastVoice, 'azure:en-US-AnaNeural');
  await handler(lineEv('astri', 'start'), gBase());
  assert.strictEqual(made, 1, 'a line is made once, then kept');
  assert.strictEqual((await handler(lineEv('astri', 'nonsense'), gBase())).statusCode, 404, 'only lines in the file');
  const pev = (robot, ip) => ({ httpMethod: 'POST', headers: { 'x-sun-key': KEY }, queryStringParameters: { robot, fireside: 'poll', ip }, body: '' });
  await handler(pev('astro', '192.168.0.17'), Object.assign(gBase(), { director: async () => ({ on: false }) }));
  await handler(pev('astri', 'not-an-ip'), Object.assign(gBase(), { director: async () => ({ on: false }) }));
  const pr = await handler({ httpMethod: 'POST', headers: { 'x-sun-key': KEY }, queryStringParameters: { robot: 'astri', peers: '1' }, body: '' }, gBase());
  assert.deepStrictEqual(JSON.parse(pr.body), { astro: 'http://192.168.0.17:8000', astri: '' });

  // voice commands (Dr. O, 2026-11-22): the name, then louder or quieter, nap time and wake up
  assert.strictEqual(_test.voiceCommand('Teddy, louder', 'astro'), 'volume_up');
  assert.strictEqual(_test.voiceCommand('teddy can you be quieter please', 'astro'), 'volume_down');
  assert.strictEqual(_test.voiceCommand('Astri, nap time', 'astri'), 'sleep');
  assert.strictEqual(_test.voiceCommand('Astrid wake up', 'astri'), 'wake');
  assert.strictEqual(_test.voiceCommand('Astri, naptime.', 'astri'), 'sleep', 'one word, as speech to text may write it');
  assert.strictEqual(_test.voiceCommand('Teddy, nap-time', 'astro'), 'sleep');
  assert.strictEqual(_test.voiceCommand('Teddy, no hello', 'astro'), 'hello_off');
  assert.strictEqual(_test.voiceCommand('Astri, hello off', 'astri'), 'hello_off');
  assert.strictEqual(_test.voiceCommand('Teddy, hello on', 'astro'), 'hello_on');
  assert.strictEqual(_test.voiceCommand('Teddy, say hello again', 'astro'), 'hello_on');
  assert.strictEqual(_test.voiceCommand('Teddy, hello', 'astro'), '', 'a plain hello is a chat, not a command');
  assert.strictEqual(_test.voiceCommand('Astri, no hello', 'astro'), '', 'a command for the other twin changes nothing');
  assert.strictEqual(_test.voiceCommand('Astro, louder', 'astro'), 'volume_up', 'Teddy or Astro, Dr. O, 2026-12-19');
  assert.strictEqual(_test.voiceCommand('Astro, louder', 'astri'), '', 'his sister is not changed');
  assert.strictEqual(_test.voiceCommand('The astronaut got louder', 'astro'), '', 'an astronaut is not Astro');
  assert.strictEqual(_test.voiceCommand('louder', 'astro'), '', 'no name, no command');
  for (const said of ['Nap time.', 'naptime', 'Okay, nap time!', "It's nap time, you two.", 'Nap time, nap time.'])
    for (const twin of ['astro', 'astri']) assert.strictEqual(_test.voiceCommand(said, twin), 'sleep', said);
  for (const said of ['Do you like nap time?', 'What happens at nap time', 'I missed my nap time yesterday', 'go to sleep'])
    assert.strictEqual(_test.voiceCommand(said, 'astri'), '', said);
  assert.strictEqual(_test.voiceCommand('nap time', 'ted'), '', 'only the twins take commands');
  for (const said of ['Wake up.', 'wake up', 'Okay, wake up, you two!', 'Wakey, wakey!', 'Teddy and Astri, wake up.'])
    for (const twin of ['astro', 'astri']) assert.strictEqual(_test.voiceCommand(said, twin), 'wake', said);
  for (const said of ['Did you wake up?', 'I did not want to wake up early today'])
    assert.strictEqual(_test.voiceCommand(said, 'astri'), '', said);
  assert.strictEqual(_test.voiceCommand('Wake up.', 'ted'), '');
  const loud = Buffer.alloc(4); loud.writeInt16LE(20000, 0); loud.writeInt16LE(-20000, 2);
  const soft = _test.soften(loud, 'astri');
  assert.deepStrictEqual([soft.readInt16LE(0), soft.readInt16LE(2), loud.readInt16LE(0)], [10000, -10000, 20000], 'a twin goes out at half strength');
  assert.strictEqual(_test.soften(loud, 'ted'), loud, 'nobody else is changed');
  assert.strictEqual(_test.voiceCommand('Astri, I like the blue one. Nap time!', 'astro'), 'sleep', 'her words in the same clip as the other twin talking');
  assert.strictEqual(_test.voiceCommand('Astri likes bows. Teddy, nap time.', 'astro'), 'sleep');
  assert.strictEqual(_test.voiceCommand('Astri, nap time.', 'astro'), '', 'her sister is the one being told');
  assert.strictEqual(_test.voiceCommand('Nap time? I love bows.', 'astri'), '', 'a question is not an order');
  assert.strictEqual(_test.voiceCommand('Astri, Teddy says louder', 'astri'), '', 'a name for the other twin is not a command for this one');
  assert.strictEqual(_test.voiceCommand('Teddy, louder', 'astri'), '', 'Teddy\'s command does nothing to Astri');
  assert.strictEqual(_test.voiceCommand('Teddy, tell me a story', 'astro'), '', 'an ordinary sentence is not a command');
  const cstore = mem();
  const cmd = (robot, heard, asleep) => handler(Object.assign(ev(KEY, 20000, robot), { queryStringParameters: Object.assign({ robot }, asleep ? { asleep: '1' } : {}) }),
    Object.assign(base(), { store: cstore, director: async () => ({ seats: [] }), listen: async () => heard }));
  const spokenBefore = spoken.length;
  const c1 = await cmd('astro', 'Teddy, louder', false);
  assert.strictEqual(c1.statusCode, 204);
  assert.strictEqual(c1.headers['X-Do'], 'volume_up');
  assert.strictEqual(c1.headers['X-Why'], 'command');
  assert.strictEqual(spoken.length, spokenBefore, 'a command makes no voice');
  assert.ok(![...cstore._m.keys()].some((k) => /-day-/.test(k)), 'a command is not counted as a turn');
  assert.strictEqual((await cmd('astri', 'Astri, nap time', false)).headers['X-Do'], 'sleep');
  const asleepTalk = await cmd('astri', 'hello there my friend', true);
  assert.strictEqual(asleepTalk.statusCode, 204);
  assert.strictEqual(asleepTalk.headers['X-Why'], 'asleep');
  assert.ok(!asleepTalk.headers['X-Do'], 'while asleep, ordinary talk does nothing at all');
  assert.strictEqual((await cmd('astri', 'Astri, louder', true)).headers['X-Why'], 'asleep', 'asleep, only "wake up" is heard');
  assert.strictEqual((await cmd('astri', 'Astri, wake up', true)).headers['X-Do'], 'wake');
  assert.strictEqual(spoken.length, spokenBefore, 'none of that spent a voice');

  // the spoken answers to commands (2026-11-22): a line for each in the lines file, the same list on each board so it fetches them to its card, and the website makes them
  const nodeFs = require('fs'), nodePath = require('path');
  for (const [who, file] of [['astro', 'al-panel/head/astro/robot-head-astro.ino'], ['astri', 'al-panel/head/robot-head/robot-head.ino']]) {
    const ino = nodeFs.readFileSync(nodePath.join(__dirname, '..', file), 'utf8');
    const listed = ino.match(/GAME_LINES\[\] = \{([^}]*)\}/)[1].split(',').map((x) => x.trim().replace(/"/g, ''));
    assert.deepStrictEqual(listed.slice().sort(), Object.keys(real2.twins[who].lines).sort(), file + ' lists exactly the lines in twins-lines.json');
    assert.strictEqual(Number(ino.match(/GAME_LINE_COUNT = (\d+)/)[1]), listed.length, file + ' counts them right');
    for (const k of ['cmd_up', 'cmd_down', 'cmd_sleep', 'cmd_wake', 'hello', 'cmd_hello_off', 'cmd_hello_on']) {
      assert.ok(real2.twins[who].lines[k], who + ' has a line for ' + k);
      assert.ok(!/[—‑]/.test(real2.twins[who].lines[k]) && !/plainly/i.test(real2.twins[who].lines[k]));
      const made = await handler(lineEv(who, k), gBase());
      assert.strictEqual(made.statusCode, 200, who + ' ' + k + ' is made by the website');
      assert.strictEqual(decodeURIComponent(made.headers['X-Said']), real2.twins[who].lines[k]);
    }
  }

  // the Christmas Bear (2026-12-12): its own file, no family details in the repository, those come from a private setting, silent until a voice is set
  const bearFile = require('../al-panel/christmas-bear.json');
  const bearText = JSON.stringify(bearFile);
  noPrivateNames(bearText); assert.ok(!/Rosy|Cupcake/i.test(bearText), 'no family details in the repository');
  assert.ok(!/[\u2014\u2011]/.test(bearText) && !/plainly/i.test(bearText) && !/David/.test(bearText));
  const bearEntry = bearFile.personas['christmas-bear'];
  delete process.env.CHRISTMAS_BEAR_FAMILY;
  assert.ok(!/Private family notes/.test(_test.systemPrompt(bearEntry)), 'no setting, no family notes');
  process.env.CHRISTMAS_BEAR_FAMILY = 'TEST FAMILY NOTE';
  assert.ok(_test.systemPrompt(bearEntry).includes('Private family notes, for you only: TEST FAMILY NOTE'), 'the private setting reaches the bear');
  assert.ok(!_test.systemPrompt(real.astri).includes('TEST FAMILY NOTE'), 'no other robot gets the family notes');
  delete process.env.CHRISTMAS_BEAR_FAMILY;
  assert.strictEqual(_test.voiceFor('christmas-bear'), 'loY1uopAz31XyhAEhNSa', 'the bear speaks in the voice Dr. O picked');
  const noVoice = await handler(ev(KEY, 32000, 'christmas-bear'), Object.assign(base(), { robots: [] }));
  assert.strictEqual(noVoice.statusCode, 404, 'the bear stays silent if its voice is ever removed');
  const bearBase = () => Object.assign(base(), { robots: [{ id: 'christmas-bear', setup: { voice: 'elevenlabs', voice_id: 'loY1uopAz31XyhAEhNSa' } }], listen: async () => 'Christmas Bear, what is your name',
    ask: async (s) => { bearBase.sys = s; return 'Once upon a time, a little bear found a snowflake. Want to hear what happens next?'; } });
  const bearOk = await handler(ev(KEY, 32000, 'christmas-bear'), bearBase());
  assert.strictEqual(bearOk.statusCode, 200, 'the bear answers once it has a voice');
  assert.ok(bearBase.sys.startsWith(bearEntry.prompt));
  assert.ok(!/Private family notes/.test(bearBase.sys), 'no family header, no family notes');
  const withFamily = Object.assign(ev(KEY, 32000, 'christmas-bear'), { headers: { 'x-sun-key': KEY, 'x-family': encodeURIComponent('TEST FAMILY NOTE, caf\u00e9\nline two') } });
  store._m.delete('christmas-bear-day-' + t.toISOString().slice(0, 10));
  const gotFamily = await handler(withFamily, bearBase());
  assert.strictEqual(gotFamily.statusCode, 200);
  assert.ok(bearBase.sys.includes('Private family notes, for you only: TEST FAMILY NOTE, caf\u00e9 line two'), 'the board\'s family header reaches the bear');
  const astriFamily = await handler(Object.assign(ev(KEY, 32000, 'astri'), { headers: { 'x-sun-key': KEY, 'x-family': encodeURIComponent('TEST FAMILY NOTE') } }), base());
  assert.ok(!base.sys.includes('TEST FAMILY NOTE'), 'no other robot reads the header');
  assert.strictEqual(_test.familyFrom({ headers: { 'x-family': '%E0%A4%A' } }, bearEntry), '', 'a broken header is ignored');
  assert.strictEqual(_test.familyFrom({ headers: { 'x-family': 'x'.repeat(5000) } }, bearEntry).length, 1500, 'the header is capped');
  store._m.set('christmas-bear-day-' + t.toISOString().slice(0, 10), bearEntry.daily_turns);
  const capped = await handler(ev(KEY, 32000, 'christmas-bear'), bearBase());
  assert.strictEqual(capped.statusCode, 204, 'the bear has its own daily limit');
  assert.strictEqual(capped.headers['X-Why'], 'day_used');

  // 2026-12-12: stories and songs play from the board's SD card; the website only tells the board
  {
    const m = _test.mediaCommand;
    assert.strictEqual(m('Tell us a story about someone'), 'story');
    assert.strictEqual(m('can you sing us a song'), 'song');
    assert.strictEqual(m('what is your name'), '');
    assert.strictEqual(m('christmas bear, louder please'), 'volume_up');
    assert.strictEqual(m('that is too loud'), 'volume_down');
    assert.strictEqual(m('sing us a song'), 'song');
    store._m.delete('christmas-bear-day-' + t.toISOString().slice(0, 10));
    let asked = 0;
    const mediaBase = (said) => Object.assign(bearBase(), { listen: async () => said, ask: async () => { asked++; return 'x.'; } });
    const st = await handler(ev(KEY, 32000, 'christmas-bear'), mediaBase('Christmas Bear, tell us a story please'));
    assert.strictEqual(st.statusCode, 204);
    assert.strictEqual(st.headers['X-Do'], 'story');
    assert.strictEqual(decodeURIComponent(st.headers['X-Heard']), 'Christmas Bear, tell us a story please');
    const sg = await handler(ev(KEY, 32000, 'christmas-bear'), mediaBase('sing us a song, Christmas bear!'));
    assert.strictEqual(sg.headers['X-Do'], 'song');
    // 2026-12-19, Dr. O: he talks only when someone says Christmas Bear
    for (const said of ['tell us a story please', 'what is your name', 'louder please', 'merry christmas everyone', 'look at the bear']) {
      const no = await handler(ev(KEY, 32000, 'christmas-bear'), mediaBase(said));
      assert.strictEqual(no.headers['X-Why'], 'not_called', said);
      assert.ok(no.statusCode === 204 && !no.headers['X-Do'], said);
    }
    assert.strictEqual(_test.notCalled(real.astri, 'hello there'), false, 'no other robot needs its name');
    assert.strictEqual(asked, 0, 'a story or song asks nothing and speaks nothing');
    const other = await handler(ev(KEY, 32000, 'astri'), Object.assign(base(), { listen: async () => 'tell us a story please', ask: async () => 'ok.' }));
    assert.notStrictEqual(other.headers && other.headers['X-Do'], 'story', 'no other robot plays card stories');
  }
  // 2026-12-12: a story that runs long stops at its last full sentence, never in the middle of a word
{
  const e = _test.endAtSentence;
  assert.strictEqual(e('Hi there. I am a bear. I like honey and sta', 30), 'Hi there. I am a bear.');
  assert.strictEqual(e('Short one.', 30), 'Short one.');
}
  // quiet company (Dr. O, 2026-12-19): awake, and answering only when called by name
{
  const c = (said, robot) => { const r = _test.companyCommand(said, robot); return r ? r.what + ':' + r.who.join('+') : ''; };
  assert.strictEqual(c('Astri, quiet company.', 'astri'), 'on:astri');
  assert.strictEqual(c('Astri, quiet company.', 'astro'), '', 'her brother was not told');
  assert.strictEqual(c('Teddy, quiet company', 'astro'), 'on:astro');
  assert.strictEqual(c('Astro, quiet company', 'astro'), 'on:astro');
  assert.strictEqual(c('Astro, quiet company', 'astri'), '');
  assert.strictEqual(c('Okay twins, quiet company!', 'astri'), 'on:astro+astri');
  assert.strictEqual(c('Astri, you can talk now.', 'astri'), 'off:astri');
  assert.strictEqual(c('Twins, you can both talk again.', 'astro'), 'off:astro+astri');
  assert.strictEqual(c('Astri, do you like quiet company?', 'astri'), '', 'a question is ordinary talk');
  assert.strictEqual(c('We had quiet company last night.', 'astri'), '', 'no name, no change');
  assert.strictEqual(c('Teddy bear, quiet company', 'astro'), '', 'a teddy bear is not Teddy');
  assert.strictEqual(c('Reggie, quiet company', 'reggie'), '');

  let at = new Date('2026-12-20T17:00:00Z').getTime(), listens = 0, sysSaid = '', director = { seats: [] };
  const cs = mem();
  const turn = (robot, said, more, bytes) => handler(ev(KEY, bytes || 32000, robot), Object.assign(base(), { store: cs, now: () => new Date(at), director: async () => director,
    listen: async () => { listens++; return said; }, ask: async (s) => { sysSaid = s; return 'That cat is so silly.'; }, speak: async () => Buffer.alloc(64000, 1) }, more || {}));
  const why = (r) => (r.statusCode === 200 ? 'spoke' : r.headers['X-Why']);
  assert.strictEqual(why(await turn('astri', 'what a funny movie')), 'spoke', 'as always before it is turned on');
  at += 120000;
  const on = await turn('astri', 'Twins, quiet company.');
  assert.ok(/Say my name/.test(decodeURIComponent(on.headers['X-Said'])), 'she says she understood');
  at += 5000;
  assert.strictEqual(why(await turn('astri', 'the spaceship is leaving without us')), 'company');
  assert.strictEqual(why(await turn('astro', 'the spaceship is leaving without us')), 'company', 'one word to both sets both');
  assert.strictEqual(why(await turn('astro', 'where did you put my teddy bear')), 'company');
  assert.strictEqual(why(await turn('astri', 'Astri, did you see that cat?')), 'spoke');
  assert.ok(/keeping the family company quietly/.test(sysSaid));
  // her answer lasts two seconds here, then thirty seconds without the name
  at += 20000; assert.strictEqual(why(await turn('astri', 'it fell in the water')), 'spoke');
  assert.strictEqual(why(await turn('astro', 'it fell in the water')), 'company', 'her chat does not open his');
  assert.strictEqual(why(await turn('astri', 'Teddy, look at the dog')), 'company', 'said to her brother');
  at += 11900; assert.strictEqual(why(await turn('astri', 'and then it ran away')), 'spoke', 'still inside the thirty seconds');
  at += 200; assert.strictEqual(why(await turn('astri', 'and now the news at six')), 'company', 'talk without her name never keeps it open');
  // the other twin's own words, even with her name in them, start nothing
  at += 120000; await turn('astro', 'Teddy, who is your sister', { ask: async () => 'My sister Astri likes purple bows.' });
  assert.strictEqual(why(await turn('astri', 'my sister Astri likes purple bows')), 'company');
  // Astri written as Astra is hers only when Astra is not there
  at += 120000; assert.strictEqual(why(await turn('astri', 'Astra, do you like the movie')), 'spoke');
  director = { seats: [{ id: 'astra', alive: true }] };
  at += 120000; assert.strictEqual(why(await turn('astri', 'Astra, do you like the movie')), 'company');
  director = { seats: [] };
  // the other commands still work
  assert.strictEqual((await turn('astri', 'Astri, quieter')).headers['X-Do'], 'volume_down');
  assert.strictEqual((await turn('astri', 'nap time')).headers['X-Do'], 'sleep');
  // off by word, for her alone
  assert.ok(/talk again/.test(decodeURIComponent((await turn('astri', 'Astri, you can talk now.')).headers['X-Said'])));
  at += 120000; assert.strictEqual(why(await turn('astri', 'what a lovely evening')), 'spoke');
  assert.strictEqual(why(await turn('astro', 'the weather tomorrow is sunny')), 'company');
  assert.strictEqual(why(await turn('astro', 'Astro, what are you doing?')), 'spoke', 'he answers to Astro as well as Teddy');
  // off by itself after three hours
  at += 3 * 3600000; assert.strictEqual(why(await turn('astro', 'the weather tomorrow is sunny')), 'spoke');
  // the limit on sound checked: past it nothing is sent to be read, and the next day starts again
  at = new Date('2026-12-21T17:00:00Z').getTime();
  const small = { companyDayBytes: 64000 };
  await turn('astri', 'Astri, quiet company', small);
  await turn('astri', 'the tv is talking', small); await turn('astri', 'the tv is talking', small);
  const n = listens;
  assert.strictEqual(why(await turn('astri', 'Astri, hello', small)), 'company_used');
  assert.strictEqual(listens, n, 'nothing more is paid for');
  at += 3 * 3600000; assert.strictEqual(why(await turn('astri', 'what a lovely evening', small)), 'spoke', 'the limit never takes away her ordinary chatter');
  // the database copy wins over the slower one, and a database that is down changes nothing
  const dbm = {}; const db = { get: async (r) => dbm[r] || null, set: async (r, v) => { dbm[r] = v; } };
  await turn('astri', 'Astri, quiet company', { companyStore: db });
  cs._m.set('astri-company', { on: false });
  assert.strictEqual(why(await turn('astri', 'the tv is talking', { companyStore: db })), 'company');
  const down = { get: async () => { throw new Error('down'); }, set: async () => { throw new Error('down'); } };
  at += 120000; assert.strictEqual(why(await turn('astri', 'Astri, hello', { companyStore: down })), 'spoke');
}
console.log('head-talk: all checks passed');
})().catch((e) => { console.error(e); process.exit(1); });
