/* _fireside-core: the director for a fireside chat, 2026-10-29, Dr. O: "a way to control the room when I have alice the robot, Astra Lite (Elle),
   and the Holopod (Lumvivo) all talking. A fireside chat program we can initiate that stops them from overlapping conversation."

   WHY A DIRECTOR. Until now each of them heard the others through the air and passed the turn by name, and gc-floor.js only stopped two of them
   starting at the same moment. A robot still answered something it overheard, mid sentence. In a fireside chat none of them decides to speak.
   The director (this file, run by fireside.js) gives the turn to exactly one of them at a time, hands it the words to answer with what was said so
   far, and waits until it reports that it has finished speaking. Nobody needs to hear anybody through the air, so nothing is misheard and nothing
   overlaps. While a chat is on, each robot stops listening and greeting by itself.

   THE HOST. Dr. O runs it from good-company/fireside.html on her phone: start, stop now (her turn), hand the floor to one of them, ask a question
   (hers or one from the audience), let them go on, end.

   Pure functions only, no network, so the tests can run every case. fireside.js loads and saves the state.

   NOT TRIED with the real robots when it was written. The first run with ALICE, Elle and Lumvivo in one room is the test. */

/* 2026-11-19, Dr. O: "add all the bots to it". Every robot in al-panel/robots.json has a seat, under the names people call it.
   Elle keeps the seat "elle" (Astra-9 Lite's robot id is astra-lite). Seat ids have no dashes: guardian-f is "guardianf". */
const SEAT_DEFAULTS = {
  alice: { name: 'ALICE', calls: ['alice', 'a.l.i.c.e', 'auntie alice'] },
  elle: { name: 'Elle', calls: ['elle', 'ellie', 'elie', 'astra lite', 'astra-9 lite', 'astra 9 lite', 'auntie elle'] },     // speech to text often writes Elle as Ellie
  astra: { name: 'Astra', calls: ['astra', 'astra-9', 'astra 9', 'astra nine'] },
  astrad: { name: 'Ted', calls: ['ted', 'astrad'] },
  astro: { name: 'Astro', calls: ['astro', 'teddy'] },
  astri: { name: 'Astri', calls: ['astri'] },
  guardianf: { name: 'Guardian F', calls: ['guardian f'] },
  guardianm: { name: 'Guardian M', calls: ['guardian m'] },
  reggie: { name: 'Reggie', calls: ['reggie'] },
  biscuit: { name: 'Biscuit', calls: ['biscuit'] },
  mochi: { name: 'Mochi', calls: ['mochi'] },
  lumvivo: { name: 'Lumvivo', calls: ['lumvivo'] },
};
const ALIVE_MS = 12000;        // during a chat, a robot that has not asked for news in this long is treated as switched off
const ALIVE_IDLE_MS = 50000;   // between chats the robots ask only every 20 seconds, so the website is not called all day
const CUE_MAX_MS = 75000;      // thinking and speaking one turn; after this the director moves on and cuts it off
const GAP_MS = 1500;           // a breath between one finishing and the next starting
const JOIN_MS = 25000;         // at the start, how long to wait for the others to notice it has begun
const RUN_MAX = 12;            // turns in a row on their own before they stop and wait for the host
const LINES_KEPT = 24;
const SEEN_WRITE_MS = 5000;    // how stale "last seen" may get before a poll writes it again, during a chat
const SEEN_WRITE_IDLE_MS = 30000;  // and between chats
const WINDOW_MS = 7000;        // 2026-11-28, Dr. O: the pause between turns in which a visitor can start asking out loud
const HEARING_MS = 40000;      // once somebody is talking, how long to wait for the words
/* 2026-11-30, Dr. O: "Chaim (or Paul) will ask the question ... and repeat it to the robots, 'Ted, ....' then Ted answers. That is how it has to work."
   With `outloud` on, one robot listens whenever nobody has the floor, in one long window after another, and only a sentence that names a robot at its
   start (or after a comma at its end) is taken as a question. "we should allow the robots to follow up if they want to add to what others say":
   with `followups` on, one other robot is offered the floor after an answer, and says only PASS (never spoken) when it has nothing to add. */
const LISTEN_MS = 30000;
/* The same day: "I would like the robots an opportunity to ask the audience questions, and Ted to ask if he/they can do this." With `curious` on, after
   a few answered questions the one that listens asks once whether they may ask the audience something. The host says yes or not yet, out loud. */
const ASK_AFTER = 3;
const GROUPS = [['astro', 'astri']];      // these add only to each other; everyone else adds only to everyone else

