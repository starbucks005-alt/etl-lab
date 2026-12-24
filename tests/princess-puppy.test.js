/* Princess and Puppy: two plushies side by side. Run: node tests/princess-puppy.test.js. Nothing real is heard, said or spent. */
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const { handler } = require('../netlify/functions/head-talk.js');
const gc = require('../netlify/functions/_gc-config.js');
(async () => {
  const VOICE = { princess: 'zvhw7yEZNgg4cIoYYKFy', puppy: 'pmnCDUdRH1EkqUxa9yxw' };
  const KEY = 'k-1234', m = new Map(), kept = new Map();
  const store = { get: async (k) => (m.has(k) ? m.get(k) : null), set: async (k, v) => { m.set(k, v); }, setJSON: async (k, v) => { m.set(k, v); } };
  const PERSON = { princess: 'Princess', puppy: 'Puppy' };
  let clock = 0, asked = 0, sys = '', past = [], spoken = [], answer = '';
  const turn = (robot, heard) => handler({ httpMethod: 'POST', headers: { 'x-sun-key': KEY, 'x-family': encodeURIComponent('TEST FAMILY NOTE') }, queryStringParameters: { robot }, body: Buffer.alloc(32000, 1).toString('base64'), isBase64Encoded: true },
    { env: {}, loadCfg: async () => ({ sun_key_hash: gc.hash(KEY) }), store, saved: {}, saidStore: null, now: () => new Date(Date.parse('2026-12-24T15:00:00Z') + clock), companyStore: { get: async (k) => kept.get(k) || null, set: async (k, v) => { kept.set(k, v); } },
      listen: async () => heard, ask: async (s, m) => { asked++; sys = s; past = m; return answer; }, speak: async (t, v) => { spoken.push([t, v]); return Buffer.from([1, 0, 2, 0]); } });
  for (const id of ['princess', 'puppy']) {
    const raw = fs.readFileSync(path.join(__dirname, '..', 'al-panel', id + '.json'), 'utf8');
    assert.ok(!/[\u2014\u2013\u2011]/.test(raw), 'no long dashes');
    assert.ok(/private family gift/.test(raw) && !/\b(?:Dr|Mr|Mrs|Ms)\. (?!O\b)/.test(raw), 'no family names in the repository');
    clock += 600000; answer = 'Well, somebody is finally home.';
    let r = await turn(id, 'what time is dinner tonight');
    assert.strictEqual(r.statusCode, 204, 'quiet unless called');
    r = await turn(id, 'hello ' + id + ' I am home');
    assert.strictEqual(r.statusCode, 200); assert.strictEqual(spoken.pop()[1], VOICE[id]);
    assert.ok(/TEST FAMILY NOTE/.test(sys), 'the private notes reach the plushie');
    // study help for grown students: the subject is there, and nothing tells the plushie to simplify for a child
    assert.ok(id === 'puppy' ? /MEDICINE IS YOUR SUBJECT/.test(sys) : /ENVIRONMENTAL LAW IS YOUR SUBJECT/.test(sys), 'knows the subject');
    assert.ok(/are both girls/.test(sys) && !/\b(?:he|him|his)\b/i.test(JSON.parse(raw).personas[id].prompt), 'both are she');
    assert.ok(/It is always WE/.test(sys) && /firehouse dogs/.test(sys) && /never makes you a real doctor or lawyer/.test(sys));
    assert.ok(/One quiz question at a time/.test(sys) && /never make up a fact/.test(sys));
    assert.ok(!/young child|small children|child talks like/.test(sys), 'no child lines for grown students');
    const said = answer; answer = 'This is one sentence of a longer answer. '.repeat(13).trim(); clock += 1000;
    await turn(id, id + ' explain that to me again'); assert.strictEqual(spoken.pop()[0], answer, 'a teaching answer is not cut short'); answer = said;
    r = await turn(id, 'I had a very long drive today'); assert.strictEqual(r.statusCode, 200, 'chats on for a minute without the name');
    for (const [w,x] of [[' louder please','volume_up'],[' volume up','volume_up'],[' volume down','volume_down'],[' nap time','sleep'],[' wake up','wake'],[', can you turn it down a little please?','volume_down'],[' it\'s nap time','sleep']]) assert.strictEqual((await turn(id, id + w)).headers['X-Do'], x, w);
  }
  // ordinary talk with Princess stops after a couple of whole sentences, so nobody waits for a speech; a law question keeps the longer answer, and it ends on a whole sentence
  clock += 1200000; answer = 'A bird, Dr. O. How marrrvelous for it. ' + 'I have a great many things to say about that. '.repeat(12) + 'And then I was cut';
  await turn('princess', 'Princess, there is a bird outside'); let short = spoken.pop()[0];
  assert.ok(short.length <= 170 && short.length > 60 && /[.]$/.test(short), 'short, and whole'); assert.ok(/under twenty-five words in all, and stop/.test(sys));
  clock += 1200000; await turn('princess', 'Princess, what is standing in environmental law'); short = spoken.pop()[0];
  assert.ok(short.length > 400 && /about that[.]$/.test(short), 'teaching keeps its length and ends whole'); assert.ok(!/under twenty-five words in all, and stop/.test(sys));
  // the short "Mmm" while she thinks: neither plushie answers one, and only Princess's own answers tell her board she may hum
  clock += 1200000; answer = 'I am here.'; assert.strictEqual((await turn('princess', 'Hello Princess')).headers['X-Hum'], '1');
  assert.strictEqual((await turn('puppy', 'Hello Puppy')).headers['X-Hum'], undefined);
  // Puppy keeps ordinary talk short too, and medicine keeps its length
  const { MEDICAL } = require('../netlify/functions/head-talk.js')._test;
  for (const m2 of ['is the murmur louder when she squats', 'what does metoprolol do', 'my chest hurts', 'tell me about pancreatitis', 'how is anemia treated']) assert.ok(MEDICAL.test(m2), m2);
  for (const m2 of ['do you like snow', 'what are you doing today', 'who is your best friend', 'there is a squirrel outside', 'do you want to go for a ride']) assert.ok(!MEDICAL.test(m2), m2);
  { const long = 'Snow! Oh, I love snow. I disappear in it, except for my spots. '.repeat(6); clock += 1200000; answer = long; await turn('puppy', 'Puppy, do you like snow?'); assert.ok(/under twenty-five words in all, and stop/.test(sys));
    clock += 1200000; await turn('puppy', 'Puppy, tell me about pancreatitis'); assert.ok(!/under twenty-five words in all, and stop/.test(sys)); answer = 'I am here.'; }
  for (const id of ['princess', 'puppy']) for (const m1 of ['Mmm...', 'Hmmm.']) assert.strictEqual((await turn(id, m1)).headers['X-Why'], 'hum');
  assert.strictEqual((await turn('puppy', 'Mm-hmm, I would.')).statusCode, 200);
  // one says the other's name out loud: neither answers the other
  clock += 600000; answer = 'Puppy has been counting her spots again. She lost track at eleven.';
  assert.strictEqual((await turn('princess', 'Princess how is Puppy')).statusCode, 200);
  let n = asked;
  assert.strictEqual((await turn('puppy', 'puppy has been counting her spots again she lost track at eleven')).statusCode, 204, 'Puppy does not answer her voice');
  assert.strictEqual((await turn('princess', 'has been counting her spots again')).statusCode, 204, 'nor her own echo');
  // naming both: the first one named answers, the other stays quiet
  assert.strictEqual((await turn('puppy', 'Princess how is Puppy')).statusCode, 204);
  assert.strictEqual((await turn('princess', 'Puppy where is Princess')).statusCode, 204);
  assert.strictEqual((await turn('princess', 'Puppy come here')).statusCode, 204, 'even while she is in a chat');
  assert.strictEqual(asked, n, 'no answer was asked for');
  answer = 'I am right here.';
  assert.strictEqual((await turn('puppy', 'Puppy where is Princess')).statusCode, 200);
  // the slow storage still shows the time before the name was said: she must remember it anyway
  clock += 1200000; answer = 'Who is home?'; await turn('princess', 'hello Princess'); const slow = new Map(m);
  answer = 'Lovely to hear you.'; clock += 8000; await turn('princess', 'it is Terry'); m.clear(); for (const [k, v] of slow) m.set(k, v);
  clock += 8000; await turn('princess', 'what shall we talk about'); assert.ok(past.some((x) => x.text === 'it is Terry'), 'remembers who is there');
  assert.ok(!/oroszi|or-zee/i.test(sys) && /everybody just says Dr\. O/.test(sys), 'only Dr. O');
  // both named: both do it. The other one named: not mine. A study question with those words in it is a question.
  clock += 600000; answer = 'Yes, squatting makes it louder.';
  for (const id of ['princess', 'puppy']) assert.strictEqual((await turn(id, 'Princess and Puppy, volume up')).headers['X-Do'], 'volume_up');
  assert.strictEqual((await turn('princess', 'Puppy, volume up')).headers['X-Do'], undefined);
  assert.strictEqual((await turn('puppy', 'Puppy, is the murmur louder when she squats?')).statusCode, 200);
  // a quiz answer in the plushie's own words is answered, not taken for an echo
  clock += 600000; answer = 'A murmur happens during systole or diastole depending on what is wrong. What is the difference between a systolic murmur and a diastolic murmur?';
  assert.strictEqual((await turn('puppy', 'Puppy, quiz me on heart murmurs.')).statusCode, 200);
  clock += 15000;
  assert.strictEqual((await turn('princess', 'what is the difference between a systolic murmur and a diastolic murmur')).statusCode, 204);
  for (const mine of ['a systolic murmur happens during systole and a diastolic murmur happens during diastole', 'during systole', 'Puppy, quiz me on heart murmurs.']) {
    const a = await turn('puppy', mine); assert.strictEqual(a.statusCode, 200, mine); assert.ok(Number(a.headers['X-Bytes']) > 0); clock += 15000;
  }
  // chatting together: the first one named begins, three lines each, and then they ignore each other again
  const L = ['Puppy, do you remember when the girls were tiny and never slept?', 'Oh yes Princess, and I guarded the crib with all of my spots!', 'Puppy, you snored louder than anybody in that whole house.', 'Princess, I was only keeping them company, and look at them now!', 'Puppy, they are brilliant, and they surely get it from us.', 'Princess, we are the luckiest plushies in the world.'];
  const says = async (id, heard, line) => { answer = line; clock += 9000; const r = await turn(id, heard); return r.statusCode === 200 ? decodeURIComponent(r.headers['X-Said']) : r.headers['X-Why']; };
  const START = 'Princess and Puppy, talk to each other about when the girls were little.';
  clock += 1200000;
  assert.strictEqual(await says('puppy', START, 'no'), 'pair_waiting');
  assert.strictEqual(await says('princess', START, L[0]), L[0]);
  assert.ok(/when the girls were little/.test(past[0].text) && /chatting together out loud/.test(sys) && /TEST FAMILY NOTE/.test(sys), 'knows the topic');
  assert.strictEqual(await says('puppy', 'puppy do you remember when the curls were tiny and never slept', L[1]), L[1], 'heard a little wrong is still heard');
  assert.ok(/Princess says:\] Puppy, do you remember when the girls/.test(past[past.length - 1].text), 'and is given the real words');
  assert.strictEqual(await says('puppy', L[1], 'no'), 'pair_waiting', 'never answers herself');
  for (let i = 2; i < 6; i++) assert.strictEqual(await says(i % 2 ? 'puppy' : 'princess', L[i - 1], L[i]), L[i]);
  assert.ok(/last line of the chat/.test(sys) && past.every((x, i) => x.role === (i % 2 ? 'assistant' : 'user')), 'the last line, and the turns alternate');
  n = asked;
  assert.strictEqual(await says('princess', L[5], 'no'), 'pair_over', 'six lines and it is over');
  assert.strictEqual(asked, n);
  assert.strictEqual(await says('puppy', 'I am going to make some tea', 'no'), 'not_called', 'afterwards they wait for their names');
  // that's enough: both boards hear it, and neither goes on
  clock += 600000; await says('puppy', 'Puppy, talk to Princess', 'Princess, I counted my spots again this morning!');
  assert.strictEqual(await says('princess', "That's enough, girls.", 'no'), 'pair_stopped');
  assert.strictEqual(await says('puppy', "That's enough, girls.", 'no'), 'pair_stopped');
  assert.ok(!['no'].includes(await says('princess', 'Princess, I counted my spots again this morning!', 'no')), 'no answer once stopped');
  // a person who calls one of them is answered, and that ends it
  clock += 600000; await says('princess', 'girls, talk to each other', L[0]).catch(() => {});
  clock += 600000; await says('puppy', 'Can you two talk to each other?', 'x'); await says('princess', 'Can you two talk to each other?', L[0]);
  assert.strictEqual(await says('puppy', 'Puppy, what time is dinner tonight?', 'At six.'), 'At six.');
  assert.ok(await says('puppy', L[0], 'no') !== 'no', 'the chat ended there');
  // a line is never cut off in the middle of a sentence
  clock += 600000;
  assert.strictEqual(await says('princess', START, 'I miss you too, you silly thing. ' + 'We are drowning in cases and '.repeat(12) + 'she is studying in'), 'Puppy, I miss you too, you silly thing.', 'and she says the name first even when she forgets to');
  assert.ok(/begin every line with the name Puppy/.test(sys));
  clock += 600000;
  assert.strictEqual(await says('princess', START, "Oh, that is so smart of her! I wonder what they learn. We're"), 'Puppy, Oh, that is so smart of her! I wonder what they learn.');
  // together for the holidays, in an answer and in a chat, and apart again afterwards
  const today = clock; await says('puppy', 'Puppy, good morning to you', 'Good morning.'); assert.ok(/today is Christmas Eve/.test(sys) && /you and Princess are both visiting the family home/.test(sys));
  clock += 600000; await says('princess', START, L[0]); assert.ok(/you and Puppy are both visiting the family home/.test(sys));
  for (const [days, home] of [[1, true], [10, true], [11, false], [60, false]]) { clock = today + days * 86400000; await says('puppy', 'Puppy, good morning to you', 'Good morning.'); assert.strictEqual(/both visiting the family home/.test(sys), home, days + ' days on'); }
  clock = today + 90 * 86400000;
  // other ways to set them talking: the one told to do it begins, and the other waits to hear her
  for (const [a, b, ask] of [['princess', 'puppy', 'Princess, say hello to Puppy.'], ['puppy', 'princess', 'Puppy, can you ask Princess about the big city?'], ['princess', 'puppy', 'Hey Princess, tell Puppy you missed her.'], ['puppy', 'princess', 'Puppy, say merry Christmas to Princess!'], ['princess', 'puppy', 'Princess and Puppy, say hi to each other']]) {
    clock += 600000; assert.strictEqual(await says(b, ask, 'no'), 'pair_waiting', ask);
    const first = PERSON[b] + ', hello from me to you today.'; assert.strictEqual(await says(a, ask, first), first, ask); assert.ok(/chatting together out loud/.test(sys));
    assert.strictEqual(await says(b, first, PERSON[a] + ', hello right back.'), PERSON[a] + ', hello right back.', ask);
  }
  // on their own, like the twins: she turns to her friend at the end of a light answer, and they go on for four lines
  {
    clock += 7200000; const T = 'We had cookies, and I approve. [TO FRIEND] Puppy, how many cookies could you guard at once?', plain = T.replace('[TO FRIEND] ', '');
    assert.strictEqual(await says('princess', 'Princess, hello there', T), plain, 'the tag is never spoken'); assert.ok(!/TO FRIEND/.test(sys), 'never on the first answer');
    assert.strictEqual(await says('puppy', plain, 'no'), 'for_someone_else', 'so nothing began');
    assert.strictEqual(await says('princess', 'we baked cookies this morning', T), plain); assert.ok(/TO FRIEND/.test(sys));
    const P = 'Princess, all of them, every last one!', Q = 'Puppy, you would eat half of them.', Z = 'Princess, only the broken ones, I promise.';
    assert.strictEqual(await says('puppy', plain, P), P); assert.strictEqual(await says('princess', P, Q), Q); assert.strictEqual(await says('puppy', Q, Z), Z); assert.ok(/last line of the chat/.test(sys));
    assert.strictEqual(await says('princess', Z, 'no'), 'pair_over', 'four lines and it is over');
    await says('princess', 'Princess, that was funny', 'Thank you.'); assert.ok(!/TO FRIEND/.test(sys), 'not again for five minutes');
    clock += 310000; await says('princess', 'Princess, quiz me on standing', T); assert.ok(!/TO FRIEND/.test(sys), 'never while studying');
    await says('princess', 'Princess, thank you, what a nice day', T); assert.ok(/TO FRIEND/.test(sys));
    assert.strictEqual(await says('puppy', "That's enough, girls", 'no'), 'pair_stopped'); clock += 600000;
    await says('princess', 'Princess, hello', 'Hello.'); await says('princess', 'it is a nice day', 'It is.'); assert.ok(!/TO FRIEND/.test(sys), 'they rest for an hour');
    clock += 7200000;
  }
  // ordinary talk never starts one
  n = 0;
  for (const talk of ['Princess, do you like to talk to Puppy?', 'Princess, talk about the girls', 'Puppy, what do you and Princess talk about?', 'Princess, can I talk to Puppy?', 'Puppy, I had a talk with Princess about the exam', 'Princess, tell me about Puppy', 'Puppy, did you ask Princess?', 'Puppy, should I tell Princess about it?', 'Princess, do you miss Puppy?']) {
    clock += 600000; for (const id of ['princess', 'puppy']) { await says(id, talk, 'Hm.'); assert.ok(!/chatting together out loud/.test(sys), talk); }
  }
  // the owner's own ElevenLabs account, for hearing and for speaking, and only for these two
  const seen = [];
  const owned = (robot, env) => handler({ httpMethod: 'POST', headers: { 'x-sun-key': KEY }, queryStringParameters: { robot }, body: Buffer.alloc(32000, 1).toString('base64'), isBase64Encoded: true },
    { env, loadCfg: async () => ({ sun_key_hash: gc.hash(KEY) }), store: { get: async () => null, set: async () => {}, setJSON: async () => {} }, saved: {}, saidStore: { all: async () => ({}), set: async () => {} }, companyStore: { get: async () => null, set: async () => {} },
      listen: async (_, d) => { seen.push(d.env.ELEVENLABS_API_KEY); return robot + ' good morning to you'; }, ask: async () => 'Good morning.', speak: async (t, v, d) => { seen.push(d.env.ELEVENLABS_API_KEY, v); return Buffer.from([1, 0, 2, 0]); } });
  const his = { ELEVENLABS_API_KEY: 'ours', PLUSH_PAIR_ELEVENLABS_KEY: 'his', PLUSH_PUPPY_VOICE_ID: 'hisPuppyVoice123' };
  await owned('princess', { ELEVENLABS_API_KEY: 'ours' }); assert.deepStrictEqual(seen.splice(0), ['ours', 'ours', VOICE.princess]);
  await owned('princess', his); assert.deepStrictEqual(seen.splice(0), ['his', 'his', VOICE.princess]);
  await owned('puppy', his); assert.deepStrictEqual(seen.splice(0), ['his', 'his', 'hisPuppyVoice123']);
  await owned('yoda', his); assert.deepStrictEqual(seen.splice(0, 2), ['ours', 'ours'], 'everyone else stays on ours');
  assert.strictEqual(his.ELEVENLABS_API_KEY, 'ours', 'the site setting itself is untouched');
  console.log('princess and puppy: all checks passed');
})().catch((e) => { console.error(e); process.exit(1); });
