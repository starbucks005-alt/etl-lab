/* Princess and Puppy: two plushies side by side. Run: node tests/princess-puppy.test.js. Nothing real is heard, said or spent. */
const assert = require('assert');
const fs = require('fs');
const path = require('path');
const { handler } = require('../netlify/functions/head-talk.js');
const gc = require('../netlify/functions/_gc-config.js');
(async () => {
  const VOICE = { princess: 'mv4hoCChZ0vIYiBWzuBk', puppy: 'pmnCDUdRH1EkqUxa9yxw' };
  const KEY = 'k-1234', m = new Map(), kept = new Map();
  const store = { get: async (k) => (m.has(k) ? m.get(k) : null), set: async (k, v) => { m.set(k, v); }, setJSON: async (k, v) => { m.set(k, v); } };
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
    assert.ok(/One quiz question at a time/.test(sys) && /never make up a fact/.test(sys));
    assert.ok(!/young child|small children|child talks like/.test(sys), 'no child lines for grown students');
    const said = answer; answer = 'This is one sentence of a longer answer. '.repeat(13).trim(); clock += 1000;
    await turn(id, id + ' explain that to me again'); assert.strictEqual(spoken.pop()[0], answer, 'a teaching answer is not cut short'); answer = said;
    r = await turn(id, 'I had a very long drive today'); assert.strictEqual(r.statusCode, 200, 'chats on for a minute without the name');
    for (const [w,x] of [[' louder please','volume_up'],[' volume up','volume_up'],[' volume down','volume_down'],[' nap time','sleep'],[' wake up','wake'],[', can you turn it down a little please?','volume_down'],[' it\'s nap time','sleep']]) assert.strictEqual((await turn(id, id + w)).headers['X-Do'], x, w);
  }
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