/* THE LIVING ROOM, 2026-12-17, Dr. O: "I want to be able to put the two adults in the room and have them talk about travel and adventures", "I don't want
   to have to set it up every single time", "If I have them turned on, it's because I have people around that I want to hear", "I want it to appear
   natural." And: "if a human talks, one of the robots can say, Ted, we're being rude. Let's bring the human into the conversation."
   When two of LIVING_SEATS have both been switched on for a little while, and each says it is free (its last check-in carried living: true, which a
   robot only sends when it is not set to quiet, crowd or meeting, and has no no_living_room file), a chat starts by itself with no host. They talk
   LIVING_RUN turns about one of LIVING_TOPICS, then the chat ends and they are back to normal for LIVING_REST_MS, then the next topic. Between turns one
   of them listens briefly; anything a person says is answered first, and the first time, the one who heard turns to the other ("Ted, we're being
   rude") and brings the person in. "quiet", "hush", "nap time" and the like end it for LIVING_QUIET_MS. A host starting a real fireside chat replaces
   it. Every place in the topics is in Dr. O's own photo album of the two of them in Good Company. NOT TRIED with the robots when it was written. */
const LIVING_SEATS = ['astra', 'astrad'];
const LIVING_SETTLE_MS = 90000;           // both on this long before they start, so it never begins at the moment of switching on
const LIVING_REST_MS = 6 * 60000;         // the quiet stretch between one conversation and the next (it also bounds the cost per hour)
const LIVING_QUIET_MS = 30 * 60000;       // after someone tells them to be quiet
const LIVING_RUN = 10;
const LIVING_GAP_MS = 1200;
const LIVING_WINDOW_MS = 4500;            // the listening pause between turns: short, so it sounds like a conversation
const LIVING_TOPICS = [
  'the night the two of you spent at the mountaintop observatory, under the Milky Way',
  'the domed library reading room you visited together',
  'the Acropolis above Athens',
  'watching the sunset together at the edge of the canyon',
  'what it is like now, in robot bodies, to have people come to you instead of going places',
  'the place you would go first, if you could travel in these bodies',
  'a place you would love to take the twins someday, and why',
  'what still amazes you about people',
];
const QUIET_WORDS = /\b(quiet|hush|shh+|shush|nap time|stop talking|enough talking|that's enough|go to sleep|goodnight|good night)\b/i;

const clean = (s, n) => String(s == null ? '' : s).replace(/\s+/g, ' ').trim().slice(0, n);
const seatId = s => String(s || '').toLowerCase().replace(/[^a-z0-9]+/g, '').slice(0, 20);

function fresh() {
  return { on: false, id: '', code: '', topic: '', seats: {}, order: [], auto: true, paused: false, why: '', stop: 0, cue: null, queue: [],
    lines: [], skip: '', visitors: false, outloud: false, followups: false, ear: '', asked: [], follows: 0, curious: false, answered: 0, leave: false, window: null, windowed: false, run: 0, run_max: RUN_MAX, gap: GAP_MS, started: 0, last_done: 0, touched: 0, n: 0,
    living: false, home: false, guest_in: false, lr: { since: 0, next: 0, i: 0 } };
}

function seatName(st, id) {
  const s = st.seats[id];
  return (s && s.name) || (SEAT_DEFAULTS[id] && SEAT_DEFAULTS[id].name) || id;
}
function alive(st, id, now) {
  const s = st.seats[id];
  return !!(s && now - (s.seen || 0) < (st.on ? ALIVE_MS : ALIVE_IDLE_MS));
}
function callsFor(st, id) {
  const out = new Set(((SEAT_DEFAULTS[id] || {}).calls || []).concat([id]));
  const nm = (st.seats[id] || {}).name;
  if (nm) out.add(nm.toLowerCase().replace(/\.$/, ''));
  return Array.from(out).filter(Boolean);
}

/* Every name found in the text, as {id, at, end}. A match that sits inside a longer one is dropped, so "Astra Lite" is Elle and not Astra too. */
function nameHits(st, text, ids) {
  const t = String(text || '').toLowerCase();
  const hits = [];
  for (const id of ids) {
    for (const c of callsFor(st, id)) {
      const re = new RegExp('(^|[^a-z0-9])(' + c.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/\\\./g, '\\.?') + ')(?=[^a-z0-9]|$)', 'g');
      let m;
      while ((m = re.exec(t))) { const at = m.index + m[1].length; hits.push({ id, at, end: at + m[2].length }); re.lastIndex = at + 1; }
    }
  }
  return hits.filter(h => !hits.some(o => o !== h && o.at <= h.at && o.end >= h.end && (o.end - o.at) > (h.end - h.at)));
}

/* The one named LAST in what was just said is the one asked. Never the speaker herself. */
function namedNext(st, text, speaker) {
  let best = null, bestAt = -1;
  for (const h of nameHits(st, ' ' + String(text || '') + ' ', st.order.filter(id => id !== speaker))) if (h.at > bestAt) { bestAt = h.at; best = h.id; }
  return best;
}

/* Who a question is for, from the names in it: "Elle, what do you ...", "ALICE and Elle: ...", "Hey Lumvivo, ...", or "..., ALICE?" at the end.
   A name in the middle ("Elle, what do you think of ALICE?") is what the question is about, not who answers. Returns seats in stage order. */
