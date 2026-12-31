/* The prices on the store's order panel and the prices the robots say must be the same. Run: node tests/store_sale_test.js */
const fs = require('fs'), path = require('path'), assert = require('assert');
const read = (f) => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');
const page = read('etl-robot-store.html'), chat = read('netlify/functions/store-chat.js');
const SALE = new Function(/const MINUTES = \[.*?\];/.exec(page)[0] + 'return ' + /const SALE = (\{.*?\n\});/s.exec(page)[1])(), PACKS = ['$15', '$25', '$40', '$79'];
const facts = /const FOR_SALE = '((?:\\.|[^'\\])*)';/s.exec(chat)[1];
const want = { twins: ['$800', '$1,500'], dogs: ['$1,200', '$3,000'], minis: ['$450'], tea: ['$139', '$85', '$39', '$35', '$20', '$12'], food: ['$12'], princesses: ['$39', '$149'] };
for (const [id, prices] of Object.entries(want)) prices.forEach((p) => { assert(JSON.stringify([SALE[id].price, SALE[id].picks]).includes(p), id + ' panel ' + p); assert(facts.includes(p), id + ' chat ' + p); });
assert.deepStrictEqual([...new Set(facts.match(/\$[\d,]*\d/g))].sort(), [...new Set(Object.values(want).flat().concat('$179', PACKS))].sort(), 'no other price is told');
assert(SALE.minis.made && !SALE.minis.soon && SALE.food.made, 'the minis are orders now (Dr. O, 2026-12-25), and so is the food (2026-12-29)');
assert(SALE.treasures.quote && !/\$/.test(JSON.stringify(SALE.treasures)), 'treasures are by quote until Dr. O sets a price');
assert(!/yoda|grogu/i.test(JSON.stringify(SALE.treasures)), 'Yoda is not shown until the lawyer has been asked');
Object.values(SALE).forEach((s) => { assert(s.lists.length && s.picks.length); assert(!/[\u2011\u2013\u2014]/.test(JSON.stringify(s)), 'no long dashes'); });
assert(!/Nothing can be bought yet/.test(chat), 'nobody says nothing can be bought');
assert(/one piece/.test(JSON.stringify(SALE.minis.lists)) && /one piece/.test(facts), 'the minis do not come off their bases (Dr. O, 2026-12-26)');
assert(/no base/.test(JSON.stringify(SALE.dogs.lists)) && /no base/.test(facts), 'the big dogs come without the turf (Dr. O, 2026-12-26)');
assert(/reader/.test(JSON.stringify(SALE.minis.lists)) && /food reader/.test(facts), 'the food reader is a selling point (Dr. O, 2026-12-26)');
assert(SALE.tea.soon && !SALE.tea.made && /Coming soon, the twins.{1,3} tea party/.test(facts), 'the tea set is for children, so no orders until it has passed its toy safety tests (Dr. O, 2026-12-29)');
Object.entries(SALE).filter(([id]) => id !== 'tea').forEach(([id, s]) => assert(!s.soon && (s.made || s.quote) && !/coming soon|not built/i.test(JSON.stringify(s)), id + ' is made to order (Dr. O, 2026-12-29: nothing 3D printed is coming soon)'));
assert(SALE.candles.price === 'Price on request' && /Rising Sun Candles are made to order, price on request/.test(facts)); assert(/\$149.*\$179/.test(SALE.companion.price) && /companion boxes.{0,140}\$149 for voice only, or \$179 with a small screen/.test(facts) && !/tablet/i.test(JSON.stringify(SALE) + facts) && [SALE.companion, SALE.princesses].every((s) => /60 free talking minutes/.test(JSON.stringify(s))) && /60 free talking minutes/.test(facts)); ['candles', 'companion'].forEach((id) => assert(page.includes("saleOpen('" + id + "'"), id));
{ const w = {}; new Function('window', read('store-3d/tea-party.js'))(w); Object.values(w.TeaParty.GOODS).forEach((g) => assert(SALE.tea.picks.includes(g.pick), 'a tea thing opens a pick that is there: ' + g.pick));
  Object.values(w.TeaParty.WORDS).forEach((t) => { assert(SALE.twins.picks.includes(t.order), t.order); assert(!/[\u2010-\u2015]/.test(JSON.stringify(t)) && !/\b(buy|order|price)\b/i.test(JSON.stringify([t.hello, t.asks])), 'a twin never asks anyone to buy'); }); }
{ const pick = new Function('return ' + /const FOOD_PICK = (\{.*?\});/.exec(page)[1])(), art = [.../const BOXES = \[(.*?)\]\];/s.exec(page)[1].matchAll(/\['[^']*', '(\w+)'/g)].map((m) => m[1]);
  assert.strictEqual(art.length, 9); art.forEach((a) => assert(SALE.food.picks.includes(pick[a]), 'every box on the shelf can be ordered: ' + a)); Object.values(pick).forEach((x) => assert(SALE.food.picks.includes(x), x)); }
assert(SALE.princesses.made && !SALE.princesses.soon && !/not built|coming soon/i.test(JSON.stringify(SALE.princesses)) && /the doll and her accessory/.test(JSON.stringify(SALE.princesses.lists)) && /the doll and her accessory/.test(facts) && /no voice/.test(JSON.stringify(SALE.princesses.lists)) && /no voice/.test(facts) && /she talks back/.test(facts) && /she talks back/.test(JSON.stringify(SALE.princesses.lists)) && /asks whether the base has a microphone.{0,60}truthfully that it does/.test(facts) && !/microphone|wi-?fi/i.test(JSON.stringify(SALE.princesses)) && !/no microphone|her own hello/i.test(JSON.stringify(SALE.princesses) + facts), 'on her own she is the doll and her accessory: no base and no voice (Dr. O, 2026-12-29)');
assert([SALE.companion, SALE.princesses].every((s) => /For ages 13 and up/.test(JSON.stringify(s.lists)) && !/parents|child|kids/i.test(JSON.stringify(s))) && /talking base, \$149, is for ages 13 and up/.test(facts) && /companion boxes.{0,80}ages 13 and up/.test(facts), 'anything that talks with a princess is for ages 13 and up (Dr. O, 2026-12-29)');
// family friendly, with a grown-up in the room (Dr. O, 2026-12-30): no page says a child can talk to an AI robot or companion alone
{ const fam = new Function('return ' + /const FAMILY = (\{.*?\});/.exec(page)[1])();
  ['twins', 'dogs', 'minis', 'treasures', 'ted'].forEach((id) => assert(fam[id], id + ' talks, so its page says family friendly'));
  assert(/familyLine\('ted'\)/.test(page) && /if \(FAMILY\[id\]\) B\.appendChild\(familyLine\(id\)\)/.test(page));
  ['good-company/index.html', 'astra9.html', 'etl-robots.html', 'al-panel/index.html', 'al-panel/index_alice.html'].forEach((f) => { const t = read(f);
    assert(!/kid friendly<|safe for (a|any) (young child|age)|child to talk to on their own/i.test(t) && /grown-up in the room/.test(t), f + ' says family friendly, with a grown-up in the room'); });
  assert(/who === 'twins' \? TWINS_FOR/.test(page) && /TWINS_FOR = 'Made for adults, and family friendly\./.test(page), 'the twins are made for adults, but family friendly (Dr. O, 2026-12-31)');
  assert(/twins, Astri and Astro, are made for adults, and they are family friendly/.test(read('netlify/functions/store-chat.js')));
  assert(/Never say that any of them is for a child to use alone/.test(read('netlify/functions/store-chat.js'))); }
console.log('store sale: all checks passed');
