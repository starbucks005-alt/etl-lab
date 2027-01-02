/* dog-panel: what the dogs' own care page (al-panel/dog-care.html) talks to, 2027-01-02, Dr. O: "give him his own panel ... the care of your robot dog", Reggie, Biscuit or Mochi to
   pick, who the dog is talking to, a topic, "the dog food pantry, and then memories to add to his card". It is twin-panel.js, one dog at a time.

   POST { dog, action, ... } with the owner's access code in x-sun-key. Nobody else's code is accepted, testers' included.
     state
     volume { volume: 10 to 100 }
     care { wearing, about }
     pantry { op: "add" | "remove" | "give" | "back", name }
     topic { topic }                    for ordinary talk, for TOPIC_MS; an empty topic clears it
     start { with, topic, turns }       the dog and one other talk about it, then stop by themselves
     stop
     remember { kind: "memory" | "fact", text }   put in line for his card. A fact may be long; it is cut into pieces at its empty lines
     forget { kind, text }              take exactly this off his card
     look                               ask his card for its list, to read on the page

   His board checks in about every 20 seconds and takes what is in line, one at a time. */
const crypto = require('crypto');
const sun = require('./_sun.js');
const head = require('./head-talk.js').dogs;
const notes = require('./_card-notes.js');

const DOGS = { reggie: 'Reggie', biscuit: 'Biscuit', mochi: 'Mochi' };
const OTHERS = [{ id: 'alice', name: 'ALICE' }, { id: 'astra', name: 'Astra' }, { id: 'astrad', name: 'Ted' }, { id: 'elle', name: 'Elle' }, { id: 'guardianf', name: 'Guardian F' }, { id: 'astro', name: 'Teddy' }, { id: 'astri', name: 'Astri' }];
const PEOPLE = OTHERS.concat(Object.keys(DOGS).map((id) => ({ id, name: DOGS[id] })));
const FOODS = ['Birthday cake', 'Pizza', 'Biscuits and gravy', 'Burgers', 'Chicken', 'Dog biscuits', 'Hot dogs', 'Steak', 'Tacos', 'Waffles'];      // his pretend food, from reggie.json
const IDEAS = ['the squirrel situation', 'who is at the door', 'the best spot of sun in the house', 'what the vacuum cleaner wants', 'birthday cake', 'the mail carrier', 'tennis balls', 'what people do all day', 'the best smell in the world',
  'what dogs dream about', 'how to tell when a person is sad', 'going for a walk', 'why dogs tilt their heads', 'making a new friend', 'snow'];
const TOPIC_MS = 3 * 3600000, USED_KEPT = 12, PANTRY_MAX = 40, CARE_MAX = 600, PIECE = 600, TEXT_MAX = 12000, LINE_MAX = 60;
const CORS = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'content-type, x-sun-key', 'Access-Control-Allow-Methods': 'POST, OPTIONS' };
const json = (statusCode, o) => ({ statusCode, headers: Object.assign({ 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }, CORS), body: JSON.stringify(o) });
const clean = (s, n) => String(s == null ? '' : s).replace(/[\u2013\u2014]/g, ',').replace(/\s+/g, ' ').trim().slice(0, n);

