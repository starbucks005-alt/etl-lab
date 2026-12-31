/* twin-panel: what the twins' own control page (al-panel/twin-control.html) talks to, 2026-12-19, Dr. O: "can we make a panel where we have twin control like quiet company
   and topic and volume for each?"

   POST { action, ... } with the owner's access code in x-sun-key, the same code the box panel uses. Nobody else's code is accepted, testers' included.
     state                                  -> { twins: [{ id, name, connected, quiet, quiet_until, volume }], topic, topic_on, topic_until, used, ideas, chat }
     quiet { robot: "astri" | "astro" | "both", on }       quiet company on or off, the same setting as saying it
     volume { robot, volume: 10 to 100 }                   how loud the live answers are made
     topic { topic }                        the topic for their ordinary talk, for TOPIC_MS; an empty topic clears it
     care { wearing: { astri, astro }, about: { astri, astro }, news }   Daily care, 2026-12-31, Dr. O: what they are wearing and other things about them, until she changes it
     pantry { op: "add" | "remove" | "give" | "back", name }   the food they own (2026-12-31, Dr. O); give means it is out for them, back means it is in its box again
     start { topic, turns, pair }           two of them talk about it, then stop by themselves. pair is two ids from PEOPLE; without it, the twins.
                                            2026-12-25, Dr. O: "Can the adults be added to this page?"
     stop                                   ends that chat now

   The chat is run by the fireside director (fireside.js, its "home" kind), so it and the Fireside chat page can never both run one. Each turn spends what any spoken turn does. */
const crypto = require('crypto');
const sun = require('./_sun.js');
const head = require('./head-talk.js').twins;

const NAMES = { astri: 'Astri', astro: 'Teddy' };
/* Everyone who can be picked to talk, by fireside seat (SEAT_DEFAULTS in _fireside-core.js). The robots that are built; add the others here when they are. */
const PEOPLE = [{ id: 'alice', name: 'ALICE', grown: true }, { id: 'astra', name: 'Astra', grown: true }, { id: 'astrad', name: 'Ted', grown: true }, { id: 'elle', name: 'Elle', grown: true },
  { id: 'guardianf', name: 'Guardian F', grown: true }, { id: 'astro', name: 'Teddy', grown: false }, { id: 'astri', name: 'Astri', grown: false }];
const TOPIC_MS = 3 * 3600000;
const USED_KEPT = 12;
const PANTRY_MAX = 40;
const CARE_MAX = 600;      // letters in each Daily care box
const IDEAS = ['what three-year-old robot twins eat: robot food, of course', 'snow and building a snowman', 'decorating Christmas cookies', 'what clouds are made of', 'dinosaurs', 'what it would be like to live on the moon', 'silly animals and the sounds they make',
  'what is at the bottom of the ocean', 'building the biggest pillow fort ever', 'what dogs dream about', 'their favorite colors and why', 'what they want to be when they grow up', 'bugs that glow in the dark',
  'the best pizza toppings, even weird ones', 'trains and where they go', 'what makes a good friend', 'being brave when something is scary', 'music and dancing', 'a garden where anything could grow',
  'what grown-ups do all day', 'a pretend trip on a pirate ship'];
const IDEAS_GROWN = ['Christmas in Dayton, Ohio', 'the twins', 'the Wright brothers and the first airplane', 'what people get wrong about robots', 'where you would travel first, and why', 'what makes a house feel like home',
  'the best holiday food, and the worst', 'what you would teach the twins next', 'whether robots should have birthdays', 'music that never gets old', 'the first people on Mars', 'what makes somebody a good friend',
  'winter in Ohio', 'a mystery nobody has solved yet', 'what you have noticed about people'];