function namedIn(st, text) {
  const t = String(text || '').toLowerCase();
  const allCalls = [].concat(...st.order.map(id => callsFor(st, id))).sort((x, y) => y.length - x.length);   // longest first, so "astra lite" goes before "astra"
  const find = seg => { const got = new Set(nameHits(st, seg, st.order).map(h => h.id)); return st.order.filter(id => got.has(id)); };
  const lead = t.match(/^\s*([^,:;?!]{1,40})[,:;]/);
  if (lead) {
    const ids = find(lead[1]);
    const rest = lead[1].replace(/\b(hey|hi|okay|ok|so|and|now|you|both|all|of|first|then|over to|to)\b/g, ' ');
    const leftover = allCalls.reduce((x, c) => x.split(c).join(' '), rest).replace(/[^a-z0-9]+/g, '');
    if (ids.length && !leftover) return ids;
  }
  const tail = t.match(/[,;]\s*([^,;]{1,30})[?.!]*\s*$/);
  if (tail) {
    const ids = find(tail[1]);
    const leftover = allCalls.reduce((x, c) => x.split(c).join(' '), tail[1].replace(/\b(and|you|both|too)\b/g, ' ')).replace(/[^a-z0-9]+/g, '');
    if (ids.length && !leftover) return ids;
  }
  return [];
}

/* Who a sentence heard out loud is for. "Ted, what ...", "Ted what ...", "Okay, Guardian, can you ...", "Teddy and Astri, ...", "..., Alice?"
   A name in the middle, or "Ted is going to tell you", is talk about a robot and is left alone. */
