/* The prices on the store's order panel and the prices the robots say must be the same. Run: node tests/store_sale_test.js */
const fs = require('fs'), path = require('path'), assert = require('assert');
const read = (f) => fs.readFileSync(path.join(__dirname, '..', f), 'utf8');
const page = read('etl-robot-store.html'), chat = read('netlify/functions/store-chat.js');
const SALE = new Function('return ' + /const SALE = (\{.*?\n\});/s.exec(page)[1])();
const facts = /const FOR_SALE = '((?:\\.|[^'\\])*)';/s.exec(chat)[1];
const want = { twins: ['$800', '$1,500'], dogs: ['$1,200', '$3,000'], minis: ['$450'] };
for (const [id, prices] of Object.entries(want)) prices.forEach((p) => { assert(SALE[id].price.includes(p), id + ' panel ' + p); assert(facts.includes(p), id + ' chat ' + p); });
assert.deepStrictEqual([...new Set(facts.match(/\$[\d,]*\d/g))].sort(), Object.values(want).flat().sort(), 'no other price is told');
assert(SALE.minis.made && !SALE.minis.soon && !SALE.food.made, 'the minis are orders now (Dr. O, 2026-12-25), the food is not yet');
assert(SALE.treasures.quote && !/\$/.test(JSON.stringify(SALE.treasures)), 'treasures are by quote until Dr. O sets a price');
assert(!/yoda|grogu/i.test(JSON.stringify(SALE.treasures)), 'Yoda is not shown until the lawyer has been asked');
Object.values(SALE).forEach((s) => { assert(s.lists.length && s.picks.length); assert(!/[\u2011\u2013\u2014]/.test(JSON.stringify(s)), 'no long dashes'); });
assert(!/Nothing can be bought yet/.test(chat), 'nobody says nothing can be bought');
assert(/one piece/.test(JSON.stringify(SALE.minis.lists)) && /one piece/.test(facts), 'the minis do not come off their bases (Dr. O, 2026-12-26)');
assert(/no base/.test(JSON.stringify(SALE.dogs.lists)) && /no base/.test(facts), 'the big dogs come without the turf (Dr. O, 2026-12-26)');
assert(/reader/.test(JSON.stringify(SALE.minis.lists)) && /food reader/.test(facts), 'the food reader is a selling point (Dr. O, 2026-12-26)');
console.log('store sale: all checks passed');