const CORS = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'content-type, x-sun-key', 'Access-Control-Allow-Methods': 'POST, OPTIONS' };
const json = (statusCode, o) => ({ statusCode, headers: Object.assign({ 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }, CORS), body: JSON.stringify(o) });
const clean = (s, n) => String(s == null ? '' : s).replace(/[\u2013\u2014]/g, ',').replace(/\s+/g, ' ').trim().slice(0, n);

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

  let store = deps.store;
  try { if (!store) store = await head.openStore(event); } catch (_) { return json(503, { error: 'store_unavailable' }); }
  const now = deps.now ? deps.now() : new Date();
  const t = now.getTime();
  // the host code for chats started here, made from the access code, so this page can always end its own and nobody else can
  const key = String((event.headers || {})['x-sun-key'] || (event.headers || {})['X-Sun-Key'] || '');
  const code = 'twins-' + crypto.createHash('sha256').update('twin-panel:' + key).digest('hex').slice(0, 32);
  const director = (action, more) => (deps.director || defaultDirector)(Object.assign({ action, room: head.ROOM, code }, more || {}));
  const who = body.robot === 'both' ? head.IDS : head.IDS.filter((id) => id === body.robot);
  const action = String(body.action || 'state');
  let chat = null;

  try {
    if (action === 'quiet') {
      if (!who.length || typeof body.on !== 'boolean') return json(400, { error: 'say_which_twin' });
      const day = now.toISOString().slice(0, 10);
      for (const id of who) {
        const was = await head.companyGet(id, deps, store);
        const kept = { day, checked: was && was.day === day ? Number(was.checked) || 0 : 0 };
        await head.companySet(id, Object.assign(kept, body.on ? { on: true, until: t + head.COMPANY_MS, open: 0 } : { on: false }), now, deps, store);
      }
    } else if (action === 'volume') {
      const v = Math.round(Number(body.volume));
      if (!who.length || !(v >= 10 && v <= 100)) return json(400, { error: 'volume_10_to_100' });
      const p = (await head.panelGet(deps, store)) || {};
      const volume = Object.assign({}, p.volume);
      who.forEach((id) => { volume[id] = v; });
      await head.panelSet(Object.assign({}, p, { volume }), now, deps, store);
    } else if (action === 'topic' || action === 'start') {
      const topic = clean(body.topic, 200);
      if (action === 'start') {
        if (!topic) return json(400, { error: 'topic_first' });
        const turns = Math.max(2, Math.min(20, Math.round(Number(body.turns)) || 8));
        const pair = body.pair == null ? ['astro', 'astri'] : body.pair;
        if (!Array.isArray(pair) || pair.length !== 2 || pair[0] === pair[1] || !pair.every((id) => PEOPLE.some((x) => x.id === id))) return json(400, { error: 'pick_two' });
        const order = Math.floor(t / 1000) % 2 ? [pair[1], pair[0]] : pair.slice();      // they take turns opening
        const r = await director('start', { topic, order, auto: true, run_max: turns, home: true });
        if (!r.ok) return json(409, { error: 'chat_refused', detail: clean(r.body && r.body.error, 160) });
        chat = r.body;
      }
      const p = (await head.panelGet(deps, store)) || {};
      const used = topic ? [topic].concat((p.used || []).filter((x) => x !== topic)).slice(0, USED_KEPT) : p.used || [];
      await head.panelSet(Object.assign({}, p, { used }, action === 'topic' ? { topic, topic_until: topic ? t + TOPIC_MS : 0 } : {}), now, deps, store);
    } else if (action === 'care') {
      const w = body.wearing, b = body.about;
      const both = (o) => !!o && head.IDS.every((id) => typeof o[id] === 'string');
      if (!both(w) || !both(b) || typeof body.news !== 'string') return json(400, { error: 'care_incomplete' });
      if (head.IDS.some((id) => w[id].length > CARE_MAX || b[id].length > CARE_MAX) || body.news.length > CARE_MAX) return json(400, { error: 'care_too_long' });
      const pick = (o) => { const out = {}; head.IDS.forEach((id) => { out[id] = clean(o[id], CARE_MAX); }); return out; };
      const p = (await head.panelGet(deps, store)) || {};
      await head.panelSet(Object.assign({}, p, { care: { wearing: pick(w), about: pick(b), news: clean(body.news, CARE_MAX), at: t } }), now, deps, store);
      if (head.careOf(await head.panelGet(deps, store)).at !== t) return json(502, { error: 'did_not_save' });      // read back, so "saved" is true
    } else if (action === 'pantry') {
      const name = clean(body.name, 60), same = (f) => f.name.toLowerCase() === name.toLowerCase();
      if (!name) return json(400, { error: 'food_name' });
      if (!['add', 'remove', 'give', 'back'].includes(body.op)) return json(400, { error: 'unknown_action' });
      const p = (await head.panelGet(deps, store)) || {};
      let list = head.pantryOf(p);
      const has = list.some(same);
      if (body.op === 'add') {
        if (has) return json(400, { error: 'food_there' });
        if (list.length >= PANTRY_MAX) return json(400, { error: 'pantry_full' });
        list.push({ name, out: false });
      } else if (body.op === 'remove') list = list.filter((f) => !same(f));
      else list = list.map((f) => (same(f) ? { name: f.name, out: body.op === 'give' } : f));
      await head.panelSet(Object.assign({}, p, { pantry: list }), now, deps, store);
      if (JSON.stringify(head.pantryOf(await head.panelGet(deps, store))) !== JSON.stringify(list)) return json(502, { error: 'did_not_save' });
    } else if (action === 'stop') {
      const r = await director('end');
      if (!r.ok && !/no fireside chat/i.test((r.body && r.body.error) || '')) return json(409, { error: 'chat_refused', detail: clean(r.body && r.body.error, 160) });
    } else if (action !== 'state') return json(400, { error: 'unknown_action' });

    if (!chat) { const r = await director('state'); chat = r.ok ? r.body : null; }
    const p = (await head.panelGet(deps, store)) || {};
    const up = (id) => !!((chat && chat.seats) || []).find((s) => s.id === id && s.alive);
    const people = PEOPLE.map((x) => Object.assign({ connected: up(x.id) }, x));
    const twins = [];
    for (const id of head.IDS) {
      const c = await head.companyGet(id, deps, store);
      const quiet = !!(c && c.on && t < Number(c.until || 0));
      twins.push({ id, name: NAMES[id], connected: up(id), quiet, quiet_until: quiet ? c.until : 0, volume: Number(p.volume && p.volume[id]) || 50 });
    }
    const topicOn = !!p.topic && t < Number(p.topic_until || 0);
    return json(200, { twins, people, care: head.careOf(p), pantry: head.pantryOf(p), topic: topicOn ? p.topic : '', topic_on: topicOn, topic_until: topicOn ? p.topic_until : 0, used: p.used || [], ideas: IDEAS, ideas_grown: IDEAS_GROWN,
      chat: chat ? { on: !!chat.on, ours: !!chat.home, living: !!chat.living, pair: chat.home ? chat.order || [] : [], topic: chat.topic || '', run: chat.run || 0, turns: chat.run_max || 0, why: chat.why || '', speaking: chat.cue ? chat.cue.name : '',
        lines: chat.home ? (chat.lines || []).map((l) => ({ who: l.seat === 'astro' ? NAMES.astro : l.who, text: l.text })) : [] } : null });
  } catch (e) {
    console.error('twin-panel: ' + String((e && e.message) || e).slice(0, 80));
    return json(502, { error: 'did_not_save' });
  }
};
exports._test = { IDEAS, IDEAS_GROWN, PEOPLE, TOPIC_MS };