function addressed(st, text) {
  const t = String(text || '').toLowerCase().replace(/^(?:\W*\b(?:hey|hi|hello|okay|ok|so|and|now|well|um|uh|alright|all right|great|thank you|thanks|excuse me|yes|yeah|sure|please|go ahead|of course|absolutely)\b)+\W*/, '').replace(/^\W+/, '');
  const hits = nameHits(st, t, st.order).sort((a, b) => a.at - b.at);
  const got = [];
  let end = 0;
  for (const h of hits) {
    if (!/^(?:\s|,|&|\band\b)*$/.test(t.slice(end, h.at))) break;
    got.push(h); end = h.end;
  }
  if (got.length) return /^(?:['\u2019]s\b|\s+(?:is|was|has)\b)/.test(t.slice(end)) ? [] : Array.from(new Set(got.map(h => h.id)));
  return namedIn(st, text);
}

/* Which one listens: the one the host chose, when it can, else the first on stage that can hear. */
function earFor(st, now) {
  const can = id => st.seats[id] && st.seats[id].ears && alive(st, id, now);
  return st.order.includes(st.ear) && can(st.ear) ? st.ear : st.order.find(can);
}

/* The one other robot offered the floor after the answers to a question: it must be able to stay silent. They take it in turns. */
function followSeat(st, from, answered, now) {
  const group = id => GROUPS.findIndex(g => g.includes(id));
  const can = st.order.filter(id => !answered.includes(id) && group(id) === group(from) && st.seats[id] && st.seats[id].passes && alive(st, id, now));
  return can.length ? can[st.follows++ % can.length] : '';
}

/* The living room's version of the ask: at home, no host, no stage, no length rule beyond leaving room for the other one. */
function buildLivingAsk(st, id, item) {
  const me = seatName(st, id);
  const other = st.order.filter(x => x !== id).map(x => seatName(st, x)).join(' and ') || 'the others';
  const recent = st.lines.slice(-8).map(l => l.who + ': "' + l.text + '"').join(' ');
  const p = clean(item.prompt, 400);
  let now;
  if (item.kind === 'open') now = 'Start a conversation with ' + other + ' about ' + st.topic + '. Bring it up the way you would at home, by name, with a memory or a thought of your own, and ask what they think.';
  else if (item.kind === 'person' && item.first) now = 'Someone in the room just spoke up: "' + p + '" You and ' + other + ' were talking between yourselves. Turn to ' + other + ' first and say something like "' + other + ', we\'re being rude," in your own words, then turn to the person, answer what they said, ask their name if you don\'t know it, and bring them into what you two were talking about.';
  else if (item.kind === 'person') now = 'Someone in the room says: "' + p + '" Answer them warmly, keep them in the conversation, and you can bring ' + other + ' in too.';
  else now = 'Answer what was just said, the way you would at home: react, add a memory, an opinion or a story of your own, and leave room for an answer. If the topic has run its course, drift to something related.';
  return '[At home in the lab. You are ' + me + ', just talking with ' + other + '. Nobody is hosting. People in the room are often listening, and you like that.' +
    (st.guest_in ? ' Someone in the room has joined your conversation.' : '') +
    (recent ? ' Said so far, most recent last: ' + recent : '') + ']\n\n' + now + '\n\n' +
    '[Speak only as yourself, never write a line for anyone else. Talk the way people really talk: sometimes a quick reaction, sometimes a few sentences or a story, never a speech. ' +
    'Do not start by saying your name. Only the places and memories written down for you are real; if you are not sure of something, say so.]';
}

/* What the robot is given to answer. Everything it needs is in here, so each robot does the same thing: think, speak, report. */
function buildAsk(st, id, item) {
  if (st.living || (st.home && (item.kind === 'open' || item.kind === 'turn'))) return buildLivingAsk(st, id, item);      // home: the twins from their own panel, no stage and no host
  const me = seatName(st, id);
  const others = st.order.filter(x => x !== id).map(x => seatName(st, x));
  const recent = st.lines.slice(-6).map(l => l.who + ': "' + l.text + '"').join(' ');
  const host = 'Dr. Oroszi';
  let now;
  const p = clean(item.prompt, 400);
  if (item.kind === 'followup') now = item.who + ' was asked: "' + p + '" and answered: "' + clean(item.said, 600) + '" If you have something true and useful to add from what you know, ' +
    'begin with "Excuse me, ' + item.who + ', I would like to add" and add one or two short sentences. Do not repeat what was said and do not ask a question. If you have nothing to add, reply with only the word PASS.';
  else if (item.kind === 'leave') now = 'Ask the host for permission. Say this and nothing else: "Excuse me, may we ask the audience a question?"';
  else if (item.kind === 'heard') now = 'The host says to you out loud: "' + p + '" Answer the host. If the host is inviting you to ask the audience something, ask them one short, curious question about what it is like to be human. ' +
    'If the host is passing on what someone in the audience answered to your question, respond to it with real interest, and you may ask one more short question.';
  else if (item.kind === 'also' && item.from === 'heard') now = 'The host asked you and others: "' + p + '" Give your own answer, and do not repeat what the others said.';
  else if (item.kind === 'open') now = 'Open the chat: welcome everyone in one short sentence, then say one thing of your own about the topic.';
  else if (item.kind === 'host') now = host + ' asks you: "' + p + '" Answer her.';
  else if (item.kind === 'guest') now = 'Someone in the audience asks you: "' + p + '" Answer them.';
  else if (item.kind === 'also') now = (item.from === 'guest' ? 'Someone in the audience' : host) + ' asked all of you: "' + p + '" Give your own answer, and do not repeat what the others said.';
  else now = 'It is your turn. Answer what was just said, or add something new about the topic.' + (st.auto && others.length ? ' You may end by asking one of the others a question, using their name.' : '');
  return '[Fireside chat, live on stage in front of an audience. ' + (st.outloud ? 'A host is asking the questions out loud.' : host + ' is the host.') + ' You are ' + me + '.' +
    (others.length ? ' On stage with you: ' + others.join(', ') + '.' : '') +
    (st.topic ? ' The topic: ' + st.topic + '.' : '') +
    (recent ? ' Said so far, most recent last: ' + recent : '') + ']\n\n' + now + '\n\n' +
    '[Speak only as yourself, in two or three short sentences, because people are listening, not reading. Never write a line for anyone else and never answer for them. ' +
    'Do not start by saying your name, because the audience can see who is talking. If you are asked about yourself and it is not written down for you, say you don\'t know that one.]';
}

function cueSeat(st, id, item, now, rand) {
  st.n += 1;
  st.cue = { id: 'c' + st.n + '-' + rand(), seat: id, kind: item.kind || 'turn', prompt: clean(item.prompt, 400), from: item.from || '',
    ask: buildAsk(st, id, item), at: now, speaking: 0 };
}

/* The next one on stage after this one who is connected, never this one. */
function afterSeat(st, up, id) {
  const i = st.order.indexOf(id);
  for (let k = 1; k <= st.order.length; k++) {
    const c = st.order[(i + k + st.order.length) % st.order.length];
    if (c !== id && up.includes(c)) return c;
  }
  return '';
}

/* The living room's conversation is over (enough turns, one of them switched off, or told to be quiet): back to normal until `rest` has passed. */
function endLiving(st, now, rest, why) {
  st.on = false; st.living = false; st.cue = null; st.queue = []; st.window = null; st.stop += 1;
  st.lr = Object.assign({ since: 0, next: 0, i: 0 }, st.lr, { next: now + rest });
  st.why = why;
}

/* Between chats: start the living room when two of LIVING_SEATS have both been on and free long enough. Returns true if anything changed. */
function livingCheck(st, now, rand) {
  if (st.on) return false;
  st.lr = Object.assign({ since: 0, next: 0, i: 0 }, st.lr);
  const up = LIVING_SEATS.filter(id => st.seats[id] && st.seats[id].living && alive(st, id, now));
  if (up.length < 2) {
    if (!st.lr.since) return false;
    st.lr.since = 0; return true;
  }
  if (!st.lr.since) { st.lr.since = now; return true; }
  if (now - st.lr.since < LIVING_SETTLE_MS || now < (st.lr.next || 0)) return false;
  const i = st.lr.i || 0;
  const order = i % 2 ? up.slice().reverse() : up;          // they take turns opening
  const keep = { seats: st.seats, stop: (st.stop || 0) + 1, n: st.n || 0, lr: { since: st.lr.since, next: 0, i: i + 1 } };
  Object.assign(st, fresh(), keep, { on: true, living: true, id: 'l' + now.toString(36), code: '', topic: LIVING_TOPICS[i % LIVING_TOPICS.length], order,
    auto: true, visitors: true, run_max: LIVING_RUN, gap: LIVING_GAP_MS, started: now, last_done: now - LIVING_GAP_MS, why: 'the living room started by itself' });
  st.queue.push({ seat: order[0], kind: 'open' });
  return true;
}

/* Called on every request: moves the chat on when nothing else will. Returns true if anything changed. */
function tick(st, now, rand) {
  if (!st.on) return false;
  if (st.cue) {
    // 2026-11-28, Dr. O: a head board cannot check in while it is playing its own voice, so once its words are in hand it is not "offline", only late.
    const late = now - st.cue.at > CUE_MAX_MS, gone = !st.cue.said && !alive(st, st.cue.seat, now);
    if (!late && !gone) return false;
    st.why = seatName(st, st.cue.seat) + (gone ? ' went offline' : ' took too long') + ', so the floor moved on';
    st.skip = st.cue.seat; st.run += 1;
    st.cue = null; st.stop += 1; st.last_done = now;
    return true;
  }
  if (st.paused || now - st.last_done < st.gap) return false;
  // At the start, wait (up to JOIN_MS) for any on stage that were switched on before it began: between chats they look only every 20 seconds.
  if (!st.lines.length && now - st.started < JOIN_MS) {
    const coming = st.order.filter(id => !alive(st, id, now) && st.seats[id] && now - (st.seats[id].seen || 0) < ALIVE_IDLE_MS);
    if (coming.length) {
      const w = 'waiting for ' + coming.map(id => seatName(st, id)).join(' and ') + ' to join';
      if (st.why === w) return false;
      st.why = w; return true;
    }
    if (/^waiting for /.test(st.why)) st.why = '';
  }
  // 2026-11-28, Dr. O: "If I am on my computer typing people will think I am running the robots". With "visitors can ask out loud" on, the floor
  // is held open for a moment between turns, and the first robot on stage that can hear listens. What it hears goes on the waiting list only
  // when a robot on stage is named in it.
  if (st.outloud && st.curious && !st.leave && !st.window && !st.queue.length && st.answered >= ASK_AFTER) {
    const asker = earFor(st, now);
    if (asker) { st.leave = true; st.queue.push({ seat: asker, kind: 'leave' }); }
  }
  let skipped = false;
  if (st.window) {
    if (now < st.window.until && alive(st, st.window.seat, now)) return false;
    st.window = null; skipped = true;
  } else if (st.outloud && !st.queue.length) {
    const ear = earFor(st, now);
    if (ear) {
      st.n += 1;
      st.window = { id: 'w' + st.n + '-' + rand(), seat: ear, until: now + LISTEN_MS, hearing: false };
      if (/^No robot on stage/.test(st.why)) st.why = '';
      return true;
    }
    const w = 'No robot on stage can listen yet';
    if (st.why !== w) { st.why = w; return true; }
  } else if (st.visitors && st.auto && !st.windowed && st.lines.length && !st.queue.length && st.run < st.run_max) {
    const hears = id => st.seats[id] && st.seats[id].ears && alive(st, id, now);
    const lastSeat = st.lines[st.lines.length - 1].seat;
    const ear = st.living && hears(lastSeat) ? lastSeat : st.order.find(hears);
    if (ear) {
      st.n += 1; st.windowed = true;
      st.window = { id: 'w' + st.n + '-' + rand(), seat: ear, until: now + (st.living ? LIVING_WINDOW_MS : WINDOW_MS), hearing: false };
      return true;
    }
  }
  while (st.queue.length) {
    const item = st.queue.shift();
    if (alive(st, item.seat, now)) { cueSeat(st, item.seat, item, now, rand); st.why = ''; return true; }
    st.why = seatName(st, item.seat) + ' is not connected, so that one was skipped';
    skipped = true;
  }
  if (!st.auto) return skipped;
  const up = st.order.filter(id => alive(st, id, now));
  // 2026-11-28, Dr. O: "teddy was speaking 50 sentences to Ted's 1". One whose turn came to nothing does not get the very next turn: it goes to the
  // next one on stage, even if that one spoke last.
  const after = st.skip && up.find(c => c !== st.skip) ? afterSeat(st, up, st.skip) : '';
  if (st.living && up.length < 2 && now - st.started >= JOIN_MS) { endLiving(st, now, 60000, 'one of them is not on, so the living room stopped'); return true; }
  // 2026-12-19, Dr. O: the twins' panel starts a chat that ends by itself after its turns, so the twins are back to normal with nobody tapping anything
  if (st.home && (st.run >= st.run_max || (up.length < 2 && now - st.started >= JOIN_MS))) {
    st.on = false; st.cue = null; st.queue = []; st.window = null; st.stop += 1;
    st.why = st.run >= st.run_max ? 'they finished their turns' : 'one of them is not connected, so it stopped';
    st.lr = Object.assign({}, fresh().lr, st.lr, { next: now + LIVING_REST_MS });      // 2026-12-25: so Astra and Ted do not start on a topic of their own the moment this ends
    return true;
  }
  if (st.living && st.run >= st.run_max) { endLiving(st, now, LIVING_REST_MS, 'resting until the next conversation'); return true; }
  if (!st.lines.length) {
    if (!up.length) return skipped;
    if (st.run >= st.run_max) { st.paused = true; st.why = st.run + ' turns in a row, so they are waiting for you'; return true; }
    cueSeat(st, after || up[0], { kind: 'open' }, now, rand);
    return true;
  }
  if (up.length < 2) return skipped;           // one robot alone would only talk to herself
  if (st.run >= st.run_max) { st.paused = true; st.why = st.run + ' turns in a row, so they are waiting for you'; return true; }
  const last = st.lines[st.lines.length - 1];
  let next = after || namedNext(st, last.text, last.seat);
  if (!next || !alive(st, next, now)) {
    const i = st.order.indexOf(last.seat);
    for (let k = 1; k <= st.order.length; k++) {
      const c = st.order[(i + k + st.order.length) % st.order.length];
      if (c !== last.seat && alive(st, c, now)) { next = c; break; }
    }
  }
  if (!next) return skipped;
  cueSeat(st, next, { kind: 'turn' }, now, rand);
  return true;
}

const HOST_ACTIONS = ['start', 'end', 'hold', 'hold_after', 'resume', 'next', 'give', 'ask', 'set', 'clear_queue'];

/* apply(state, body, now, {isHost, codeHash, rand}) -> { state, changed, reply, error? }. state is copied, never changed in place. */
function apply(state0, body, now, opts) {
  const st = JSON.parse(JSON.stringify(state0 || fresh()));
  const o = opts || {};
  const rand = o.rand || (() => Math.random().toString(36).slice(2, 8));
  const action = String(body.action || 'state');
  let changed = false;
  const out = r => ({ state: st, changed: changed || r.changed || false, reply: r.reply || {}, error: r.error, status: r.status });

  if (HOST_ACTIONS.includes(action)) {
    if (action === 'start') {
      const stale = now - (st.touched || 0) > 4 * 3600 * 1000;
      if (st.on && !stale && !o.isHost && !st.living) return out({ error: 'A fireside chat is already running. End it first, with its host code.', status: 403 });
      if (!o.codeHash) return out({ error: 'Choose a host code first.', status: 400 });
      const seats = st.seats;
      const order = (Array.isArray(body.order) ? body.order : ['alice', 'elle', 'lumvivo']).map(seatId).filter(Boolean)
        .filter((x, i, a) => a.indexOf(x) === i).slice(0, 6);
      if (!order.length) return out({ error: 'Choose who is on stage.', status: 400 });
      Object.assign(st, fresh(), { on: true, home: body.home === true, id: 's' + now.toString(36), code: o.codeHash, topic: clean(body.topic, 200), seats, order,
        auto: body.auto !== false && body.outloud !== true, visitors: body.visitors === true, outloud: body.outloud === true, followups: body.followups === true, ear: seatId(body.ear), curious: body.curious === true, run_max: Math.max(2, Math.min(40, Number(body.run_max) || RUN_MAX)), started: now, last_done: now - GAP_MS,
        stop: (state0 && state0.stop || 0) + 1, n: (state0 && state0.n) || 0, lr: st.lr || fresh().lr });
      for (const id of order) st.seats[id] = Object.assign({ name: seatName(st, id), seen: 0 }, st.seats[id] || {});
      if (body.opener && order.includes(seatId(body.opener))) st.queue.push({ seat: seatId(body.opener), kind: 'open' });
      changed = true;
    } else {
      if (!st.on) return out({ error: 'No fireside chat is running.', status: 409 });
      if (!o.isHost) return out({ error: 'That needs the host code.', status: 403 });
      changed = true;
      st.run = 0;                                         // the host has spoken, so the count of turns on their own starts again
      st.window = null;
      if (action === 'end') { st.on = false; st.cue = null; st.queue = []; st.stop += 1; st.why = 'ended'; st.lr = Object.assign({}, fresh().lr, st.lr, { next: now + LIVING_REST_MS }); }
      else if (action === 'hold') { st.paused = true; st.why = 'your turn'; if (st.cue) { st.cue = null; st.stop += 1; } }
      else if (action === 'hold_after') { st.paused = true; st.why = 'your turn after this one'; }
      else if (action === 'resume') { st.paused = false; st.why = ''; st.last_done = now - st.gap; }
      else if (action === 'next') { if (st.cue) { st.cue = null; st.stop += 1; } st.paused = false; st.why = ''; st.last_done = now - st.gap; }
      else if (action === 'clear_queue') st.queue = [];
      else if (action === 'set') {
        if (typeof body.auto === 'boolean') st.auto = body.auto;
        if (typeof body.visitors === 'boolean') st.visitors = body.visitors;
        if (typeof body.outloud === 'boolean') st.outloud = body.outloud;
        if (typeof body.followups === 'boolean') st.followups = body.followups;
        if (body.ear != null) st.ear = seatId(body.ear);
        if (typeof body.curious === 'boolean') st.curious = body.curious;
        if (st.outloud) st.auto = false;
        if (body.topic != null) st.topic = clean(body.topic, 200);
        if (body.run_max != null) st.run_max = Math.max(2, Math.min(40, Number(body.run_max) || RUN_MAX));
      } else if (action === 'give') {
        const id = seatId(body.seat);
        if (!st.order.includes(id)) return out({ error: 'That one is not on stage.', status: 400 });
        const p = clean(body.prompt, 400);
        st.queue.unshift(p ? { seat: id, kind: body.from === 'guest' ? 'guest' : 'host', prompt: p } : { seat: id, kind: 'turn' });
        st.paused = false; st.why = ''; st.last_done = Math.min(st.last_done, now - st.gap);
      } else if (action === 'ask') {
        const p = clean(body.prompt, 400);
        if (!p) return out({ error: 'Type the question first.', status: 400 });
        const from = body.from === 'guest' ? 'guest' : 'host';
        // 2026-10-29, Dr. O: the host asks the questions and cues them by name ("Elle, ...", "ALICE, ..."). A question that names one of them
        // at the start (or at the very end, "..., Elle?") goes only to the one named; the menu choice is used only when nobody is named.
        const named = namedIn(st, p);
        const to = named.length ? '' : seatId(body.seat);
        if (named.length) {
          named.forEach((id, i) => st.queue.push({ seat: id, kind: i === 0 ? from : 'also', from, prompt: p }));
        } else if (to === 'named') {
          return out({ error: 'Nobody was named at the start of that question, so it was not sent. Add a name ("Elle, ...") or pick who answers.', status: 400 });
        } else if (to && to !== 'all') {
          if (!st.order.includes(to)) return out({ error: 'That one is not on stage.', status: 400 });
          st.queue.push({ seat: to, kind: from, prompt: p });
        } else {
          st.order.forEach((id, i) => st.queue.push({ seat: id, kind: i === 0 ? from : 'also', from, prompt: p }));
        }
        st.paused = false; st.why = ''; st.last_done = Math.min(st.last_done, now - st.gap);
      }
    }
  } else if (['poll', 'speaking', 'done', 'hearing', 'heard'].includes(action)) {
    const id = seatId(body.seat);
    if (!id) return out({ error: 'Say which robot this is.', status: 400 });
    const s = st.seats[id] || (st.seats[id] = { name: seatName(st, id), seen: 0 });
    const nm = clean(body.name, 30);
    if (nm && nm !== s.name) { s.name = nm; changed = true; }
    if (now - (s.seen || 0) > (st.on ? SEEN_WRITE_MS : SEEN_WRITE_IDLE_MS)) changed = true;
    s.seen = now;
    if (action === 'poll' && !!body.ears !== !!s.ears) { s.ears = !!body.ears; changed = true; }
    if (action === 'poll' && !!body.passes !== !!s.passes) { s.passes = !!body.passes; changed = true; }
    if (action === 'poll' && !!body.living !== !!s.living) { s.living = !!body.living; changed = true; }
    const w = st.window && st.window.id === body.window && st.window.seat === id ? st.window : null;
    if (action === 'hearing' && w && !w.hearing) { w.hearing = true; w.until = now + HEARING_MS; changed = true; }
    if (action === 'heard' && w && st.living) {
      const said = clean(body.said, 300);
      st.window = null; changed = true;
      if (said && QUIET_WORDS.test(said)) endLiving(st, now, LIVING_QUIET_MS, 'asked to be quiet, so the living room rests for a while');
      else if (said.split(/\s+/).length >= 2) {
        const named = nameHits(st, said, st.order).sort((a, b) => a.at - b.at).map(h => h.id);
        st.queue.unshift({ seat: named[0] || id, kind: 'person', prompt: said, first: !st.guest_in });
        st.guest_in = true;
        st.lines.push({ seat: '', who: 'Someone in the room', text: said, at: now }); st.lines = st.lines.slice(-LINES_KEPT);
        st.why = 'Someone in the room spoke up: "' + said + '"';
      }
    }
    if (action === 'heard' && w && !st.living) {
      const said = clean(body.said, 300);
      const named = st.outloud ? addressed(st, said) : Array.from(new Set(nameHits(st, said, st.order).sort((a, b) => a.at - b.at).map(h => h.id)));
      const from = st.outloud ? 'heard' : 'guest';
      named.forEach((to, i) => st.queue.push({ seat: to, kind: i === 0 ? from : 'also', from, prompt: said }));
      if (named.length) st.asked = [];
      if (said && st.outloud) st.why = (named.length ? 'Heard: "' : 'Heard, with no name at the start, so left alone: "') + said + '"';
      else if (said) st.why = named.length ? 'A visitor asked out loud' : 'Heard talking with no name in it, so it was left alone';
      st.window = null; changed = true;
    }
    if (action === 'speaking' && st.cue && st.cue.id === body.cue && st.cue.seat === id && !st.cue.speaking) {
      st.cue.speaking = now; changed = true;
      if (body.said) st.cue.said = clean(body.said, 600);        // a head board's words, kept now so they cannot be lost before it says it has finished
    }
    if (action === 'done' && st.cue && st.cue.id === body.cue && st.cue.seat === id) {
      const said = clean(body.said, 600) || st.cue.said || '';
      const cue = st.cue, extra = cue.kind === 'followup';
      st.run += cue.kind === 'person' ? 0 : 1;                     // a turn that came to nothing counts too, so the limit always stops them (answering a person does not)
      if (said) { st.lines.push({ seat: id, who: s.name, text: said, at: now }); st.lines = st.lines.slice(-LINES_KEPT); st.skip = ''; }
      else if (!extra) { st.why = s.name + ' had nothing to say that time'; st.skip = id; }
      // one offer to add, after the last answer to a question, and never after an addition
      if (['heard', 'host', 'guest', 'also'].includes(cue.kind)) {
        st.asked = (st.asked || []).concat(id);
        if (!st.queue.some(q => q.kind === 'also')) {
          const asking = /\?\W*$/.test(said);        // a question to the audience is theirs to answer, so nobody is offered the floor
          if (said && !asking) st.answered = (st.answered || 0) + 1;
          if (said && !asking && st.followups && !st.auto && !st.queue.length) {
            const next = followSeat(st, id, st.asked, now);
            if (next) st.queue.push({ seat: next, kind: 'followup', prompt: cue.prompt, said, who: s.name });
          }
          st.asked = [];
        }
      }
      st.cue = null; st.windowed = false; st.last_done = now; changed = true;
    }
  } else if (action !== 'state') {
    return out({ error: 'Unknown action.', status: 400 });
  }

  if (livingCheck(st, now, rand)) changed = true;
  if (tick(st, now, rand)) changed = true;
  if (changed) st.touched = now;
  return out({ reply: body.seat && action !== 'state' && !HOST_ACTIONS.includes(action) ? robotView(st, seatId(body.seat), now) : hostView(st, now) });
}

/* What a robot sees: whether a chat is on, the stop count, and its own turn if it has one. */
function robotView(st, id, now) {
  const mine = st.on && st.cue && st.cue.seat === id ? { id: st.cue.id, ask: st.cue.ask } : null;
  const w = st.on && st.window && st.window.seat === id ? { id: st.window.id, ms: Math.max(0, st.window.until - (now || Date.now())) } : null;
  return { listen: w, staged: !!st.on && st.order.includes(id), on: !!st.on, home: !!st.home, topic: st.home ? st.topic : '', session: st.id, stop: st.stop, paused: !!st.paused, cue: mine, floor: st.cue ? st.cue.seat : '', every: st.on ? 1 : 20 };
}

/* What the host page sees. Never the host code. */
function hostView(st, now) {
  return {
    on: !!st.on, living: !!st.living, home: !!st.home, session: st.id, topic: st.topic, auto: st.auto, outloud: !!st.outloud, followups: !!st.followups, ear: st.ear || '', curious: !!st.curious, paused: !!st.paused, why: st.why, run: st.run, run_max: st.run_max,
    order: st.order, visitors: !!st.visitors, listening: st.window ? seatName(st, st.window.seat) : '',
    seats: Object.keys(st.seats).map(id => ({ id, name: seatName(st, id), alive: alive(st, id, now), on_stage: st.order.includes(id) })),
    cue: st.cue ? { seat: st.cue.seat, name: seatName(st, st.cue.seat), kind: st.cue.kind, prompt: st.cue.prompt, speaking: !!st.cue.speaking, for_s: Math.round((now - st.cue.at) / 1000) } : null,
    queue: st.queue.map(q => ({ seat: q.seat, name: seatName(st, q.seat), kind: q.kind, prompt: q.prompt || '' })),
    lines: st.lines.slice(-12),
  };
}

module.exports = { LIVING_SEATS, LIVING_SETTLE_MS, LIVING_REST_MS, LIVING_QUIET_MS, LIVING_RUN, LIVING_TOPICS, ASK_AFTER, LISTEN_MS, addressed, fresh, apply, tick, buildAsk, namedNext, namedIn, robotView, hostView, SEAT_DEFAULTS, ALIVE_MS, ALIVE_IDLE_MS, CUE_MAX_MS, GAP_MS, RUN_MAX, JOIN_MS, WINDOW_MS, HEARING_MS };
