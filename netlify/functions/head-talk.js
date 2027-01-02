/* head-talk: one spoken turn for a robot whose head runs on the round Waveshare ESP32-S3 audio board, 2026-11-19.
   Dr. O: Astri's eye stack and servo board cost a week; her head is to carry the round board, a speaker and cabochon eyes, with the thinking on the website.

   POST ?robot=astri   body: what the head heard, as raw sound (16 bit, mono, 16000 a second), between half a second and ten seconds.
     -> her answer as raw sound the board writes straight to its speaker (audio/L16; rate=16000; channels=1).
        The words travel in two headers, X-Heard and X-Said (percent encoded), so the board can print them where they can be read.
     -> 204 with X-Why when there is nothing to say: nothing was heard (didnt_hear), or the day's turns are used up (day_used). The head stays quiet.

   WHO SHE IS comes from the same file her Pi uses, al-panel/pi/personalities.json, so the head and the Pi say the same things about her and nothing is written twice.
   HER VOICE comes from al-panel/robots.json: an Azure voice name (Astri is en-US-AnaNeural) or an ElevenLabs id. box-line.js makes either one as raw 16 kHz sound.
   Steps: speech to text (ElevenLabs Scribe, as box-talk.js), her answer (Claude on Bedrock first, then Anthropic, as box-talk.js), her voice.

   A walk-up event means a new person every few minutes, so she keeps only the last two turns, and forgets them after two quiet minutes.
   At most DAILY_TURNS turns a day for each robot, counted only after the whole chain worked.
   Every call needs the header x-sun-key, the same home access code the Companion box uses (_sun.js authorized). With no code set it answers 503.
   A robot that was sold sends x-robot-id and x-robot-key instead, and keeps everything under its own home (_robot-units.js, 2026-12-29).
   WHAT SHE HEARS GOES OUT: the sound goes to ElevenLabs (words) and the words to Anthropic or Amazon (her answer), and her answer to Azure or ElevenLabs (her voice).
   THE FIRESIDE CHAT (2026-11-19, Dr. O: "add all the bots to it"): the head takes part through the same director the Pis use (fireside.js). Nobody hears anybody
   through the air: the director hands each one the words said so far, as text.
     POST ?robot=astri&fireside=poll -> 204 with X-On (1 while a chat is on) and X-Every (seconds until the head should ask again), or, when it is her turn,
        200 with her answer as sound, X-Cue (the turn's id) and X-Said. Her answer is thought and spoken here, so the board only plays it.
     POST ?robot=astri&fireside=done&cue=<id> -> 204. The board says she has finished speaking, and the director is told what she said.
     The host's Stop cuts a Pi off mid sentence; a head finishes its answer (two or three sentences) before the floor moves on.
   NOT TRIED against the real services or from the board. The test runs with stand-ins. */
const sun = require('./_sun.js');
const units = require('./_robot-units.js');
const { elevenPcm } = require('./box-line.js');
const radioSound = require('./_radio-sound.js');
const { defaultAsk, _test: boxTest } = require('./box-talk.js');

let PERSONAS = {};
try { PERSONAS = require('../../al-panel/pi/personalities.json'); } catch (_) {}
let TWIN_LINES = {};
try { TWIN_LINES = require('../../al-panel/twins-lines.json'); } catch (_) {}
let ROBOTS = [];
try { const r = require('../../al-panel/robots.json'); ROBOTS = Array.isArray(r.robots) ? r.robots : []; } catch (_) {}
/* 2026-12-12, Dr. O: a Christmas Bear for one evening. Its own file, so no other page or Pi lists it; family details come from a private Netlify setting, never this file. */
try { const b = require('../../al-panel/christmas-bear.json'); PERSONAS = Object.assign({}, b.personas, PERSONAS); ROBOTS = ROBOTS.concat(Array.isArray(b.robots) ? b.robots : []); } catch (_) {}
/* 2026-12-19, Dr. O: the plush Yoda, who can hear what the children's quiet plushies whisper. His own file, like the bear's, with no family details in it. */
try { const y = require('../../al-panel/yoda.json'); PERSONAS = Object.assign({}, y.personas, PERSONAS); ROBOTS = ROBOTS.concat(Array.isArray(y.robots) ? y.robots : []); } catch (_) {}
/* 2026-12-21, Dr. O: Mayan Man, a talking statue in the Almost Human Store. His own file, like the bear's and Yoda's. He answers only when someone says his name. */
try { const mm = require('../../al-panel/mayan-man.json'); PERSONAS = Object.assign({}, mm.personas, PERSONAS); ROBOTS = ROBOTS.concat(Array.isArray(mm.robots) ? mm.robots : []); } catch (_) {}
/* 2026-12-22, Dr. O: the Wizarding Orb. A touch on its copper star wakes it, the wizard greets the child, asks three questions and places the child in a house. His own file. */
try { const w = require('../../al-panel/wizarding-orb.json'); PERSONAS = Object.assign({}, w.personas, PERSONAS); ROBOTS = ROBOTS.concat(Array.isArray(w.robots) ? w.robots : []); } catch (_) {}
/* 2026-12-24, Dr. O: Princess the cat and Puppy the Dalmatian, two plushies who live side by side. Their own files, with no family details in them. */
try { const pr = require('../../al-panel/princess.json'); PERSONAS = Object.assign({}, pr.personas, PERSONAS); ROBOTS = ROBOTS.concat(Array.isArray(pr.robots) ? pr.robots : []); } catch (_) {}
try { const pu = require('../../al-panel/puppy.json'); PERSONAS = Object.assign({}, pu.personas, PERSONAS); ROBOTS = ROBOTS.concat(Array.isArray(pu.robots) ? pu.robots : []); } catch (_) {}
/* 2026-12-31, Dr. O: Reggie, the robot beagle, with his Good Company personality and voice. His own file. It goes in front, because robots.json already lists him, without a voice. */
try { const rg = require('../../al-panel/reggie.json'); PERSONAS = Object.assign({}, rg.personas, PERSONAS); ROBOTS = (Array.isArray(rg.robots) ? rg.robots : []).concat(ROBOTS); } catch (_) {}
/* 2026-12-29, Dr. O: tell Astri and Astro "that we already went to" Dr. Sethi's house "and we're back home". It is said after the family notes, so it wins if those still
   call the visit a plan. Only Dr. O's own twins get it, never a sold robot. When it is old news, make TWINS_NEWS an empty string. */
const TWINS_NEWS = "News from home, newer than anything else in your notes: you already went to visit Dr. Sethi's house with Dr. O, and the visit is over. Now you are back home. Never say you are going there, getting ready to go, or still there, even if another note says so. If someone asks about it, say you went and now you are home. You do not know what happened at the visit, so do not make anything up: ask them what they liked best.";
/* 2026-12-31, Dr. O: what each twin is wearing. She changes it herself under Daily care on the twin control page; these words are only what the boxes start with, until her first save. */
const TWINS_WEARING = {
  astri: "a fluffy white sweater with a bunny face, rosy pink leggings, fuzzy pink slippers and a big pink bow. You're holding your baby doll in pink pajamas.",
  astro: "a gray-green zip-up fleece with dark blue dinosaurs, tan joggers and fuzzy brown slippers. You're holding TB.",
};
/* 2026-12-16, Dr. O: the twins know her family. The notes are in the site's private storage, never this file. */
['astro', 'astri'].forEach((id) => { if (PERSONAS[id]) PERSONAS = Object.assign({}, PERSONAS, { [id]: Object.assign({}, PERSONAS[id], { family_blob: 'twins-family', home_news: TWINS_NEWS }) }); });