/* Long notes, cut at empty lines, then at the ends of sentences, so no piece is over PIECE letters and no sentence is cut in two unless it is longer than that. */
function pieces(text) {
  const out = [];
  String(text || '').slice(0, TEXT_MAX).split(/\n\s*\n/).map((p) => clean(p, TEXT_MAX)).filter(Boolean).forEach((p) => {
    let now = '';
    (p.match(/[^.!?]+[.!?]*["')]*\s*/g) || [p]).forEach((x) => { if (now && (now + x).trim().length > PIECE) { out.push(now.trim()); now = ''; } now += x; while (now.trim().length > PIECE) { out.push(now.slice(0, PIECE).trim()); now = now.slice(PIECE); } });
    if (now.trim()) out.push(now.trim());
  });
  return out;
}
async function defaultDirector(body) {
  const r = await require('./fireside.js').handler({ httpMethod: 'POST', body: JSON.stringify(body) });
  let b = {};
  try { b = JSON.parse(r.body); } catch (_) {}
  return { ok: r.statusCode === 200, body: b };
}

exports.handler = async (event, deps = {}) => {
  if (event.httpMethod === 'OPTIONS') return { statusCode: 204, headers: CORS, body: '' };
  if (event.httpMethod !== 'POST') return json(405, { error: 'post_only' });
  const a = await sun.authorized(event, deps.env, deps.loadCfg);
  if (!a.ok) return json(a.code, { error: a.error });
  if (a.who !== 'owner') return json(403, { error: 'owner_only' });
  let body;
  try { body = JSON.parse(event.body || '{}') || {}; } catch (_) { return json(400, { error: 'bad_json' }); }
  const dog = String(body.dog || 'reggie');
  if (!Object.prototype.hasOwnProperty.call(DOGS, dog)) return json(400, { error: 'which_dog' });

  let store = deps.store;
  try { if (!store) store = await head.openStore(event); } catch (_) { return json(503, { error: 'store_unavailable' }); }
  const now = deps.now ? deps.now() : new Date(), t = now.getTime();
  const key = String((event.headers || {})['x-sun-key'] || (event.headers || {})['X-Sun-Key'] || '');
  const code = 'twins-' + crypto.createHash('sha256').update('twin-panel:' + key).digest('hex').slice(0, 32);      // the twins' page's own host code, so either page can end what the other started
  const director = (action, more) => (deps.director || defaultDirector)(Object.assign({ action, room: head.ROOM, code }, more || {}));
  const get = () => head.get(dog, deps, store), set = (v) => head.set(dog, v, now, deps, store);
  const action = String(body.action || 'state'), ready = head.ready(dog);
  let chat = null;

  try {
    if (action === 'volume') {
      const v = Math.round(Number(body.volume));
      if (!(v >= 10 && v <= 100)) return json(400, { error: 'volume_10_to_100' });
      await set(Object.assign({}, await get(), { volume: v }));
    } else if (action === 'care') {
      if (typeof body.wearing !== 'string' || typeof body.about !== 'string') return json(400, { error: 'care_incomplete' });
      if (body.wearing.length > CARE_MAX || body.about.length > CARE_MAX) return json(400, { error: 'care_too_long' });
      await set(Object.assign({}, await get(), { wearing: clean(body.wearing, CARE_MAX), about: clean(body.about, CARE_MAX), care_at: t }));
      if ((await get()).care_at !== t) return json(502, { error: 'did_not_save' });      // read back, so "saved" is true
    } else if (action === 'pantry') {
      const name = clean(body.name, 60), same = (f) => f.name.toLowerCase() === name.toLowerCase();
      if (!name) return json(400, { error: 'food_name' });
      if (!['add', 'remove', 'give', 'back'].includes(body.op)) return json(400, { error: 'unknown_action' });
      const d = await get();
      let list = head.pantryOf(d);
      if (body.op === 'add') {
        if (list.some(same)) return json(400, { error: 'food_there' });
        if (list.length >= PANTRY_MAX) return json(400, { error: 'pantry_full' });
        list.push({ name, out: false });
      } else if (body.op === 'remove') list = list.filter((f) => !same(f));
      else list = list.map((f) => (same(f) ? { name: f.name, out: body.op === 'give' } : f));
      await set(Object.assign({}, d, { pantry: list }));
      if (JSON.stringify(head.pantryOf(await get())) !== JSON.stringify(list)) return json(502, { error: 'did_not_save' });
    } else if (action === 'topic' || action === 'start') {
      const topic = clean(body.topic, 200);
      if (action === 'start') {
        if (!topic) return json(400, { error: 'topic_first' });
        if (!PEOPLE.some((x) => x.id === body.with) || body.with === dog) return json(400, { error: 'pick_two' });
        const turns = Math.max(2, Math.min(20, Math.round(Number(body.turns)) || 8));
        const r = await director('start', { topic, order: Math.floor(t / 1000) % 2 ? [body.with, dog] : [dog, body.with], auto: true, run_max: turns, home: true });
        if (!r.ok) return json(409, { error: 'chat_refused', detail: clean(r.body && r.body.error, 160) });
        chat = r.body;
      }
      const d = await get(), used = topic ? [topic].concat((d.used || []).filter((x) => x !== topic)).slice(0, USED_KEPT) : d.used || [];
      await set(Object.assign({}, d, { used }, action === 'topic' ? { topic, topic_until: topic ? t + TOPIC_MS : 0 } : {}));
    } else if (action === 'stop') {
      const r = await director('end');
      if (!r.ok && !/no fireside chat/i.test((r.body && r.body.error) || '')) return json(409, { error: 'chat_refused', detail: clean(r.body && r.body.error, 160) });
    } else if (['remember', 'forget', 'look'].includes(action)) {
      if (!ready) return json(400, { error: 'no_card' });
      const c = await head.cardGet(dog, deps, store), id = () => crypto.randomBytes(6).toString('hex');
      if (action === 'look') { if (!c.line.some((x) => x.op === 'list')) c.line.push({ id: id(), op: 'list' }); } else {
        if (!['memory', 'fact'].includes(body.kind)) return json(400, { error: 'unknown_action' });
        const raw = String(body.text || '');
        if (raw.length > (body.kind === 'memory' ? 240 : TEXT_MAX)) return json(400, { error: body.kind === 'memory' ? 'memory_too_long' : 'facts_too_long' });
        const list = action === 'forget' ? [clean(raw, 1200)].filter(Boolean) : body.kind === 'memory' ? [clean(raw, 240)].filter(Boolean) : pieces(raw);
        if (!list.length) return json(400, { error: 'write_first' });
        if (action === 'remember' && list.some(notes.tooPrivate)) return json(400, { error: 'too_private' });
        if (c.line.length + list.length > LINE_MAX) return json(400, { error: 'line_full' });
        list.forEach((text) => c.line.push({ id: id(), op: action === 'forget' ? 'drop' : 'add', kind: body.kind, text }));
      }
      await head.cardSet(dog, c, now, deps, store);
      if ((await head.cardGet(dog, deps, store)).line.length !== c.line.length) return json(502, { error: 'did_not_save' });
    } else if (action !== 'state') return json(400, { error: 'unknown_action' });

    if (!chat) { const r = await director('state'); chat = r.ok ? r.body : null; }
    const d = await get(), c = await head.cardGet(dog, deps, store);
    if (c.list && t - c.listed > head.CARD_SHOWN_MS) { c.list = ''; c.listed = 0; await head.cardSet(dog, c, now, deps, store); }
    const cut = c.list.split(/^#FACTS[ \t]*\r?$/m), on = !!d.topic && t < Number(d.topic_until || 0);
    const up = (id) => !!((chat && chat.seats) || []).find((s) => s.id === id && s.alive);
    return json(200, { dog, dogs: Object.keys(DOGS).map((id) => ({ id, name: DOGS[id], built: head.ready(id), connected: up(id) })), people: PEOPLE.map((x) => Object.assign({ connected: up(x.id) }, x)),
      volume: Number(d.volume) || 75, wearing: d.wearing || '', about: d.about || '', care_at: d.care_at || 0, pantry: head.pantryOf(d), foods: FOODS,
      topic: on ? d.topic : '', topic_on: on, topic_until: on ? d.topic_until : 0, used: d.used || [], ideas: IDEAS,
      card: { waiting: c.line.filter((x) => x.op !== 'list').map((x) => ({ op: x.op, kind: x.kind, text: x.text })), looking: c.line.some((x) => x.op === 'list'), full: !!c.full, listed: c.listed || 0,
        memories: c.listed ? cut[0].replace(/^#MEMORIES[ \t]*\r?$/m, '').split('\n').map((l) => l.trim()).filter(Boolean) : [],
        facts: c.listed ? cut.slice(1).join('\n').split(/\n\s*\n/).map((p) => p.replace(/\s+/g, ' ').trim()).filter(Boolean) : [] },
      chat: chat ? { on: !!chat.on, ours: !!chat.home, living: !!chat.living, pair: chat.home ? chat.order || [] : [], topic: chat.topic || '', run: chat.run || 0, turns: chat.run_max || 0, why: chat.why || '', speaking: chat.cue ? chat.cue.name : '',
        lines: chat.home ? (chat.lines || []).map((l) => ({ who: l.seat === 'astro' ? 'Teddy' : l.who, text: l.text })) : [] } : null });
  } catch (e) {
    console.error('dog-panel: ' + String((e && e.message) || e).slice(0, 80));
    return json(502, { error: 'did_not_save' });
  }
};
exports._test = { PEOPLE, FOODS, IDEAS, pieces, TOPIC_MS };