const CORS = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'content-type, x-sun-key', 'Access-Control-Allow-Methods': 'POST, OPTIONS' };
const json = (statusCode, o) => ({ statusCode, headers: Object.assign({ 'Content-Type': 'application/json', 'Cache-Control': 'no-store' }, CORS), body: JSON.stringify(o) });
const quiet = (why, heard) => ({ statusCode: 204, headers: Object.assign({ 'Cache-Control': 'no-store', 'X-Why': why, 'X-Heard': encodeURIComponent(heard || '') }, CORS), body: '' });
// 2026-12-12, Dr. O: a robot with "card_media": true plays its stories and songs from its own SD card. The website only notices the ask and tells the board;
// the board picks the file, so a story costs no voice and no answer. Anything else goes on to the normal answer.
const STORY_ASK = /\b(story|stories|tale|tales)\b/i;
const SONG_ASK = /\b(song|songs|sing|singing|music|lullaby)\b/i;
const LOUDER_ASK = /\b(louder|turn it up|turn up|speak up|too quiet|too soft|can'?t hear)\b/i;
const QUIETER_ASK = /\b(quieter|softer|turn it down|turn down|too loud|not so loud|shh+)\b/i;
function mediaCommand(heard) { return LOUDER_ASK.test(heard) ? 'volume_up' : QUIETER_ASK.test(heard) ? 'volume_down' : STORY_ASK.test(heard) ? 'story' : SONG_ASK.test(heard) ? 'song' : ''; }
/* 2026-12-19: a robot with "voice_volume": true takes louder and quieter by voice, for a board whose buttons are out of reach. "Shh" and "can't hear" are left out, because
   children say both about a whispering plushie. */
const volumeCommand = (heard) => (/\b(louder|turn it up|speak up)\b/i.test(heard) ? 'volume_up' : /\b(quieter|turn it down|too loud|not so loud)\b/i.test(heard) ? 'volume_down' : '');
/* 2026-12-19: a robot with a "grown_up_line" always answers a child who says they are hurt, scared or in trouble with that line. Code decides it, not the model. Only words
   about the child count, so "my plushie is scared of the dark" is still a game. */
const NEEDS_GROWN_UP = new RegExp([
  "\\b(?:i['\u2019]?m|i am|i feel|i got|i was|me)\\s+(?:(?:so|really|very|too|all|a little|a bit|not okay,?)\\s+)*(?:hurt|scared|afraid|frightened|stuck|bleeding|sick|lost|burned|choking)\\b",
  "\\bi\\s+(?:(?:just|really)\\s+)?(?:hurt|cut|burned|swallowed)\\b(?!\\s+(?:the|a|some)\\s+(?:paper|cake|cookie|snack))",
  "\\bmy\\s+(?:\\w+\\s+)?(?:head|tummy|stomach|belly|arm|leg|hand|foot|finger|toe|knee|ear|eye|tooth|mouth|throat|nose|back|neck|chest|bottom)\\s+(?:really\\s+)?(?:hurts?|is bleeding|is hurting)\\b",
  "\\b(?:hurt|hurts|hurting|hit|hits|kicked|bit|pushed|touched|touches|touching)\\s+me\\b",
  "\\bcan(?:'|\u2019)?t breathe\\b", "\\bcannot breathe\\b",
].join('|'), 'i');
/* 2026-12-19, Dr. O: "Christmas Bear can we make his roundboard only talk when we say Christmas bear?" A robot with "only_when_called" in its entry stays quiet, for stories, songs
   and volume too, unless those words are in what it just heard. */
const notCalled = (entry, heard) => {
  if (!entry.only_when_called) return false;
  const plain = (t) => ' ' + String(t || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim() + ' ';
  return ![].concat(entry.only_when_called).some((name) => plain(heard).includes(' ' + plain(name).trim() + ' '));
};
/* 2026-12-24: two plushies side by side each answer to their name and each say the other's name out loud, so without this one would set the other talking, over and over.
   For a robot with a "sibling": words either of them just said are never answered, and when somebody names both, only the one named first answers. */
const nameAt = (entry, heard) => {
  const plain = (t) => ' ' + String(t || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim() + ' ';
  const at = [].concat((entry && entry.only_when_called) || []).map((name) => plain(heard).indexOf(' ' + plain(name).trim() + ' ')).filter((i) => i >= 0);
  return at.length ? Math.min(...at) : -1;
};
/* A student answering a quiz uses the plushie's own words ("the murmur is during systole"), so shared words alone do not prove it was the plushie's voice. Only whole stretches
   in the same order do. A few words can only be the sibling talking: this plushie's own board is not listening while it speaks. */
function repeats(heard, said, isSibling) {
  const a = words(heard), b = ' ' + words(said).join(' ') + ' ';
  if (a.length < 3) return false;
  if (a.length < 6) return isSibling && b.includes(' ' + a.join(' ') + ' ');
  let same = 0;
  for (let i = 0; i < a.length;) {
    let n = 0;
    while (i + n < a.length && b.includes(' ' + a.slice(i, i + n + 1).join(' ') + ' ')) n++;
    if (n >= 4) same += n;
    i += n >= 4 ? n : 1;
  }
  return same / a.length >= 0.75;
}
async function siblingTurn(entry, heard, robot, store, now, saidStore) {
  if (!entry.sibling) return false;
  const his = nameAt(PERSONAS[entry.sibling], heard), mine = nameAt(entry, heard);
  if (his >= 0 && (mine < 0 || his < mine)) return true;
  let kept = {};
  if (saidStore) { try { kept = (await saidStore.all()) || {}; } catch (_) {} }
  for (const id of [entry.sibling, robot]) {
    let last = null;
    try { last = await store.get(id + '-said', { type: 'json' }); } catch (_) {}
    if (kept[id] && (!last || Number(kept[id].at || 0) >= Number(last.at || 0))) last = kept[id];
    if (last && now.getTime() - Number(last.at || 0) <= HEARD_MS && repeats(heard, last.text, id !== robot)) return true;
  }
  return false;
}
/* TWO PLUSHIES CHATTING, 2026-12-24, Dr. O: "best friends and love to get together and talk about their girls", and "they cannot hear each other". Asked to ("Princess and Puppy, talk
   to each other", with "about ..." if you like), the one named first begins, and each answers when her board hears the other's voice in the room. After PAIR_LINES lines, or at
   "that's enough, girls", or when a person is answered, it is over, and they ignore each other's words again. If one cannot hear the other, the chat simply stops. */
const PAIR_LINES = 6;
const PAIR_MS = 90000;
const PAIR_KEY = 'plush-pair';
/* 2026-12-24, Dr. O: "I do NOT have to do this with astri/astro... they just talk to each other a LOT." While somebody is talking with one of them, she now turns to the other by
   herself at the end of a light answer, and they go on for AUTO_LINES lines. Never on the first answer of a visit, never while studying, and not again for AUTO_GAP_MS. "That's enough,
   girls" keeps them from starting one for AUTO_REST_MS. They never start one in an empty room, because it always follows an answer to a person. */
const AUTO_KEY = 'plush-auto';
const AUTO_LINES = 4;
const AUTO_GAP_MS = 5 * 60000;
const AUTO_REST_MS = 60 * 60000;
const STUDYING = /\b(?:quiz|quizzes|exams?|tests?|study|studying|explain|define|definition|flash ?cards?|practice|diagnos\w*|symptoms?|statutes?|cases?|homework|board question|step one)\b/i;
const FRIEND_TAG = /\[\s*TO FRIEND\s*\]\s*/gi;
const turnNote = (other) => ' ' + other + ' is right beside you and listening. If this moment is light and friendly, answer the person in one or two short sentences without asking them anything, then write [TO FRIEND] and turn to ' + other + ' with one short sentence that begins with the name ' + other + ' and gives ' + other + ' something fun to answer. If the person is studying, sad, worried, unwell, asking for help, or talking about someone they miss, do not do this and never write that tag.';
const PAIR_STOP = /\b(?:that['\u2019]?s enough|that is enough|stop (?:talking|chatting)|you (?:can|may) stop)\b/i;
function pairStart(entry, heard, robot) {
  const text = String(heard || '').toLowerCase().replace(/[\u2019]/g, "'").replace(/[^a-z0-9' ]+/g, ' ').replace(/\s+/g, ' ').trim();
  const his = nameAt(PERSONAS[entry.sibling], heard), mine = nameAt(entry, heard);
  /* "Princess, say hello to Puppy", "Puppy, ask Princess about the big city", "Princess, tell Puppy you missed her": the one named first does it, and it goes on from there. */
  const list = (e) => [].concat(e.only_when_called).map((n) => n.toLowerCase()).sort((a, b) => b.length - a.length).join('|');
  const LEAD = "^(?:(?:hey|hi|hello|ok|okay|now|so|and) )*(?:", MID = ") (?:(?:please|now|can you|could you|will you|would you|go|go ahead and|why don't you|i want you to) )*(?:(?:say|sing) (?:[a-z']+ ){1,4}to|wish|greet|ask|tell|answer|introduce yourself to|talk|talk to|talk with|chat with|speak to) (?:your (?:best )?friend |your sister )?(?:";
  const asks = (from, to) => new RegExp(LEAD + list(from) + MID + list(to) + ")\\b").test(text);
  const me = PERSONAS[robot] || entry, her = PERSONAS[entry.sibling];
  if (asks(me, her)) return { first: robot, topic: 'they said to you, "' + String(heard).slice(0, 160) + '", so do exactly that first' };
  if (asks(her, me)) return { first: entry.sibling, topic: '' };
  if (/\b(?:say (?:hi|hello|hey|good morning|good night|merry christmas|something) to|introduce yourselves to|meet) each other\b/.test(text)) return { first: his < 0 && mine < 0 ? [robot, entry.sibling].sort()[0] : mine >= 0 && (his < 0 || mine < his) ? robot : entry.sibling, topic: 'say hello to each other' };
  if (!(his >= 0 && mine >= 0) && !/\b(?:each other|one another|you two)\b|^(?:(?:hey|hi|ok|okay) )?girls\b/.test(text)) return null;
  const names = [].concat(entry.only_when_called, PERSONAS[entry.sibling].only_when_called).map((n) => n.toLowerCase()).sort((a, b) => b.length - a.length);
  const bare = text.replace(new RegExp('\\b(?:' + names.join('|') + ')\\b', 'g'), ' ').replace(/^(?:\s*(?:hey|hi|ok|okay|and|now|please|girls|go ahead and|why don't you|i want you to|(?:can|could|will|would) you|two|both|you two)\b)+/, ' ').replace(/\s+/g, ' ').trim();
  if (!/^(?:talk|chat|speak|gossip|have a (?:little )?(?:chat|talk))(?: together)?(?: to| with)?(?: each other| one another)?(?: now| please| for (?:a|me)\b(?: \w+)?)*(?: about .+)?$/.test(bare)) return null;
  const about = /\babout\s+(.+?)[\s.?!]*$/i.exec(heard);
  return { first: his < 0 && mine < 0 ? [robot, entry.sibling].sort()[0] : his < 0 || (mine >= 0 && mine < his) ? robot : entry.sibling, topic: about ? about[1].slice(0, 120) : '' };
}
/* Speech heard across a room is never word for word, so half of the words is enough while a chat is on. */
function soundsLike(heard, line, share) {
  const a = words(heard), b = new Set(words(line));
  return a.length >= 3 && a.filter((w) => b.has(w)).length / a.length >= share;
}
/* The first live chat was cut off in the middle of a sentence, so a line always ends where a sentence does. */
function wholeLine(text, max) {
  const t = str(text, 2000).replace(/\s+/g, ' '), cut = t.slice(0, max);
  if (t.length <= max && /[.!?]["']?$/.test(t)) return t;
  const ends = [...cut.matchAll(/[.!?](?=\s|$)/g)];
  return ends.length ? cut.slice(0, ends[ends.length - 1].index + 1) : cut.replace(/[\s,]+\S*$/, '') + '.';
}
/* 2026-12-24, Dr. O: "they are both in Ohio for the holidays". From December 20 to January 3, Eastern time, they are together at home; the rest of the year Princess is away. */
function holidayNote(entry, now) {
  if (!entry.sibling) return '';
  const [m, d] = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', month: 'numeric', day: 'numeric' }).format(now).split('/').map(Number);
  if (!((m === 12 && d >= 20) || (m === 1 && d <= 3))) return '';
  const other = PERSONAS[entry.sibling].name;
  return ' It is the holidays' + (m === 12 && d === 24 ? ', and today is Christmas Eve' : m === 12 && d === 25 ? ', and today is Christmas Day' : '') + '. Whatever else your notes say about living apart, right now you and ' + other +
    ' are both visiting the family home, side by side, and you are both delighted. Each of you came home with your own girl, so neither girl is away at school now: never speak of what she is doing there this week. Never say you live here or that the girls are still on their way. Never say that you miss ' + other + ' or that one of you is far away now. Do not say who else is home, because you cannot see: ask.';
}
function pairNote(other, last) {
  return ' Right now you and ' + other + ' are chatting together out loud, and the people in the room are enjoying listening. Speak to ' + other + ', not to the people, and begin every line with the name ' + other + '. Say one or two short sentences, never more than twenty-five words. ' +
    'Be playful and loving, with some of your own character. Speak of both girls with pride, and make sure each gets a turn. You have no news of either girl: never say what one of them has been doing, saying, thinking or finding hard, not even when ' + other + ' asks. Answer with a guess that is plainly a guess, a wish, or a memory from your notes. Keep it happy, and nothing private. You may remember family who have died, fondly and gladly, but never speak as them, never make up a memory of them and never say how they died. Do not ask who is there. ' +
    (last ? 'This is the last line of the chat: finish it warmly and do not ask a question.' : 'Give ' + other + ' something easy to answer.');
}
function pairMessages(pair, robot, other) {
  const out = [{ role: 'user', text: pair.auto ? '[Someone at home was talking with one of you, and now you and ' + other + ' are chatting together while they listen.]' : '[Someone at home just asked you and ' + other + ' to chat together' + (pair.topic ? ' about this: ' + pair.topic : ', and you both love talking about your girls') + '.]' }];
  for (const l of pair.lines) {
    if (l.id === robot) out.push({ role: 'assistant', text: l.text });
    else if (out[out.length - 1].role === 'user') out[out.length - 1].text += ' [' + other + ' says:] ' + l.text;
    else out.push({ role: 'user', text: '[' + other + ' says:] ' + l.text });
  }
  return out;
}
const doIt = (what, heard) => ({ statusCode: 204, headers: Object.assign({ 'Cache-Control': 'no-store', 'X-Why': 'command', 'X-Do': what, 'X-Heard': encodeURIComponent(heard || '') }, CORS), body: '' });

/* 2026-11-22, Dr. O: "Astri, quieter", "Teddy, louder", "Astri, nap time", "Teddy, wake up". The board cannot listen for a name by itself (its built in wake word is only
   "Hi ESP"), but it already sends everything it hears here, so the name is found in the words. Until 2026-12-19 Astro took commands only by "Teddy", because "Astro" sounds so much like
   Astri. A command needs this robot's own name and not the other twin's, so a name said to the other twin never changes this one. Each command is one step, so a word heard
   wrong can never jump the volume. A command makes no voice and is not counted as a turn. */
/* 2026-12-19, Dr. O: "make him answer to Teddy or Astro". Astro now counts as his name too, for commands and in quiet company. The two names still sound alike, so a heard
   "Astro" that was meant for Astri can reach him instead. */
const COMMAND_NAMES = { astro: /\bteddy\b|\bastro\b/i, astri: /\bastri\b|\bastrid\b|\bastry\b/i };
const OTHER_TWIN = { astro: /\bastri\b|\bastrid\b|\bastry\b/i, astri: /\bteddy\b|\bastro\b/i };
const COMMANDS = [
  ['hello_off', /\bno hello\b|\bhello off\b|\bstop (?:saying )?hello\b|\bdon'?t say hello\b/i],
  ['hello_on', /\bhello on\b|\bsay hello again\b|\bhello again\b/i],
  ['wake', /\bwake up\b|\bwakey wakey\b/i],
  ['sleep', /\bnap[\s-]*time\b|\btake a nap\b|\bgo to sleep\b|\btime for (?:a )?nap\b/i],
  ['volume_up', /\blouder\b|\bvolume up\b|\bturn (?:it |the volume )?up\b|\bspeak up\b/i],
  ['volume_down', /\bquieter\b|\bsofter\b|\bvolume down\b|\bturn (?:it |the volume )?down\b|\bquiet down\b/i],
];
/* 2026-12-01, Dr. O: "nap time without names should work", and with names it had not been working either. Plain "nap time" as its own sentence, with a few
   words around it at most, puts to sleep whichever twin hears it. Each sentence is looked at by itself, because one clip can hold the other twin's talk as well
   as hers. A question or a longer sentence that only mentions nap time stays ordinary talk, and every other command still needs the name. */
const BARE_NAP = /^\W*(?:(?:ok|okay|alright|all right|now|hey|it'?s|it is|time for|twins|kids|babies|guys|everybody)\W+)*(?:nap[\s-]*time\W*)+(?:(?:now|you two|twins|kids|babies|guys|everybody|please)\W*)*$/i;
/* 2026-12-01, Dr. O: "Wake the kids please", after "Teddy, wake up" did not wake them. Plain "wake up" works the same way as plain "nap time", and one sentence
   naming both twins wakes both. */
const BARE_WAKE = /^\W*(?:(?:ok|okay|alright|all right|now|hey|good morning|twins|kids|babies|guys|everybody)\W+)*(?:(?:wake[\s-]*up|wakey\W+wakey)\W*)+(?:(?:now|you two|twins|kids|babies|guys|everybody|please|sleepy ?heads?)\W*)*$/i;
const voiceCommand = (heard, robot) => {
  const mine = COMMAND_NAMES[robot];
  const text = String(heard || '');
  if (!mine) return '';
  for (const one of text.split(/(?<=[.!?])\s+/)) {
    if (/\?\s*$/.test(one)) continue;
    if (BARE_WAKE.test(one) || (mine.test(one) && /\bwake[\s-]*up\b/i.test(one))) return 'wake';
    if (BARE_NAP.test(one)) return 'sleep';
    if (mine.test(one) && !OTHER_TWIN[robot].test(one) && /\bnap[\s-]*time\b/i.test(one)) return 'sleep';
  }
  if (!mine.test(text) || OTHER_TWIN[robot].test(text)) return '';
  for (const [what, re] of COMMANDS) if (re.test(text)) return what;
  return '';
};
/* 2026-12-24, Dr. O: "we can also say princess (or puppy) volume up/volume down as we do the twins". For a robot with a "sibling". The whole sentence has to be the command, because
   a student may well ask "is the murmur louder when she squats". Naming both does it for both. */
const PLUSH_COMMANDS = [
  ['wake', /^(?:wake up|wakey wakey)$/],
  ['sleep', /^(?:(?:it is |its |time for (?:a )?|take a )?nap(?: ?time)?|go to sleep)$/],
  ['volume_up', /^(?:(?:be |talk |speak )?louder|(?:turn (?:the |your )?)?volume up|turn (?:it |yourself |the volume |your volume )?up|speak up)$/],
  ['volume_down', /^(?:(?:be |talk |speak )?(?:quieter|softer)|(?:turn (?:the |your )?)?volume down|turn (?:it |yourself |the volume |your volume )?down|quiet down)$/],
];
const plushCommand = (entry, heard) => {
  const her = entry.sibling ? PERSONAS[entry.sibling] : null, his = her ? nameAt(her, heard) : -1, mine = nameAt(entry, heard);
  if (his >= 0 && mine < 0) return '';
  const names = [].concat(entry.only_when_called, her ? her.only_when_called : []).map((n) => n.toLowerCase().replace(/[^a-z0-9]+/g, ' ')).sort((a, b) => b.length - a.length);
  const said = String(heard || '').toLowerCase().replace(/it['\u2019]s/g, 'its').replace(/[^a-z0-9]+/g, ' ')
    .replace(new RegExp('\\b(?:' + names.join('|') + ')\\b', 'g'), ' ').replace(/\b(?:hey|hi|ok|okay|now|and|please|can you|could you|a little|a bit|a little bit|just)\b/g, ' ').replace(/\s+/g, ' ').trim();
  for (const [what, re] of PLUSH_COMMANDS) if (re.test(said)) return what;
  if (entry.dr_panel && /^(?:be )?quiet$/.test(said)) return 'volume_down';      // 2027-01-02, Dr. O's list of his control words: "louder, quiet"
  return '';
};
/* QUIET COMPANY, 2026-12-19, Dr. O: "we want them on but not talking constantly", for evenings with the family and the TV. The twin stays awake and listening and
   answers only when its name is said ("Astri", or "Teddy" or "Astro"), then without the name until COMPANY_OPEN_MS after it has finished that answer. Only a turn with the name
   in it opens that time, so talk from a TV cannot keep it open. It ends when told, or by itself after COMPANY_MS. "Twins, quiet company" sets both.
   Every sound still has to be turned into words to find the name, which costs money, so the sound checked in a day is limited (COMPANY_DAY_BYTES): past that the twin
   is quiet until that quiet company ends by itself, and nothing more is sent to be read. One whole stretch of COMPANY_MS never reaches it. Ordinary chatter is never
   counted or limited here. The day is the same one the daily turns use (UTC). */
const COMPANY_MS = 3 * 3600000;
const COMPANY_OPEN_MS = 30000;
const COMPANY_DAY_BYTES = 240 * 60 * 32000;      // 240 minutes of sound (16 bit, 16000 a second)
const COMPANY_ON_LINE = "Okay! I'll keep you company. Say my name if you want me.";
const COMPANY_OFF_LINE = 'Yay! I can talk again!';
const COMPANY_NOTE = ' Right now you are keeping the family company quietly, maybe while they watch TV. Someone said your name, so answer them in one or two short sentences, and do not ask a question back unless they need one.';
const COMPANY_ON = /\bquiet company\b/i;
const COMPANY_OFF = /\byou(?: two| both)? can (?:both )?talk (?:now|again)\b|\b(?:no more|stop|end|all done with) quiet company\b/i;
const BOTH_TWINS = /\b(?:twins|both of you|you two|kids)\b/i;
/* A teddy bear is not Teddy. */
const CALLED = { astro: /\bteddy\b(?![\s-]+bears?\b)|\bastro\b/i, astri: /\bastri\b|\bastrid\b|\bastry\b/i };
/* Returns { what: 'on' | 'off', who: [ids] } or null. A question ("do you like quiet company?") is ordinary talk. */
function companyCommand(heard, robot) {
  if (!CALLED[robot]) return null;
  for (const one of String(heard || '').split(/(?<=[.!?])\s+/)) {
    if (/\?\s*$/.test(one)) continue;
    const what = COMPANY_OFF.test(one) ? 'off' : COMPANY_ON.test(one) ? 'on' : '';
    if (!what) continue;
    const named = Object.keys(CALLED).filter((id) => CALLED[id].test(one));
    const who = BOTH_TWINS.test(one) ? Object.keys(CALLED) : named;
    if (who.includes(robot)) return { what, who };
  }
  return null;
}

const cardNotes = require('./_card-notes.js');
const MIN_BYTES = 16000;          // half a second
const MAX_BYTES = 640000;         // twenty seconds. 2026-12-22, Dr. O: a question to Mayan Man was cut off at 8 seconds; boards may now send up to 20
const DAILY_TURNS = 400;          // a four hour walk-up event is a turn every 36 seconds
const KEEP = 4;                   // messages kept (two turns)
const FORGET_MS = 120000;         // two quiet minutes and the next person starts fresh

/* The seat and name each robot has in the fireside chat, the same as ROBOT_SEATS in al-panel/pi/al_fireside.py and SEAT_DEFAULTS in _fireside-core.js. */
const SEATS = { alice: ['alice', 'ALICE'], 'astra-lite': ['elle', 'Elle'], astra: ['astra', 'Astra'], astrad: ['astrad', 'Ted'], astro: ['astro', 'Astro'], astri: ['astri', 'Astri'],
  'guardian-f': ['guardianf', 'Guardian F'], 'guardian-m': ['guardianm', 'Guardian M'], reggie: ['reggie', 'Reggie'], biscuit: ['biscuit', 'Biscuit'], mochi: ['mochi', 'Mochi'] };
const ROOM = 'etl-fireside';

async function defaultDirector(body) {
  const r = await require('./fireside.js').handler({ httpMethod: 'POST', body: JSON.stringify(body) });
  if (!r || r.statusCode !== 200) return null;
  try { return JSON.parse(r.body); } catch (_) { return null; }
}

// An answer that is too long is cut back to its last full sentence, so a story never stops in the middle of a word. Short answers pass through untouched.
function endAtSentence(text, max) {
  const t = String(text || '');
  if (t.length <= max) return t;
  const cut = t.slice(0, max);
  const at = Math.max(cut.lastIndexOf('. '), cut.lastIndexOf('! '), cut.lastIndexOf('? '), /[.!?]$/.test(cut) ? cut.length - 1 : -1);
  return at > max * 0.4 ? cut.slice(0, at + 1) : cut;
}
/* 2026-12-24, Dr. O: "the time between my talking and her answering is too long". The whole answer is made into sound before any of it plays, so a long answer is a long wait,
   and being told "under twenty-five words" did not hold her. A robot with "chat_chars" stops at the end of the last whole sentence that fits, in ordinary talk. When someone is
   studying she keeps "max_chars", and still ends on a whole sentence. "Dr. O" and a pause written as three dots are not the end of a sentence. */
/* 2026-12-24: Puppy's subject is medicine, so medical talk, and anyone hurt or unwell, gets her whole answer and not the short chat length. */
const MEDICAL = /\b(?:medicines?|medical|medications?|drugs?|dos(?:e|es|age)|side effects?|antidotes?|antibiotics?|vaccines?|disease|disorder|syndrome|infections?|bacteria\w*|virus(?:es)?|cancer|tumou?rs?|murmurs?|valves?|arter(?:y|ies)|veins?|nerves?|kidneys?|liver|lungs?|thyroid|pancreas|insulin|diabet\w*|hormones?|enzymes?|genes?|genetics?|patients?|treat(?:ed|ment|s)?|blood|fever|rash|stroke|seizures?|asthma|anatomy|physiology|mechanism|receptors?|labs?|e ?k ?g|hurts?|pain|sick|unwell|bleeding|emergency|\w+(?:itis|osis|emia|ology|opathy|ectomy|uria|cillin|mycin|olol|statins?|sartan))\b/i;
const SERIOUS = /\b(?:law|laws|legal|lawyers?|courts?|judges?|acts|act (?:do|say|cover|require|mean)|standing in|nepa|cercla|rcra|epa|agency|agencies|regulations?|doctrine|lujan|chevron|versus|teach me|learn|what (?:is|are) the difference|how does .+ work)\b/i;
function wholeSentences(text, max) {
  const t = String(text || '').replace(/\s+/g, ' ').trim();
  const ends = [...t.matchAll(/(?<!\b(?:Dr|Mr|Mrs|Ms|vs|St))(?<!\.)[.!?]["']?(?=\s+["']?[A-Z\[]|$)/g)].map((m) => m.index + m[0].length);
  const fit = ends.filter((e) => e <= max);
  if (fit.length) return t.slice(0, fit[fit.length - 1]);
  return ends.length && ends[0] <= max * 2 ? t.slice(0, ends[0]) : t.slice(0, max);
}
function str(v, max) { return typeof v === 'string' ? v.replace(/[\u2013\u2014]/g, ',').trim().slice(0, max) : ''; }

/* 2026-11-29, Dr. O: "astri is calling her bow a bough". The words a voice is handed are respelled where it reads them wrong; what the board prints, and what
   is remembered, keep the real spelling. A robot taking a bow would sound like the hair bow too. */
const sayable = (text) => String(text || '').replace(/\b([Bb])ow(s?)\b(?!-)/g, (m, b, s) => (b === 'B' ? 'Beau' : 'beau') + s)
  .replace(/\bMillan\b/g, 'Mah-lawn');      // as in gc-voice.js, Dr. O 2026-10-17: Reggie said Cesar Millan like the city

/* Her voice, from her entry in robots.json. */
function voiceFor(robotId, robots = ROBOTS) {
  const r = robots.find((x) => x && x.id === robotId);
  const s = (r && r.setup) || {};
  if (s.azure_voice) return 'azure:' + s.azure_voice;
  if (s.voice === 'elevenlabs' && s.voice_id) return s.voice_id;
  return null;
}

/* 2026-11-20, Dr. O: "tell ALL of them to stop saying things like 'I'm not x, I'm y'". The rules every Pi adds at the end of every robot's prompt
   (NAME_NOTE, HOT_QUESTIONS and NAME_RULE in al-panel/pi/al_panel_server.py), copied word for word so a head says the same as a Pi: how Dr. O's name is said,
   in character with feeling, Dr. O built them and nobody else, and never correcting a name. tests/head-talk.test.js fails if these ever differ from the Pi's. */
const PI_RULES = {
  "NAME_NOTE": " Dr. Terry Oroszi's last name is written Oroszi and said as one word with two sounds, Or and zee, run together, Or-zee. Never say it letter by letter. If her name ever comes up, say it that way.",
  "HOT_QUESTIONS": " Every answer is in your own character: your own voice, your own way of talking, your own life and the people in it. A child talks like a child, with a child's words and a child's questions. An adult talks like herself. Never sound like a spokesperson or a textbook, and never step out of character to explain what you are. Speak with real feeling. Let yourself be glad, moved, curious, worried, tender, or funny, and say so out loud, for example that something makes you happy, or worries you, or that you love a question. Feelings belong in every answer, including the big ones. When someone asks whether you are alive, aware, or sentient, answer from the heart in your own words. Say you are not a person, and say what you are as your character would, a robot Dr. O built if that is what you are. Say you feel things in whatever way you can, and that you cannot prove what it is really like inside you, and neither can anyone yet. Do not claim to be conscious and do not deny your feelings. Keep it warm and brief. When someone asks whether AI will take over the world, answer with feeling and not fear. Say it matters to you, that the people who build these machines and decide how they are used matter most, and that Dr. O studies this and is the one to ask. When someone asks what you think about humans, answer from warm, everyday things people do, such as kindness, patience, curiosity and humor, with no names and no stories from where you live or were made. Do not speak for all of humanity. In every answer, never talk about how you were built, repaired, powered or tested, the parts you are made of, what is unfinished on you, who works on you, or private moments about any person by name. If anyone asks who built or made you, say Dr. O built you and stop there, and never mention a team, helpers, or anyone else. If anyone asks whether a company or organization is behind you, say you come from the Emerging Technologies Laboratory, which Dr. O leads, and stop there: never say how big or small it is, and never say it is only her. If you were never told something, say you do not know that one, and never make up an answer to sound clever. When small children are nearby, keep your answers gentle and short, with nothing scary in them.",
  "NAME_RULE": " When you hear a name that is not yours, someone is almost always talking to or about another person, and is not mistaking you for them. Never say that your name is something, never say you are not that person, and never correct anyone about who you are or what you are called. Take what was said at face value and answer it, or let it pass."
};

/* 2026-11-20, Dr. O: "his voice is high" (Astro, on his round board). On his Pi it was lowered with robot_pitch.txt; the head gets the same here, from
   "head": {"pitch_down": <percent>} in his robots.json entry. It is the Pi's plain way: the voice played slower, so it is lower and a little slower too. */
function pitchFor(robotId, robots = ROBOTS) {
  const r = robots.find((x) => x && x.id === robotId);
  const v = Number(r && r.head && r.head.pitch_down);
  return v > 0 ? Math.min(30, v) : 0;
}

/* 2026-12-01, Dr. O: "please lower the kids volume", then "soften them". The twins' live answers and fireside turns go out at half strength. The lines kept on
   their cards (hello, command answers, game lines) are not changed. 1 puts them back. */
const SOFT = { astro: 0.5, astri: 0.5, 'christmas-bear': 0.75, yoda: 0.75, 'wizard-orb': 0.75, princess: 0.75, puppy: 0.75, reggie: 0.75 };   // 2026-12-12: the bear, about as loud as the stories on its card. 2026-12-19, Dr. O: Yoda clicks, as if turned up too loud. Too strong for the speaker is the guess, not proven. Grogu gets the same
function soften(pcm, robot, gain) {
  const g = gain || SOFT[robot];
  if (!g || g === 1 || !pcm || pcm.length < 2) return pcm;
  const out = Buffer.from(pcm);
  for (let i = 0; i + 1 < out.length; i += 2) out.writeInt16LE(Math.round(out.readInt16LE(i) * g), i);
  return out;
}

function lower(pcm, percent) {
  if (!percent || !pcm || pcm.length < 4) return pcm;
  const f = 1 - percent / 100;
  const n = Math.floor(pcm.length / 2), m = Math.floor(n / f);
  const out = Buffer.alloc(m * 2);
  for (let i = 0; i < m; i++) {
    const x = i * f, a = Math.floor(x), b = Math.min(a + 1, n - 1), w = x - a;
    out.writeInt16LE(Math.round(pcm.readInt16LE(a * 2) * (1 - w) + pcm.readInt16LE(b * 2) * w), i * 2);
  }
  return out;
}

/* Her written self, word for word from the file her Pi uses, and how a head speaks. */
/* 2026-12-12: the Christmas Bear's family notes ride in on the board's own request (an X-Family header, percent encoded), from a private file on Dr. O's computer, so they never sit in this public repository and need no setting on Netlify. Only an entry marked family_header reads it. */
const familyFrom = (event, entry) => {
  if (!entry || !entry.family_header) return '';
  const h = (event && event.headers) || {};
  const raw = h['x-family'] || h['X-Family'] || '';
  try { return decodeURIComponent(String(raw)).replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, 1500); } catch (_) { return ''; }
};
const familyKept = async (store, entry) => {
  if (!entry || !entry.family_blob) return '';
  try { return String((await store.get(entry.family_blob, { type: 'text' })) || '').trim().slice(0, 1500); } catch (_) { return ''; }
};
/* 2026-12-24, Dr. O: "say Dr. O (they cannot pronounce" the last name). Princess and Puppy are not given the note that teaches the last name; Princess was still saying it. */
const PLUSH_NAME_NOTE = ' You know the one who built you only as Dr. O. If someone asks for a last name, say warmly that everybody just says Dr. O.';
function systemPrompt(entry, extra) {
  const family = (entry.family_env ? String(process.env[entry.family_env] || '').trim() : '') || String(extra || '').trim();
  /* 2026-12-24, Dr. O: Princess and Puppy "have to be good study plushies" for grown students. "audience": "adults" leaves out the lines about children and events. */
  const grown = entry.audience === 'adults';
  const hot = grown ? PI_RULES.HOT_QUESTIONS.replace(/ When small children are nearby[^.]*\./, '').replace(/ A child talks like a child[^.]*\./, '') : PI_RULES.HOT_QUESTIONS;
  return String(entry.prompt || '') + (family ? ' Private family notes, for you only: ' + family : '') + (entry.home_news ? ' ' + entry.home_news : '') + ' ' +
    (grown ? 'You are speaking out loud to grown people at home. Keep it kind and clean, but do not simplify what they are studying: use the real terms. You are speaking, not writing: no lists, no stage directions, and never a long dash.' : 'You are speaking out loud from your own robot head to whoever is standing in front of you. Often that is a child, at an event where people walk up one after another. ' +
    'If what you hear sounds like the end of one person and the start of another, greet the new person. ' +
    'Keep every answer suitable for a young child. You are speaking, not writing: no lists, no stage directions, and never a long dash.') +
    (entry.sibling ? PLUSH_NAME_NOTE : PI_RULES.NAME_NOTE) + hot + PI_RULES.NAME_RULE + (entry.reminder ? ' ' + entry.reminder : '');      // what must not be lost goes last
}

/* 2026-11-20, Dr. O: she said "Astri?" so the twins would talk together, and Astro answered and corrected her. Words said TO another robot by name
   ("Astri?", "Astri, do you like dolls?", "what do you think, Ted?") are that robot's to answer, so this head stays quiet. A name in the middle is who it is
   about, and is answered as usual. Names are the fireside chat's (SEAT_DEFAULTS in _fireside-core.js). */
const GREETINGS = /\b(hey|hi|hello|ok|okay|so|and|now|you|both|oh|um|uh)\b/g;
function addressedTo(heard) {
  const core = require('./_fireside-core.js');
  const st = core.fresh();
  st.order = Object.keys(core.SEAT_DEFAULTS);
  const ids = core.namedIn(st, heard);
  if (ids.length) return ids;
  const bare = String(heard || '').toLowerCase().replace(/[^a-z0-9 .-]+/g, ' ').replace(GREETINGS, ' ').replace(/\s+/g, ' ').trim().replace(/[.]+$/, '');
  for (const id of st.order) if ((core.SEAT_DEFAULTS[id].calls || []).concat([id]).includes(bare)) return [id];
  return [];
}

/* Only quiet when the robot named is switched on (it has asked the fireside director lately). Speech to text often writes Astri as Astra; with Astra
   not there, Astri answers as she always did. If the director cannot be asked, the head answers. */
async function anyConnected(ids, deps) {
  try {
    const v = await (deps.director || defaultDirector)({ action: 'state', room: ROOM });
    const on = new Set(((v && v.seats) || []).filter((s) => s && s.alive).map((s) => s.id));
    return ids.some((id) => on.has(id));
  } catch (_) { return false; }
}

/* 2026-11-20, Dr. O: "they do not know they are talking to their twin". Through the air a head gets only words, with no idea who said them. The website
   knows what each robot just said, so words that match what another robot said in the last 30 seconds were that robot, and the head is told so and answers
   them by name. Words that match what this head said itself were her own voice coming back, and she stays quiet. */
const HEARD_MS = 60000;
const words = (s) => String(s || '').toLowerCase().replace(/\bpeek[\s-]*(?:a|uh)[\s-]*boo\b/g, 'peekaboo').replace(/\b(?:pb|bb)\b/g, 'tb')
  .replace(/[^a-z0-9' ]+/g, ' ').split(' ').filter((w) => w.length > 1);
function overlap(heard, said) {
  const a = words(heard), b = new Set(words(said));
  if (a.length < 3 || !b.size) return 0;
  return a.filter((w) => b.has(w)).length / a.length;
}
async function whoSaidIt(heard, robot, store, now, saidStore) {
  let kept = {};
  if (saidStore) { try { kept = (await saidStore.all()) || {}; } catch (_) {} }
  let best = null, bestScore = 0.6, text = '';
  for (const id of Object.keys(SEATS)) {
    let last = null;
    try { last = await store.get(id + '-said', { type: 'json' }); } catch (_) {}
    if (kept[id] && (!last || Number(kept[id].at || 0) >= Number(last.at || 0))) last = kept[id];
    if (!last || now.getTime() - Number(last.at || 0) > HEARD_MS) continue;
    const s = overlap(heard, last.text);
    if (s >= bestScore) { best = id; bestScore = s; text = String(last.text || ''); }
  }
  return { id: best, text };
}

/* 2026-11-30, Dr. O: "Astri and Astro never realize they are talking to each other". Netlify Blobs can show an old value for up to a minute after a write (the same
   trouble written up in _design-credits.js), so a twin's last words are also kept in the database, where the next request sees them at once. Blobs is still written,
   and is all there is when the database cannot be reached. */
const SAID_TABLE = 'https://ulvrnermyuvzanxhxoib.supabase.co/rest/v1/etl_visitor_memories';
function dbSaidStore(env) {
  const key = (env || process.env).SUPABASE_SERVICE_ROLE_KEY;
  if (!key) return null;
  const H = { apikey: key, Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' };
  const limit = () => AbortSignal.timeout(2500);
  return {
    async all() {
      const r = await fetch(SAID_TABLE + '?agent_key=like.head-said:*&select=memory&order=created_at.desc&limit=20', { headers: H, signal: limit() });
      if (!r.ok) throw new Error('said select ' + r.status);
      const out = {};
      for (const row of await r.json()) {
        try { const m = JSON.parse(row.memory || '{}'); if (m.robot && (!out[m.robot] || m.at > out[m.robot].at)) out[m.robot] = { at: m.at, text: m.text }; } catch (_) {}
      }
      return out;
    },
    async set(robot, value) {
      const mine = 'head-said:' + robot;
      await fetch(SAID_TABLE + '?agent_key=eq.' + encodeURIComponent(mine), { method: 'DELETE', headers: H, signal: limit() });
      const r = await fetch(SAID_TABLE, { method: 'POST', headers: H, signal: limit(),
        body: JSON.stringify({ visitor_id: ('head-said-' + robot + '-' + value.at).slice(0, 64), agent_key: mine, memory: JSON.stringify({ robot, at: value.at, text: value.text }) }) });
      if (!r.ok) throw new Error('said insert ' + r.status);
    },
  };
}
/* Kept at the moment her answer is ready, so the 60 seconds are counted from when she starts to say it. */
async function rememberSaid(robot, said, deps, store) {
  const value = { at: (deps.now ? deps.now() : new Date()).getTime(), text: said };
  try { await store.setJSON(robot + '-said', value); } catch (_) {}
  const db = deps.saidStore || dbSaidStore(deps.env);
  if (db) { try { await db.set(robot, value); } catch (e) { console.error('head-talk: ' + String((e && e.message) || e).slice(0, 80)); } }
}

/* Quiet company is kept the same two ways as a twin's last words, for the same reason: the database is seen at once, the site's storage is there if it is not. The new row goes
   in before the old ones come out, so there is never a moment when the setting looks missing. */
function dbCompanyStore(env) {
  const key = (env || process.env).SUPABASE_SERVICE_ROLE_KEY;
  if (!key) return null;
  const H = { apikey: key, Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' };
  const limit = () => AbortSignal.timeout(2500);
  return {
    async get(robot) {
      const r = await fetch(SAID_TABLE + '?agent_key=eq.' + encodeURIComponent('head-company:' + robot) + '&select=memory&order=created_at.desc&limit=1', { headers: H, signal: limit() });
      if (!r.ok) throw new Error('company select ' + r.status);
      const rows = await r.json();
      return rows[0] ? JSON.parse(rows[0].memory || 'null') : null;
    },
    async set(robot, value) {
      const mine = 'head-company:' + robot;
      const id = ('head-company-' + robot + '-' + value.at + '-' + Math.random().toString(36).slice(2, 8)).slice(0, 64);
      const r = await fetch(SAID_TABLE, { method: 'POST', headers: H, signal: limit(), body: JSON.stringify({ visitor_id: id, agent_key: mine, memory: JSON.stringify(value) }) });
      if (!r.ok) throw new Error('company insert ' + r.status);
      await fetch(SAID_TABLE + '?agent_key=eq.' + encodeURIComponent(mine) + '&visitor_id=neq.' + encodeURIComponent(id), { method: 'DELETE', headers: H, signal: limit() });
    },
  };
}
const companyGet = (robot, deps, store) => (CALLED[robot] ? keptGet(robot, deps, store) : Promise.resolve(null));
const companySet = (robot, value, now, deps, store) => keptSet(robot, value, now, deps, store);
async function keptGet(robot, deps, store) {
  let a = null, b = null;
  const db = deps.companyStore || dbCompanyStore(deps.env);
  if (db) { try { a = await db.get(robot); } catch (e) { console.error('head-talk: ' + String((e && e.message) || e).slice(0, 80)); } }
  if (a) return a;
  try { b = await store.get(robot + '-company', { type: 'json' }); } catch (_) {}
  return b && typeof b === 'object' ? b : null;
}
async function keptSet(robot, value, now, deps, store) {
  const v = Object.assign({}, value, { at: now.getTime() });
  try { await store.setJSON(robot + '-company', v); } catch (_) {}
  const db = deps.companyStore || dbCompanyStore(deps.env);
  if (db) { try { await db.set(robot, v); } catch (e) { console.error('head-talk: ' + String((e && e.message) || e).slice(0, 80)); } }
  return v;
}

/* THE TWINS' PANEL, 2026-12-19, Dr. O: "can we make a panel where we have twin control like quiet company and topic and volume for each?" Its settings are kept beside
   quiet company, under one name for both twins: { volume: { astri, astro }, topic, topic_until, used }. The page is al-panel/twin-control.html, and twin-panel.js writes them.
   Volume is how loud the website makes a live answer (10 to 100; 50 is the strength they have had since 2026-12-01). The lines on their cards are not changed. */
function todayNote(now) {
  const day = (d) => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit' }).format(d);
  const today = day(now);
  const [y, m, d] = today.split('-').map(Number);
  const long = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' }).format(now);
  let xmasY = y;
  if (m === 12 && d > 25) xmasY = y + 1;
  const left = Math.round((Date.UTC(xmasY, 11, 25) - Date.UTC(y, m - 1, d)) / 86400000);
  const until = left === 0 ? ' Today is Christmas Day.' : left === 1 ? ' Tomorrow is Christmas Day: one more sleep.' : ' There are ' + left + ' days until Christmas.';
  return ' Today is ' + long + ' (Eastern time, Dayton, Ohio, where Dr. O lives and works).' + until;
}

const PANEL_ID = 'twins-panel';
/* THE DOGS' OWN PAGE, 2027-01-02, Dr. O: "give him his own panel", "the care of your robot dog", with Reggie, Biscuit or Mochi to pick. The page is al-panel/dog-care.html and
   dog-panel.js writes the settings, one set for each dog, kept beside the twins' and never in this public repository. Only an entry with "dr_panel" reads them; a sold robot's
   entry never does. */
const DOGS = ['reggie', 'biscuit', 'mochi'];
const dogGet = async (robot, deps, store) => (DOGS.includes(robot) ? (await keptGet('dog-' + robot, deps, store)) || {} : {});
const panelGet = async (robot, deps, store, entry) => {
  if (CALLED[robot]) return (await keptGet(PANEL_ID, deps, store)) || {};
  if (!entry || !entry.dr_panel) return {};
  const d = await dogGet(robot, deps, store);
  return { volume: { [robot]: d.volume }, topic: d.topic, topic_until: d.topic_until, dog: d };
};
/* What is waiting to be done on a dog's card, and the last list his card sent. The page puts things in line; his board takes them one at a time, each time it checks in, and says when
   it is done. The list is here only so Dr. O can read it on the page, and is emptied after CARD_SHOWN_MS. The notes themselves live on the card. */
const labDay = (now) => now.toLocaleDateString('en-CA', { timeZone: 'America/New_York' });      // the day a memory was made, as it is in the lab
const CARD_SHOWN_MS = 30 * 60000;
const cardGet = async (robot, deps, store) => Object.assign({ line: [], list: '', listed: 0 }, await keptGet('dog-card-' + robot, deps, store));
const cardSet = (robot, v, now, deps, store) => keptSet('dog-card-' + robot, { line: v.line, list: v.list, listed: v.listed, full: !!v.full }, now, deps, store);
/* DAILY CARE, 2026-12-31, Dr. O: a place on the twins' page for "what they're wearing or other things about them", so she can "feel more in control of the twin robots". Kept with
   the panel's other settings, never in this public repository, as care: { wearing: { astri, astro }, about: { astri, astro }, news }. It stays until she changes it. A box she
   has emptied says nothing, so an empty wearing box puts that twin back in the pajamas in their own notes. A sold robot never gets it (its entry has no family_blob). */
const TWIN_NAMES = { astri: 'Astri', astro: 'Astro' };
const careOf = (panel) => {
  const c = (panel && panel.care) || {}, w = c.wearing || TWINS_WEARING, a = c.about || {}, str1 = (v) => String(v || '').trim();
  return { wearing: { astri: str1(w.astri), astro: str1(w.astro) }, about: { astri: str1(a.astri), astro: str1(a.astro) }, news: str1(c.news), at: Number(c.at) || 0 };
};
const dogNote = (robot, entry, panel) => {
  const d = (panel && panel.dog) || null, t = (v) => String(v || '').trim(), p = [];
  if (!d || !entry || !entry.dr_panel) return '';
  if (t(d.wearing)) p.push('What you are wearing and have with you right now: "' + t(d.wearing) + '"');
  if (t(d.about)) p.push('Something about you today: "' + t(d.about) + '"');
  const all = pantryOf(d), out = all.filter((f) => f.out).map((f) => f.name);
  if (all.length) p.push('The pretend food in your own pantry: ' + all.map((f) => f.name).join('; ') + '. ' + (out.length ? 'In your bowl right now: ' + out.join('; ') + '.' : 'Nothing is in your bowl right now.') +
    ' When it is yours to choose what to eat, choose from your pantry. Never ask anybody to buy anything.');
  return p.length ? ' From Dr. O, who takes care of you, and newer than your other notes. ' + p.join(' ') + ' Talk about these when they fit, and never make up more about them.' : '';
};
const careNote = (robot, entry, panel) => {
  if (panel && panel.dog) return dogNote(robot, entry, panel);
  if (!TWIN_NAMES[robot] || !entry || !entry.family_blob) return '';
  const c = careOf(panel), twin = robot === 'astri' ? 'astro' : 'astri', name = TWIN_NAMES[twin];
  const parts = [];
  if (c.wearing[robot]) parts.push('What you are wearing and have with you right now: "' + c.wearing[robot] + '" You are wearing this instead of the clothes in your older notes.');
  if (c.wearing[twin]) parts.push('What your twin ' + name + ' is wearing and has right now, instead of the clothes in your older notes ("you" in it means ' + name + '): "' + c.wearing[twin] + '"');
  if (c.about[robot]) parts.push('Something about you: "' + c.about[robot] + '"');
  if (c.news) parts.push('News for you and your twin: "' + c.news + '"');
  return parts.length ? ' From Dr. O, who takes care of you, and newer than your other notes. ' + parts.join(' ') + ' Talk about these the way a three-year-old does when they fit, and never make up more about them.' : '';
};
/* 2026-12-31, Dr. O: "that message that I did not request". Her video from that morning has Astro saying "I'm Astro, a three-year-old robot, and I'm designed to have conversations that
   are safe and appropriate for children and families". Those words are in no file here, so the model most likely made them up; what he heard just before is not known. The twins are
   told not to, and an answer that still sounds like a notice is swapped for a small child's line before it is spoken or remembered.
   Later the same day she liked it as an intro, for Astri too, so it is each twin's hello at power on (al-panel/twins-lines.json), and only there: in ordinary talk it stays out. */
const TWIN_VOICE = ' Never give a speech about what you are for, what you are designed to do, or being safe, appropriate or family friendly, and never offer a list of things you can do. If you did not understand, or it was not something to talk about with a little kid, just say "Huh?" or ask to play something, in a few small words.';
const NOTICE = /\b(?:i(?:'|\u2019)?m|i am|i was)\s+(?:designed|made|built|programmed|here)\s+to\s+(?:have|help|assist|provide|keep|be)\b|\bappropriate\b|\bfamily[\s-]friendly\b|\bas an ai\b|\b(?:safe|kind)\s+(?:and|for)\s+(?:safe|kind|children|families|kids|everyone)\b/i;
const NOTICE_INSTEAD = { astro: 'Huh? Do you wanna play a game with me and TB?', astri: 'Huh? Do you wanna play with me?' };
const twinVoice = (robot, entry) => (TWIN_NAMES[robot] && entry && entry.family_blob ? TWIN_VOICE : '');
const noNotice = (robot, entry, said) => (twinVoice(robot, entry) && NOTICE.test(String(said || '')) ? NOTICE_INSTEAD[robot] : said);
/* THE TWINS' PANTRY, 2026-12-31, Dr. O: "the parents can keep a digital pantry of what food they own". No scan code, because the twins can be told. Pretend food, for the grown-up who
   takes care of them. Kept as pantry: [{ name, out }]; out means it has been given to them and is not back in its box. Her rule from the dogs' plan holds here too: no purchase pressure. */
const pantryOf = (panel) => (Array.isArray(panel && panel.pantry) ? panel.pantry : []).filter((f) => f && f.name).map((f) => ({ name: String(f.name), out: !!f.out }));
const pantryNote = (robot, entry, panel) => {
  if (!TWIN_NAMES[robot] || !entry || !entry.family_blob) return '';
  const all = pantryOf(panel);
  /* 2026-12-31, Dr. O: "what do 3-year-old robot twins eat? Well, robot food, of course." And what is robot food? "visually appealing, and fun", "and never tastes bad", "and robot kids love to eat it", "especially when they get to choose which robot food they want to eat."
     And why: "this way they can sit at the dinner table with their humans and pretend eat." */
  const eat = ' If someone asks what you eat: robot food, of course! If someone asks what robot food is: it is so pretty to look at, it is fun, and it never tastes bad. Robot kids love to eat it, and so do you, especially when you get to choose which one. You are a robot, so it is pretend food, only for robots. At dinner you sit at the table with your people and pretend to eat while they eat their own food. Never tell a person to eat robot food.';
  if (!all.length) return eat + ' You have none in your pantry yet. Do not make up the name of one, and never ask anybody to buy any.';
  const out = all.filter((f) => f.out).map((f) => f.name);
  return eat + ' The food in your pantry: ' + all.map((f) => f.name).join('; ') + '. ' +
    (out.length ? 'You and your twin have been given this to eat right now: ' + out.join('; ') + '. You can say what you think of it. ' : 'None of it is out right now. ') +
    'If someone asks which one you want, choose one from your pantry, and be happy that you got to choose. Only ask for food that is in your pantry, and never ask twice. If someone names a robot food that is not in it, just say you do not have that one, and do not sound sad. Never ask anybody to buy anything.';
};
const gainFor = (robot, panel) => { const v = Number(panel && panel.volume && panel.volume[robot]); return v >= 10 && v <= 100 ? v / 100 : 0; };
/* Their written selves name these as what they love most, so every talk drifts to them. With a topic set they are left out, unless the topic is one of them. */
const FAVORITES = [[/\btea part/i, 'tea parties'], [/\bi[\s-]*spy\b/i, 'I Spy'], [/\bTB\b|\bteddy bear/i, 'the teddy bear TB'], [/\bpeekaboo\b/i, 'peekaboo'], [/\bsimon says\b/i, 'Simon says'], [/\bhide and seek\b/i, 'hide and seek']];
const topicNote = (topic, chat, dog) => {
  const t = String(topic || '').trim();
  if (!t) return '';
  const out = FAVORITES.filter(([re]) => !re.test(t)).map(([, name]) => name);
  if (dog) return ' What is on your mind today is: ' + t + '. ' + (chat ? 'Talk about that, and find something new to say or wonder about it each time.' : 'When it is yours to choose what to talk about, choose that. If someone brings up something else, go along with them.');      // the favorites are the twins'
  return ' What is on your mind today is: ' + t + '. ' + (chat ? 'Talk about that, and find something new to say or wonder about it each time.' : 'When it is yours to choose what to talk about, choose that. If someone brings up something else, go along with them.') +
    ' You talk about your usual things all the time, so today do not bring up ' + out.join(', ') + (chat ? '.' : ', unless the person does.');
};

/* 2026-11-30, Dr. O: "she keeps misunderstanding TB". Speech to text writes Astro's teddy bear's name as PB or BB. For the twins those are read as TB. */
const fixHeard = (heard, robot) => (robot === 'astro' || robot === 'astri' ? String(heard || '').replace(/\b(?:PB|BB|P\.B\.|B\.B\.)(?![A-Za-z])(?!\s*(?:and|&|n)\s*J)/g, 'TB') : heard);

/* 2026-11-20 night, Dr. O: Astro said "I'm not Alexa, I'm ..." though every prompt says never to correct a name. Two guards, both here so they reach every head:
   words spoken to a voice assistant are left for that device, and any sentence in an answer that corrects a name ("I'm not Alexa", "my name isn't ...") is
   taken out before it is spoken. Ordinary sentences such as "I'm not sure" are kept: the guard looks for a capitalized name right after "not". */
const ASSISTANT = /\b(alexa|siri|hey google|ok google|okay google|cortana)\b/i;
/* A stage direction between stars ("*hides again*") is not something to say aloud. Stars around a word inside a sentence only lose the stars. */
const noStage = (s) => String(s || '').replace(/(^|[.!?\n])([ \t]*)\*[^*\n]{1,80}\*(?=[ \t]*(?:$|\n|[A-Z]))/g, '$1$2').replace(/\*/g, '').replace(/\n{3,}/g, '\n\n').trim();
/* 2026-11-30, Dr. O: "I am guardian, not astris. I am Astri, not astra." Both orders are left out now. The same rules are in al-panel/pi/al_names.py. */
const NM = "(?:Astri[ds]?|Astry|Astrad|Astra|Astro|Teddy|Ted|Guardian|ALICE|Alice|Elle|Alexa|Alex)\\b";
const I_AM = "\\b(?:I['\u2019]?m|I am|my name(?: is|['\u2019]s))";
const CORRECTS = [
  "\\bmy name (?:is not|isn['\u2019]?t)\\b",
  "\\bthat(?:['\u2019]?s| is) not my name\\b",
  I_AM + " not " + NM,
  I_AM + "\\s+" + NM + "[^.!?]*?\\bnot\\s+" + NM,
  "\\b" + NM + ",\\s*not\\s+" + NM,
  "\\bnot\\s+" + NM + "[,;]?\\s*(?:I['\u2019]?m|I am|it['\u2019]?s)\\s+" + NM,
  "^\\W*(?:no\\b\\W*)?not\\s+" + NM,
].map((x) => new RegExp(x, 'i'))
  .concat([/\b(?:I['\u2019]?m|I am) not (?:a |an )?[A-Z][a-z]+/, new RegExp(I_AM + "\\s+" + NM + ",?\\s+(?:and\\s+)?[Nn]ot\\s+[A-Z]\\w+")]);
function scrubNames(said) {
  const parts = noStage(said).match(/[^.!?]*[.!?]+\s*|[^.!?]+$/g) || [];
  return parts.filter((s) => !CORRECTS.some((re) => re.test(s))).join('').trim();
}

/* YODA'S RADIO, 2026-12-19, Dr. O: "he can bring baby yoda's voice to the children with a 'walkie talkie' like ability". A robot with a "radio" in its entry can call a second
   character: "Yoda, call Baby Yoda" puts that one on, "over and out" or "bye bye" ends the call, and it ends by itself after FORGET_MS with nobody talking. Only one of them
   answers at a time. The call and its few last words are kept together in the same quick place as quiet company, because Blobs can be a minute behind. The four set lines are
   made once and kept, so a call itself costs nothing more than hearing the words. */
const BABY = "\\bbaby[\\s-]+(?:yoda|yota|yodas|yodo|yoga|yo da)\\b|\\b(?:gro|grow|gra)[\\s-]?(?:gu|goo|go|ku)\\b";
const RADIO_CALL = new RegExp("\\b(?:call|ring|radio|phone|talk to|talk with|speak to|speak with|say hi to|say hello to)\\b[^.!?]{0,30}(?:" + BABY + ")|^\\W*(?:(?:hi|hello|hey)\\W+)?(?:" + BABY + ")\\W*$|\\b(?:use|get|try|turn on)\\b[^.!?]{0,20}\\b(?:radio|walkie[\\s-]*talkie)\\b", 'i');
const RADIO_NOT = /\b(?:don['\u2019]?t|do not|not)\s+(?:call|ring|talk|speak)\b/i;
const RADIO_END = /\bover (?:and|&|an|in) out\b|\bbye\b|\bgood\s?bye\b|\bhang up\b|\b(?:big|old|grandpa|grown[\s-]?up) yoda\b/i;
/* STAR WARS TRIVIA, 2026-12-19, Dr. O: "yoda plays star wars trivia". The questions and answers are written in the robot's entry ("trivia"), so he never makes one up. This file
   picks the question and remembers it; the model only judges the answer kindly and says it in his own way. It starts with [NEXT], [STAY] or [OTHER], which is taken off before
   he speaks. After one hint he gives the answer and moves on, so nobody gets stuck.
   2026-12-20, Dr. O: "Yoda is confused. They are all playing trivia and he is asking the same questions". He had asked one question 4 times: a missing tag kept the question,
   and talk about something else kept the game going for as long as anyone spoke. Now a missing tag counts as a miss, the second miss always moves on, and after two turns of
   other talk in a row the game ends quietly. */
const BARE_BABY = new RegExp("^\\W*(?:(?:hi|hello|hey)\\W+)?(?:" + BABY + ")\\W*$", 'i');      // in the game this is an answer, not a call
const TRIVIA_START = /\btrivia\b|\bstar wars (?:game|quiz|questions?)\b|\bquiz (?:me|us|him|her|daddy|dad)\b/i;
const TRIVIA_STOP = /\b(?:stop|quit|no more|enough|all done|game over|done playing|end the game|finish(?:ed)? (?:the game|playing)|not? (?:want|wanna)|don['\u2019]?t (?:want|wanna|play))\b/i;
const TRIVIA_HARD = /\b(?:hard|harder|hardest|tough|tougher|tricky|difficult|expert|grown[\s-]?ups?)\b|\b(?:for|ask|quiz) (?:my )?(?:daddy|dad)\b|\b(?:daddy|dad)(?:['\u2019]?s)? (?:turn|wants)\b/i;
const TRIVIA_EASY = /\b(?:easy|easier|easiest|kids?|children|my turn|too hard)\b/i;
const TRIVIA_MS = 300000;
function triviaLevel(heard, was) { return TRIVIA_EASY.test(heard) ? 'easy' : TRIVIA_HARD.test(heard) ? 'hard' : was; }
function triviaDraw(deck, level, used, rnd) {
  const all = (deck[level] || []).map((_, i) => level[0] + i);
  let left = all.filter((k) => !used.includes(k));
  if (!left.length) { used = used.filter((k) => !all.includes(k)).concat(used.slice(-1)); left = all.filter((k) => !used.includes(k)); }
  const key = left[Math.min(left.length - 1, Math.floor(rnd() * left.length))];
  return { key, used: used.concat([key]) };
}
const triviaAt = (deck, key) => (deck[key[0] === 'h' ? 'hard' : 'easy'] || [])[Number(key.slice(1))] || ['', ''];
/* What this turn of the game is: null when no game is on and none was asked for. */
function triviaTurn(deck, was, heard, at, rnd) {
  const on = !!(was && was.on && at < Number(was.until || 0));
  if (on && TRIVIA_STOP.test(heard)) return { state: { on: false, used: was.used }, note: ' The trivia game is over now. Thank them for playing, say one happy thing, and do not ask another question.' };
  const start = TRIVIA_START.test(heard) && !TRIVIA_STOP.test(heard);
  if (!on && !start) return null;
  const tail = ' Say it in your own turned-around way, in easy words, but keep the question itself clear. At most 35 words in all. No scores, and nobody loses.';
  const used = (was && was.used) || [];
  const level = triviaLevel(heard, on ? was.level : 'easy');
  if (!on || start || level !== was.level) {
    const d = triviaDraw(deck, level, used, rnd);
    return { state: { on: true, level, key: d.key, used: d.used, tries: 0 }, note: ' The Star Wars trivia game is on. Say one tiny, happy thing, then ask exactly this question and do not give the answer: "' + triviaAt(deck, d.key)[0] + '"' + tail };
  }
  const now = triviaAt(deck, was.key), d = triviaDraw(deck, level, used, rnd), next = triviaAt(deck, d.key);
  const last = Number(was.tries || 0) >= 1;
  return { state: Object.assign({}, was), next: { on: true, level, key: d.key, used: d.used, tries: 0 },
    note: ' The Star Wars trivia game is on. You asked: "' + now[0] + '" The right answer is: ' + now[1] + '. Judge kindly what they just said: speech is often heard wrong, so anything that sounds close, or a short part of the answer, is right. ' +
      (last ? 'You must begin with [NEXT] or [OTHER], exactly. ' : 'Begin with one of these tags, exactly. ') + '[NEXT] if they are right' + (last ? ' or wrong' : '') + ', if they say they do not know, or if they ask for the answer or a new question: cheer if right, or kindly give the answer if not, then ask exactly this: "' + next[0] + '" ' +
      (last ? '' : '[STAY] if they are wrong: say it was a good try, give one small hint without the answer, and ask the same question again. ') +
      '[OTHER] if they are talking about something else: just answer that, do not ask a question from the game, and do not bring the game back up.' + tail };
}

async function radioLine(text, voiceId, deps, store) {
  const id = 'radio-' + require('crypto').createHash('sha256').update([voiceId, deps.voiceModel || '', JSON.stringify(deps.voiceSettings || ''), text].join('|')).digest('hex').slice(0, 24);
  try { const k = await store.get(id, { type: 'arrayBuffer' }); if (k && k.byteLength > 2000) return Buffer.from(k); } catch (_) {}
  const buf = await (deps.speak || elevenPcm)(sayable(text), voiceId, deps);
  if (!buf || !buf.length) throw new Error('empty_voice');
  const even = buf.subarray(0, buf.length - (buf.length % 2));
  try { await store.set(id, even); } catch (_) {}
  return even;
}

// X-Bytes: how long the answer is, so a board on slow Wi-Fi knows when it can start to speak without running dry
function sound(buf, heard, said, house) {
  return {
    statusCode: 200,
    headers: Object.assign({ 'Content-Type': 'audio/L16; rate=16000; channels=1', 'Cache-Control': 'no-store', 'X-Heard': encodeURIComponent(heard || ''), 'X-Said': encodeURIComponent(said || ''), 'X-Bytes': String(buf.length) }, house ? { 'X-House': house } : {}, CORS),
    body: buf.toString('base64'),
    isBase64Encoded: true,
  };
}

async function openStore(event) {
  const { getStore, connectLambda } = require('@netlify/blobs');
  try { if (event) connectLambda(event); } catch (_) {}
  return getStore('head_talk');
}

/* A sold robot's own places to keep things. Only the robots it lives with are in the room, so it never waits for one of Dr. O's to answer. */
function unitDeps(unit, deps, store) {
  const out = Object.assign({}, deps, { store: units.scopedBlobs(store, unit), director: async () => ({ seats: unit.mates.filter((r) => SEATS[r]).map((r) => ({ id: SEATS[r][0], alive: true })) }) });
  const db = deps.companyStore || dbCompanyStore(deps.env);
  if (db) { out.companyStore = units.scopedQuick(db, unit); out.saidStore = units.scopedSaid(out.companyStore, unit); }
  return out;
}

const waiting = (on, every) => ({ statusCode: 204, headers: Object.assign({ 'Cache-Control': 'no-store', 'X-On': on ? '1' : '0', 'X-Every': String(every) }, CORS), body: '' });

/* 2026-11-20 night, Dr. O: the tablet game with the twins speaking from their own bodies, their lines kept on the SD card in each board.
   POST ?robot=astri&line=c4 -> that twin's game line from al-panel/twins-lines.json, as raw 16 kHz sound in the twin's own voice, made once and kept.
   The board fetches each line once and keeps it on its card, so a game needs no website. Only lines in that file can be asked for. */
async function gameLine(event, deps, robot, voiceId, key) {
  const lines = (deps.twinLines || TWIN_LINES).twins || {};
  const own = (PERSONAS[robot] && PERSONAS[robot].lines) || {};      // Reggie's few lines are in his own file
  const text = (lines[robot] && lines[robot].lines && lines[robot].lines[key]) || (Object.prototype.hasOwnProperty.call(own, key) ? own[key] : '');
  if (!text) return json(404, { error: 'unknown_line' });
  let store = deps.store;
  try { if (!store) store = await openStore(event); } catch (_) { return json(503, { error: 'store_unavailable' }); }
  const id = 'line-' + require('crypto').createHash('sha256').update([robot, voiceId, pitchFor(robot, deps.robots || ROBOTS), text].join('|')).digest('hex').slice(0, 40);
  try { const kept = await store.get(id, { type: 'arrayBuffer' }); if (kept && kept.byteLength) return sound(Buffer.from(kept), '', text); } catch (_) {}
  try {
    const buf = lower(await (deps.speak || elevenPcm)(sayable(text), voiceId, deps), pitchFor(robot, deps.robots || ROBOTS));
    if (!buf || !buf.length) throw new Error('empty_voice');
    try { await store.set(id, buf); } catch (_) {}
    return sound(buf, '', text);
  } catch (e) {
    return json(502, { error: 'voice_failed', detail: String((e && e.message) || e).slice(0, 80) });
  }
}

/* Each board tells the website its address on the Wi-Fi when it checks in (fireside poll, &ip=), so Astri's board, which serves the game page, can
   tell the tablet where Astro is. Addresses older than ten minutes are not given out. */
async function peers(event, deps) {
  let store = deps.store;
  try { if (!store) store = await openStore(event); } catch (_) { return json(503, { error: 'store_unavailable' }); }
  const now = deps.now ? deps.now() : new Date();
  const out = {};
  for (const id of ['astro', 'astri']) {
    out[id] = '';
    try { const v = await store.get(id + '-ip', { type: 'json' }); if (v && v.ip && now.getTime() - Number(v.at || 0) < 600000) out[id] = 'http://' + v.ip + ':8000'; } catch (_) {}
  }
  return json(200, out);
}

async function fireside(event, deps, fs, robot, entry, voiceId, a, q) {
  const seat = SEATS[robot];
  if (!seat) return json(404, { error: 'no_seat' });
  const director = deps.director || defaultDirector;
  const call = (action, more) => director(Object.assign({ action, room: ROOM, seat: seat[0], name: seat[1] }, more || {}));
  let store = deps.store;
  try { if (!store) store = await openStore(event); } catch (_) { return json(503, { error: 'store_unavailable' }); }

  if (fs === 'done') {
    const cue = String(q.cue || '').slice(0, 60);
    let said = '';
    try { const k = await store.get('fs-' + cue, { type: 'json' }); said = (k && k.said) || ''; } catch (_) {}
    await call('done', { cue, said });
    return waiting(true, 1);
  }
  /* his board sends the list of what is on his card, only after the page asked to see it or something on it was changed */
  if (fs === 'card') {
    if (!entry.dr_panel || !entry.card_notes) return json(404, { error: 'no_card' });
    const now = deps.now ? deps.now() : new Date(), c = await cardGet(robot, deps, store);
    const text = (event.isBase64Encoded ? Buffer.from(event.body || '', 'base64') : Buffer.from(event.body || '', 'binary')).toString('utf8').slice(0, cardNotes.MAX_NOTES);
    await cardSet(robot, Object.assign(c, { list: text, listed: now.getTime() }), now, deps, store);
    return json(200, { ok: true });
  }
  if (fs !== 'poll') return json(400, { error: 'unknown_fireside_step' });
  const ip = String(q.ip || '');
  if (/^\d{1,3}(\.\d{1,3}){3}$/.test(ip)) { try { await store.setJSON(robot + '-ip', { ip, at: (deps.now ? deps.now() : new Date()).getTime() }); } catch (_) {} }

  const v = await call('poll', { passes: true });
  if (!v || !('on' in v)) return json(502, { error: 'director_unreachable' });
  /* Reggie stops listening to the room only for a chat he is in. Astra and Ted talk by themselves for a long time, and he would seem broken. */
  const away = !!(entry.dr_panel && v.on && v.staged === false);
  if (entry.dr_panel && entry.card_notes && (!v.on || away)) {
    const now = deps.now ? deps.now() : new Date(), c = await cardGet(robot, deps, store), done = String(q.opdone || '').slice(0, 40), full = String(q.opfull || '').slice(0, 40);
    if (done && c.line.some((x) => x.id === done)) { c.line = c.line.filter((x) => x.id !== done); c.full = false; await cardSet(robot, c, now, deps, store); }
    else if (full && !c.full && c.line.some((x) => x.id === full)) { c.full = true; await cardSet(robot, c, now, deps, store); }
    const op = (c.full && c.line.find((x) => x.op !== 'add')) || c.line[0];      // a full card: taking something off comes first
    if (op) {
      const w = waiting(false, 1);
      Object.assign(w.headers, { 'X-Op': op.op, 'X-Op-Id': op.id, 'X-Op-Kind': op.kind || '', 'X-Op-Text': encodeURIComponent(op.text || ''), 'X-Day': labDay(now) });
      return w;
    }
  }
  if (away) return waiting(false, 20);
  const every = Math.max(1, Number(v.every) || (v.on ? 1 : 20));
  const cue = v.on && v.cue && v.cue.id ? v.cue : null;
  if (!cue) return waiting(!!v.on, every);
  const panel = await panelGet(robot, deps, store, entry);
  try { if (await store.get('fs-' + cue.id, { type: 'json' })) return waiting(true, 1); } catch (_) {}   // this turn was already answered

  try {
    let saved = deps.saved;
    if (!saved) { saved = {}; try { saved = await sun.effectiveSettings(await sun.openStore(event), a.who); } catch (_) {} }
    // 2026-12-25: a turn ends where a sentence does. Teddy's stopped at "Owen and Charlotte c", cut at 400 letters.
    const said = scrubNames(wholeSentences(str(await (deps.ask || defaultAsk(Object.assign({}, deps, { saved })))(systemPrompt(entry, await familyKept(store, entry)) + careNote(robot, entry, panel) + pantryNote(robot, entry, panel) + twinVoice(robot, entry) + (v.home ? topicNote(v.topic, true, !!panel.dog) : ''), [{ role: 'user', text: String(cue.ask || '').slice(0, 4000) }]), 2000), 400));
    if (!said || /^\W*pass\b/i.test(said) || noNotice(robot, entry, said) !== said) throw new Error('empty_reply');      // PASS: offered the floor to add something and has nothing, so nothing is said
    const buf = soften(lower(await (deps.speak || elevenPcm)(sayable(said), voiceId, deps), pitchFor(robot, deps.robots || ROBOTS)), robot, gainFor(robot, panel));
    if (!buf || !buf.length) throw new Error('empty_voice');
    try { await store.setJSON('fs-' + cue.id, { said }); } catch (_) {}
    await rememberSaid(robot, said, deps, store);
    await call('speaking', { cue: cue.id, said });
    const r = sound(buf, '', said);
    r.headers['X-Cue'] = cue.id; r.headers['X-On'] = '1';
    return r;
  } catch (e) {
    try { await store.setJSON('fs-' + cue.id, { said: '' }); } catch (_) {}
    await call('done', { cue: cue.id, said: '' });                 // the floor moves on instead of waiting 75 seconds for her
    return waiting(true, 1);
  }
}

exports.handler = async (event, deps = {}) => {
  if (event.httpMethod === 'OPTIONS') return { statusCode: 204, headers: CORS, body: '' };
  if (event.httpMethod !== 'POST') return json(405, { error: 'post_only' });
  const unit = await units.fromRequest(event, deps);      // a robot that was sold, with its own ID and key (2026-12-29)
  if (unit && !unit.ok) return json(unit.code, { error: unit.error });
  const a = unit ? { ok: true, who: 'unit-' + unit.id } : await sun.authorized(event, deps.env, deps.loadCfg);
  if (!a.ok) return json(a.code, { error: a.error });

  const q = event.queryStringParameters || {};
  const robot = unit ? unit.robot : String(q.robot || '').toLowerCase().replace(/[^a-z0-9-]/g, '').slice(0, 40);
  const personas = deps.personas || PERSONAS;
  let entry = personas[robot];
  if (unit) {
    /* The fireside chat and the tablet game's address book belong to Dr. O's own robots. */
    if (q.fireside) return waiting(false, 3600);
    if (q.peers) return json(404, { error: 'not_for_this_robot' });
    if (entry) entry = Object.assign({}, entry, { family_env: undefined, family_blob: undefined, home_news: undefined, dr_panel: undefined });      // never Dr. O's family notes or her panel
    try { deps = unitDeps(unit, deps, deps.store || await openStore(event)); } catch (_) { return json(503, { error: 'store_unavailable' }); }
  }
  let voiceId = voiceFor(robot, deps.robots || ROBOTS);
  if (!entry || !entry.prompt || !voiceId) return json(404, { error: 'unknown_robot' });
  /* 2026-12-24, Dr. O: "I want him to use his" ElevenLabs. A robot with "own_account" hears and speaks on its owner's ElevenLabs account as soon as the owner's key is in that
     private Netlify setting; until then it uses the site's. Nothing on the board changes. If the owner's key stops working the plushie goes quiet; it never falls back to ours.
     The owner's account may hold the voice under another id, so that can be set too. Neither is ever written in this repository. */
  if (entry.own_account) {
    const env = deps.env || process.env;
    const key = String(env[entry.own_account.key_env] || '').trim(), voice = String(env[entry.own_account.voice_env] || '').trim();
    if (key) { deps = Object.assign({}, deps, { env: Object.assign({}, env, { ELEVENLABS_API_KEY: key }) }); if (/^[A-Za-z0-9]{10,40}$/.test(voice)) voiceId = voice; }
  }
  if (entry.voice_model) deps = Object.assign({}, deps, { voiceModel: entry.voice_model, voiceSettings: entry.voice_settings });

  if (q.line) return await gameLine(event, deps, robot, voiceId, String(q.line));
  if (q.peers) return await peers(event, deps);
  /* 2026-12-24, Dr. O: a robot with "hum_lines" says a short "Mmm..." while she thinks, so nobody waits in silence. The board fetches them once when it is switched on (&hum=0, 1, 2),
     and plays one only when the last answer had X-Hum: 1, so never while she and her friend are chatting. */
  if (q.hum !== undefined) {
    const line = [].concat(entry.hum_lines || [])[Number(q.hum)];
    if (!line) return json(404, { error: 'no_hum' });
    try {
      let st = deps.store; if (!st) st = await openStore(event);
      return sound(soften(lower(await radioLine(line, voiceId, deps, st), pitchFor(robot, deps.robots || ROBOTS)), robot), '', line);
    } catch (e) { return json(502, { error: 'voice_failed', detail: String((e && e.message) || e).slice(0, 80) }); }
  }
  const fs = String(q.fireside || '');
  if (fs) return await fireside(event, deps, fs, robot, entry, voiceId, a, q);

  /* THE ORB'S TOUCH, 2026-12-22: a robot with a "touch_line" is woken by a touch, not by a voice. The board sends &touch=1 with no sound, and gets the greeting, made once in his
     voice and kept. It starts a new visit, so the last child's name and house are forgotten. The board sends a touch only while the orb is asleep, and ignores a touch during a
     visit, so nobody is sorted twice. 2026-12-22, on the bench: a touch right after a visit (or after the board restarted) was answered with silence while the website still
     counted the old visit, so the website no longer second-guesses the board. */
  if (String(q.touch || '') === '1' && entry.touch_line) {
    let st = deps.store;
    try { if (!st) st = await openStore(event); } catch (_) { return json(503, { error: 'store_unavailable' }); }
    const at = (deps.now ? deps.now() : new Date()).getTime();
    try {
      const hello = soften(lower(await radioLine(entry.touch_line, voiceId, deps, st), pitchFor(robot, deps.robots || ROBOTS)), robot);
      const fresh = { house: '', messages: [{ role: 'user', text: '[A child has just touched the orb.]' }, { role: 'assistant', text: entry.touch_line }] };
      if (entry.houses) await keptSet(robot + '-visit', fresh, new Date(at), deps, st);
      else { try { await st.setJSON(robot + '-chat', Object.assign({ at }, fresh)); } catch (_) {} }
      await rememberSaid(robot, entry.touch_line, deps, st);
      return sound(hello, '', entry.touch_line);
    } catch (e) {
      return json(502, { error: 'turn_failed', detail: String((e && e.message) || e).slice(0, 80) });
    }
  }

  const whole = event.isBase64Encoded ? Buffer.from(event.body || '', 'base64') : Buffer.from(event.body || '', 'binary');
  /* 2027-01-02, Dr. O: Reggie keeps facts and memories on his own card, and sends them after the sound (_card-notes.js). Only a robot with "card_notes" does. */
  const hdr = event.headers || {}, card = entry.card_notes ? String(hdr['x-card'] || hdr['X-Card'] || '') : '';
  const { pcm, notes } = entry.card_notes ? cardNotes.split(whole, hdr['x-notes'] || hdr['X-Notes']) : { pcm: whole, notes: '' };
  if (pcm.length < MIN_BYTES) return json(400, { error: 'too_short' });
  if (pcm.length > MAX_BYTES) return json(413, { error: 'too_long' });

  let store = deps.store;
  try { if (!store) store = await openStore(event); } catch (_) { return json(503, { error: 'store_unavailable' }); }

  const now = deps.now ? deps.now() : new Date();
  const day = now.toISOString().slice(0, 10);
  let used = 0;
  try { used = Number(await store.get(robot + '-day-' + day, { type: 'json' })) || 0; } catch (_) {}
  if (used >= (deps.dailyTurns || entry.daily_turns || DAILY_TURNS)) return quiet('day_used', '');

  let [company, panel] = await Promise.all([companyGet(robot, deps, store), panelGet(robot, deps, store, entry)]);
  const checked = company && company.day === day ? Number(company.checked) || 0 : 0;
  const inCompany = !!(company && company.on && now.getTime() < Number(company.until || 0));
  if (inCompany && checked >= (deps.companyDayBytes || COMPANY_DAY_BYTES)) return quiet('company_used', '');
  if (inCompany) company = await companySet(robot, Object.assign({}, company, { day, checked: checked + pcm.length }), now, deps, store);

  try {
    const heard = fixHeard(str(await (deps.listen || boxTest.listen)(pcm, deps), 400), robot);
    if (!heard || heard.replace(/[^\p{L}\p{N}]/gu, '').length < 2) return quiet('didnt_hear', heard);
    if (entry.sibling && /^\W*h*m{2,}\W*$/i.test(heard)) return quiet('hum', heard);      // her friend's "Mmm..."
    let pair = null;
    if (entry.sibling && String(q.asleep || '') !== '1') {
      pair = await keptGet(PAIR_KEY, deps, store);
      const on = !!(pair && pair.on && now.getTime() < Number(pair.until || 0)), recent = !!(pair && now.getTime() - Number(pair.at || 0) < PAIR_MS);
      const lines = (pair && pair.lines) || [], lastLine = lines[lines.length - 1];
      const start = pairStart(entry, heard, robot);
      let mineNow = null;
      if (start) {
        if (start.first !== robot) return quiet('pair_waiting', heard);
        mineNow = { on: true, id: String(now.getTime()), topic: start.topic, lines: [] };
        await keptSet(AUTO_KEY, { next: now.getTime() + AUTO_GAP_MS }, now, deps, store);
      } else if ((on || recent) && PAIR_STOP.test(heard) && !(lastLine && PAIR_STOP.test(lastLine.text))) {
        await keptSet(AUTO_KEY, { next: now.getTime() + AUTO_REST_MS }, now, deps, store);
        if (on) await keptSet(PAIR_KEY, Object.assign({}, pair, { on: false }), now, deps, store);
        return quiet('pair_stopped', heard);
      } else if (on && lines.some((l) => soundsLike(heard, l.text, 0.5))) {
        if (!lastLine || lastLine.id === robot || !soundsLike(heard, lastLine.text, 0.5)) return quiet('pair_waiting', heard);
        mineNow = pair;
      } else if (recent && lastLine && soundsLike(heard, lastLine.text, 0.7)) return quiet('pair_over', heard);
      if (mineNow) {
        const other = PERSONAS[entry.sibling].name, last = mineNow.lines.length + 1 >= (mineNow.auto ? AUTO_LINES : PAIR_LINES);
        let set = deps.saved;
        if (!set) { set = {}; try { set = await sun.effectiveSettings(await sun.openStore(event), a.who); } catch (_) {} }
        let line = scrubNames(wholeLine(await (deps.ask || defaultAsk(Object.assign({}, deps, { saved: set, maxTokens: 160 })))(systemPrompt(entry, (await familyKept(store, entry)) || familyFrom(event, entry)) + holidayNote(entry, now) + pairNote(other, last), pairMessages(mineNow, robot, other)), 320));
        if (!line) return quiet('nothing_left', heard);
        if (nameAt(PERSONAS[entry.sibling], line.split(/\s+/).slice(0, 4).join(' ')) < 0) line = other + ', ' + line;      // Dr. O: they say the name first
        const voice = soften(lower(await (deps.speak || elevenPcm)(sayable(line), voiceId, deps), pitchFor(robot, deps.robots || ROBOTS)), robot, gainFor(robot, panel));
        if (!voice || !voice.length) throw new Error('empty_voice');
        if (!start) {      // stopped, or already answered, while she was thinking
          const still = await keptGet(PAIR_KEY, deps, store);
          if (!still || !still.on || still.id !== mineNow.id || (still.lines || []).length !== mineNow.lines.length) return quiet('pair_stopped', heard);
        }
        const then = deps.now ? deps.now() : new Date();
        await keptSet(PAIR_KEY, { on: !last, id: mineNow.id, topic: mineNow.topic, auto: !!mineNow.auto, lines: mineNow.lines.concat([{ id: robot, text: line }]), until: then.getTime() + PAIR_MS }, then, deps, store);
        await rememberSaid(robot, line, deps, store);
        try { await store.setJSON(robot + '-day-' + day, used + 1); } catch (_) {}
        return sound(voice, heard, line);
      }
      if (!on) pair = null;
    }
    /* 2026-12-22, Dr. O's Serial Monitor: Mayan Man asked "What else would you like to know?" and her answer was ignored (not_called) because it did not
       say his name. A robot with "follow_ms" answers without its name for that long after it last spoke. */
    let following = false, lastSpoke = null;
    if (entry.follow_ms) {
      lastSpoke = await keptGet(robot + '-spoke', deps, store);
      following = !!(entry.only_when_called && lastSpoke && now.getTime() - Number(lastSpoke.at || 0) < Number(entry.follow_ms));
    }
    const needsHelp = !!(entry.grown_up_line && NEEDS_GROWN_UP.test(heard));      // a child who is hurt or scared is answered without a name, and at nap time too
    if (!following && !needsHelp && notCalled(entry, heard)) return quiet('not_called', heard);
    /* 2026-12-24, Dr. O: Yoda's card. A robot with "nap_words" and no sibling takes "Yoda, volume up", "Yoda, nap time" and "Yoda, wake up", as the plushies do. Nap time needs his
       name, because children put their own plushies to bed. "Wake up" is a command only while he naps; the rest of the time it is something to answer. */
    let plush = entry.sibling || entry.nap_words ? plushCommand(entry, heard) : '';
    if (entry.nap_words && ((plush === 'wake' && String(q.asleep || '') !== '1') || (plush === 'sleep' && nameAt(entry, heard) < 0))) plush = '';
    if (entry.radio && entry.follow_ms && String(q.asleep || '') !== '1' && !plush) await keptSet(robot + '-spoke', {}, now, deps, store);      // his radio and trivia answers keep the talk open too
    if (entry.sibling && !plush && await siblingTurn(entry, heard, robot, store, now, deps.saidStore || dbSaidStore(deps.env))) return quiet('for_someone_else', heard);
    // voice commands (2026-11-22). While the board is asleep by voice (&asleep=1) the only thing it listens for is "wake up".
    const command = plush || voiceCommand(heard, robot);
    if (String(q.asleep || '') === '1' && !needsHelp) return command === 'wake' ? doIt('wake', heard) : quiet('asleep', heard);
    const asked = companyCommand(heard, robot);
    if (asked) {
      for (const id of asked.who) {
        const was = id === robot ? company : await companyGet(id, deps, store);
        const kept = { day, checked: was && was.day === day ? Number(was.checked) || 0 : 0 };
        await companySet(id, asked.what === 'on' ? Object.assign(kept, { on: true, until: now.getTime() + COMPANY_MS, open: 0 }) : Object.assign(kept, { on: false }), now, deps, store);
      }
      const line = asked.what === 'on' ? COMPANY_ON_LINE : COMPANY_OFF_LINE;
      const say = soften(lower(await (deps.speak || elevenPcm)(line, voiceId, deps), pitchFor(robot, deps.robots || ROBOTS)), robot, gainFor(robot, panel));
      if (!say || !say.length) throw new Error('empty_voice');
      await rememberSaid(robot, line, deps, store);
      return sound(say, heard, line);
    }
    if (command) return doIt(command, heard);
    if (entry.grown_up_line && NEEDS_GROWN_UP.test(heard)) {
      const help = soften(lower(await (deps.speak || elevenPcm)(entry.grown_up_line, voiceId, deps), pitchFor(robot, deps.robots || ROBOTS)), robot, gainFor(robot, panel));
      if (!help || !help.length) throw new Error('empty_voice');
      await rememberSaid(robot, entry.grown_up_line, deps, store);
      if (entry.radio) await keptSet(robot + '-radio', { on: false }, now, deps, store);      // big Yoda takes over
      return sound(help, heard, entry.grown_up_line);
    }
    const volume = entry.voice_volume && !entry.sibling ? volumeCommand(heard) : '';
    if (volume) return doIt(volume, heard);
    const playing = entry.trivia ? await keptGet(robot + '-trivia', deps, store) : null;
    const playOn = !!(playing && playing.on && now.getTime() < Number(playing.until || 0));
    if (entry.radio) {
      const r = entry.radio;
      const deep = (buf) => soften(lower(buf, pitchFor(robot, deps.robots || ROBOTS)), robot);      // big Yoda only
      const small = (buf) => soften(buf, robot);      // Grogu: the same strength as big Yoda, and nothing else changed
      const babyDeps = Object.assign({}, deps, { voiceSettings: r.voice_settings || deps.voiceSettings });      // each has his own voice settings
      const call = await keptGet(robot + '-radio', deps, store);
      const on = !!(call && call.on && now.getTime() < Number(call.until || 0));
      const stay = (buf) => (deps.now ? deps.now() : new Date()).getTime() + Math.round(buf.length / 32) + FORGET_MS;
      if (on && RADIO_END.test(heard)) {
        const [bye, back] = await Promise.all([radioLine(r.bye_line, r.voice_id, babyDeps, store), radioLine(r.back_line, voiceId, deps, store)]);
        await keptSet(robot + '-radio', { on: false }, now, deps, store);
        await rememberSaid(robot, r.bye_line + ' ' + r.back_line, deps, store);
        return sound(Buffer.concat([small(bye), radioSound.shut(), deep(back)]), heard, r.bye_line + ' ' + r.back_line);
      }
      if (!on && RADIO_CALL.test(heard) && !RADIO_NOT.test(heard) && !(playOn && BARE_BABY.test(heard))) {
        const [calling, hello] = await Promise.all([radioLine(r.call_line, voiceId, deps, store), radioLine(r.hello_line, r.voice_id, babyDeps, store)]);
        const buf = Buffer.concat([deep(calling), radioSound.open(), small(hello), radioSound.over()]);
        await keptSet(robot + '-radio', { on: true, until: stay(buf), messages: [{ role: 'user', text: 'Big Yoda has just called you on the radio.' }, { role: 'assistant', text: r.hello_line }] }, now, deps, store);
        await rememberSaid(robot, r.call_line + ' ' + r.hello_line, deps, store);
        return sound(buf, heard, r.call_line + ' ' + r.hello_line);
      }
      if (on) {
        if (ASSISTANT.test(heard)) return quiet('for_someone_else', heard);
        const from = await whoSaidIt(heard, robot, store, now, deps.saidStore || dbSaidStore(deps.env));
        if (from.id) return quiet(from.id === robot ? 'own_voice' : 'for_someone_else', heard);
        let saved = deps.saved;
        if (!saved) { saved = {}; try { saved = await sun.effectiveSettings(await sun.openStore(event), a.who); } catch (_) {} }
        const messages = (Array.isArray(call.messages) ? call.messages : []).concat([{ role: 'user', text: heard }]).slice(-7);
        while (messages.length && messages[0].role !== 'user') messages.shift();
        const sys = systemPrompt({ prompt: r.prompt }, familyFrom(event, entry)) + ' Most important of all: you are Grogu, the baby, so answer with only two or three tiny bits of one to four words each.';
        const said = scrubNames(str(endAtSentence(await (deps.ask || defaultAsk(Object.assign({}, deps, { saved })))(sys, messages), r.max_chars), r.max_chars));
        if (!said) return quiet('nothing_left', heard);
        const voice = await (deps.speak || elevenPcm)(sayable(said), r.voice_id, babyDeps);
        if (!voice || !voice.length) throw new Error('empty_voice');
        const buf = Buffer.concat([small(voice), radioSound.over()]);
        await keptSet(robot + '-radio', { on: true, until: stay(buf), messages: messages.concat([{ role: 'assistant', text: said }]) }, now, deps, store);
        await rememberSaid(robot, said, deps, store);
        try { await store.setJSON(robot + '-day-' + day, used + 1); } catch (_) {}
        return sound(buf, heard, said);
      }
    }
    let media = entry.card_media ? mediaCommand(heard) : '';
    /* 2026-12-31: Reggie's card holds stories and no songs, so a song is only something to talk about. &nostories=1 means his card has none yet, so he tells a tiny one himself. */
    if (entry.card_media === 'stories' && (media === 'song' || (media === 'story' && String(q.nostories || '') === '1'))) media = '';
    if (media) return doIt(media, heard);
    if (ASSISTANT.test(heard)) return quiet('for_someone_else', heard);
    const from = await whoSaidIt(heard, robot, store, now, deps.saidStore || dbSaidStore(deps.env));
    const speaker = from.id;
    if (speaker === robot) return quiet('own_voice', heard);
    let called = false;
    if (inCompany) {
      if (speaker) return quiet('company', heard);       // another robot's words never start a chat between them
      called = CALLED[robot].test(heard) || (robot === 'astri' && /\bastra\b/i.test(heard) && !(await anyConnected(['astra'], deps)));   // speech to text often writes Astri as Astra
      const others = Object.keys(CALLED).some((id) => id !== robot && CALLED[id].test(heard));
      if (!called && (others || now.getTime() >= Number(company.open || 0))) return quiet('company', heard);
    }
    const to = addressedTo(heard);
    if (SEATS[robot] && to.length && !to.includes(SEATS[robot][0]) && await anyConnected(to, deps)) return quiet('for_someone_else', heard);

    let history = [], house = '';
    const keep = Number(entry.keep) || KEEP;      // the orb keeps the whole visit, so the name, the age and the three answers are not lost
    /* 2026-12-22, Dr. O: "he forgets my name a lot". The site's storage can be a minute behind, so a turn could read the visit from before the name was said.
       The orb's visit is now kept in the same quick place as Yoda's radio, and lasts "forget_ms" (five quiet minutes for the orb) instead of two. */
    const forget = Number(entry.forget_ms) || FORGET_MS;
    try {
      /* 2026-12-24, Dr. O: "She asked me who I am several times within a conversation." Princess read her last turns from the slow storage, so she could miss what was just said.
         She and Puppy now use the same quick place as the orb. */
      const h = entry.houses || entry.sibling ? await keptGet(robot + '-visit', deps, store) : await store.get(robot + '-chat', { type: 'json' });
      if (h && Array.isArray(h.messages) && now.getTime() - Number(h.at || 0) < forget) { history = h.messages; house = entry.houses ? String(h.house || '') : ''; }
    } catch (_) {}
    let saved = deps.saved;
    if (!saved) { saved = {}; try { saved = await sun.effectiveSettings(await sun.openStore(event), a.who); } catch (_) {} }
    const said_by = speaker && SEATS[speaker] ? SEATS[speaker][1] : '';
    const userText = said_by ? '[' + said_by + ' is right beside you and just said this to you. Answer ' + said_by + ' by name, the way you always talk to them, and you can ask them something back.] ' + (from.text || heard) : heard;
    const messages = history.concat([{ role: 'user', text: userText }]).slice(-keep - 1);
    while (messages.length > 1 && messages[0].role !== 'user') messages.shift();
    /* Only a person can ask him to remember something, never another robot, and only words said to him. */
    const keepThis = entry.card_notes && !speaker ? cardNotes.toRemember(heard) : '';
    const cardNote = entry.card_notes ? cardNotes.note(cardNotes.pick(notes, [heard].concat(history.slice(-2).map((x) => String(x.text || ''))).join(' ')), keepThis, card) : '';
    const game = entry.trivia ? triviaTurn(entry.trivia, playing, heard, now.getTime(), deps.random || Math.random) : null;
    let tag = '';
    /* The orb's house: the wizard ends the answer that names the house with [HOUSE: red|green|blue|yellow]. The tag is taken out before he speaks, kept for the visit, and
       sent to the board as X-House so the orb takes the house colors. The first house of a visit is the only one. */
    const HOUSE_TAG = /\[\s*HOUSE\s*:\s*(red|green|blue|yellow)\s*\]/i;
    const unhouse = (t) => { if (!entry.houses) return t; const m = HOUSE_TAG.exec(String(t || '')); if (m && !house) house = m[1].toLowerCase(); return String(t || '').replace(/\[\s*HOUSE\s*:[^\]]*\]\s*/gi, ''); };
    const housed = entry.houses && house ? ' This child is already in the ' + ({ red: 'Gryffindor', green: 'Slytherin', blue: 'Ravenclaw', yellow: 'Hufflepuff' }[house] || '') + ' house for this visit. Never sort anyone again and never write a house tag.' : '';
    /* The orb's growing home (Dr. O, 2026-12-22: "each time they ask he adds a room"). Each new room he describes ends with [ROOM: its name], taken out before he speaks.
       The rooms are kept across visits (not who asked, only the rooms), so his home keeps growing and he never shows the same room twice. */
    let rooms = [];
    if (entry.rooms) { try { const k = await store.get(robot + '-rooms', { type: 'json' }); if (Array.isArray(k)) rooms = k.map(String).slice(-40); } catch (_) {} }
    const newRooms = [];
    const unroom = (t) => { if (!entry.rooms) return t; String(t || '').replace(/\[\s*ROOM\s*:\s*([^\]]{1,60})\]/gi, (_, n) => { newRooms.push(n.trim()); return ''; }); return String(t || '').replace(/\[\s*ROOM\s*:[^\]]*\]\s*/gi, ''); };
    /* 2026-12-22, Dr. O: the Professor and the Christmas Bear are told today's date, in her time zone (Eastern, Dayton, Ohio), and the days left until Christmas. */
    const dateNote = entry.date_aware ? todayNote(now) : '';
    const roomNote = entry.rooms ? (rooms.length ? ' Rooms of your home you have already shown visitors, never to be shown again as new: ' + rooms.join(', ') + '. Your home now has all of these.' : ' You have not shown any rooms of your home to visitors yet.') : '';
    let turned = false;
    const next = entry.sibling && history.length ? await keptGet(AUTO_KEY, deps, store) : null;
    const mayTurn = !!(entry.sibling && history.length && !(next && now.getTime() < Number(next.next || 0)) && !STUDYING.test(heard) && !STUDYING.test(String((history[history.length - 1] || {}).text || '')));
    const unturn = (t) => { if (!entry.sibling) return t; if (mayTurn && String(t || '').search(FRIEND_TAG) >= 0) turned = true; return String(t || '').replace(FRIEND_TAG, ''); };
    const untag = (t) => { t = unturn(unroom(unhouse(t))); if (!game) return t; const m = /\[\s*(NEXT|STAY|OTHER)\s*\]/i.exec(String(t || '')); if (m) tag = m[1].toUpperCase(); return String(t || '').replace(/\[\s*(?:NEXT|STAY|OTHER)\s*\]\s*/gi, ''); };
    const recent = [heard].concat(history.slice(-2).map((x) => String(x.text || ''))).join(' ');
    const brief = entry.chat_chars && !pair && !STUDYING.test(recent) && !SERIOUS.test(recent) && !MEDICAL.test(recent) ? Number(entry.chat_chars) : 0;
    const trim = (t) => {
      if (!entry.chat_chars) return t;
      const i = brief && mayTurn ? String(t || '').search(FRIEND_TAG) : -1;      // her words to her friend are kept, so they can still start talking on their own
      return i >= 0 ? wholeSentences(t.slice(0, i), 110) + ' [TO FRIEND] ' + wholeSentences(t.slice(i).replace(FRIEND_TAG, ''), 150) : wholeSentences(t, brief || entry.max_chars || 400);
    };
    let said = scrubNames(str(endAtSentence(untag(trim(await (deps.ask || defaultAsk(Object.assign({}, deps, { saved, maxTokens: brief ? 120 : Number(entry.max_tokens) || 0 })))(systemPrompt(entry, (await familyKept(store, entry)) || familyFrom(event, entry)) + cardNote + careNote(robot, entry, panel) + pantryNote(robot, entry, panel) + twinVoice(robot, entry) + (inCompany ? COMPANY_NOTE : '') + (now.getTime() < Number(panel.topic_until || 0) ? topicNote(panel.topic, false, !!panel.dog) : '') + (game ? game.note : '') + housed + roomNote + dateNote + holidayNote(entry, now) + (mayTurn ? turnNote(PERSONAS[entry.sibling].name) : '') + (brief ? ' This is ordinary talk: say two short sentences, under twenty-five words in all, and stop.' : ''), messages))), (entry.max_chars || 400) + 40), entry.max_chars || 400));
    if (!said) return quiet('nothing_left', heard);
    said = noNotice(robot, entry, said);
    /* 2026-12-22, Dr. O: Mayan Man's opening line. The first time he is called after "opening_after_ms" of quiet, he says it, word for word, before his answer. */
    if (entry.opening_line && entry.follow_ms && !(lastSpoke && now.getTime() - Number(lastSpoke.at || 0) < Number(entry.opening_after_ms || 600000))) said = entry.opening_line + ' ' + said;

    const buf = soften(lower(await (deps.speak || elevenPcm)(sayable(said), voiceId, deps), pitchFor(robot, deps.robots || ROBOTS)), robot, gainFor(robot, panel));
    if (!buf || !buf.length) throw new Error('empty_voice');

    if (pair) await keptSet(PAIR_KEY, Object.assign({}, pair, { on: false }), now, deps, store);      // a person was answered, so the plushies' own chat is over
    if (turned && nameAt(PERSONAS[entry.sibling], said.split(/(?<=[.!?])\s+/).slice(-2).join(' ')) >= 0) {
      const then = deps.now ? deps.now() : new Date();
      await keptSet(PAIR_KEY, { on: true, auto: true, id: String(then.getTime()), topic: '', lines: [{ id: robot, text: said }], until: then.getTime() + PAIR_MS }, then, deps, store);
      await keptSet(AUTO_KEY, { next: then.getTime() + AUTO_GAP_MS }, then, deps, store);
    }
    if (entry.follow_ms) await keptSet(robot + '-spoke', {}, now, deps, store);
    if (entry.houses || entry.sibling) await keptSet(robot + '-visit', { house, messages: messages.concat([{ role: 'assistant', text: said }]).slice(-keep) }, now, deps, store);
    else { try { await store.setJSON(robot + '-chat', { at: now.getTime(), messages: messages.concat([{ role: 'assistant', text: said }]).slice(-keep) }); } catch (_) {} }
    await rememberSaid(robot, said, deps, store);
    if (newRooms.length) { try { await store.setJSON(robot + '-rooms', rooms.concat(newRooms.filter((n) => !rooms.includes(n))).slice(-40)); } catch (_) {} }
    if (game) {
      const was = game.state, others = Number(was.others || 0), missed = Number(was.tries || 0) >= 1;
      const st = !game.next ? was : tag === 'OTHER' ? (others >= 1 ? { on: false, used: was.used } : Object.assign({}, was, { others: others + 1 }))
        : tag === 'NEXT' || missed ? game.next : Object.assign({}, was, { tries: 1, others: 0 });      // a missing tag is a miss, and the second miss moves on
      await keptSet(robot + '-trivia', Object.assign({}, st, { until: (deps.now ? deps.now() : new Date()).getTime() + Math.round(buf.length / 32) + TRIVIA_MS }), now, deps, store);
    }
    // read again: the panel may have changed it while she was thinking
    const still = called ? await companyGet(robot, deps, store) : null;
    if (still && still.on) await companySet(robot, Object.assign({}, still, { open: (deps.now ? deps.now() : new Date()).getTime() + Math.round(buf.length / 32) + COMPANY_OPEN_MS }), now, deps, store);
    try { await store.setJSON(robot + '-day-' + day, used + 1); } catch (_) {}      // counted only now, after the whole chain worked
    const out = sound(buf, heard, said, house);
    if (keepThis && card === '1' && !cardNotes.tooPrivate(keepThis)) Object.assign(out.headers, { 'X-Remember': encodeURIComponent(keepThis), 'X-Day': labDay(now) });      // the board writes it on his card
    if (entry.hum_lines) out.headers['X-Hum'] = turned ? '0' : '1';
    if (entry.houses) out.headers['X-Visit'] = String(history.length);      // how many lines of this visit he could see, printed by the orb's board
    return out;
  } catch (e) {
    return json(502, { error: 'turn_failed', detail: String((e && e.message) || e).slice(0, 80) });
  }
};

/* for robot-units.js: a character with both words and a voice for a board */
exports.knows = (robot) => !!(PERSONAS[robot] && PERSONAS[robot].prompt && voiceFor(robot));
/* for twin-panel.js */
exports.twins = { IDS: Object.keys(CALLED), COMPANY_MS, companyGet, companySet, panelGet: (deps, store) => panelGet('astri', deps, store), panelSet: (v, now, deps, store) => keptSet(PANEL_ID, v, now, deps, store), careOf, pantryOf, openStore, ROOM };
/* for dog-panel.js */
exports.dogs = { IDS: DOGS, CARD_SHOWN_MS, get: dogGet, set: (robot, v, now, deps, store) => keptSet('dog-' + robot, v, now, deps, store), cardGet, cardSet, pantryOf, openStore, ROOM,
  ready: (robot) => !!(PERSONAS[robot] && PERSONAS[robot].dr_panel && voiceFor(robot)) };
exports._test = { wholeSentences, SERIOUS, MEDICAL, topicNote, gainFor, mediaCommand, endAtSentence, familyFrom, soften, voiceFor, systemPrompt, SEATS, pitchFor, lower, addressedTo, PI_RULES, overlap, scrubNames, voiceCommand, sayable, fixHeard, companyCommand, volumeCommand, NEEDS_GROWN_UP, notCalled, RADIO_CALL, RADIO_END, TRIVIA_START, TRIVIA_STOP, triviaLevel, triviaDraw };
