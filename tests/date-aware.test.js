// 2026-12-22, Dr. O: the Professor and the Christmas Bear know today's date in Dayton (Eastern) and the days to Christmas.
const assert = require('assert');
const fs = require('fs');
const src = fs.readFileSync(__dirname + '/../netlify/functions/head-talk.js', 'utf8');
eval(src.match(/function todayNote[\s\S]*?\n}\n/)[0]);
assert.ok(/Wednesday, December 23, 2026/.test(todayNote(new Date('2026-12-23T15:00:00Z'))));
assert.ok(/2 days until Christmas/.test(todayNote(new Date('2026-12-23T15:00:00Z'))));
assert.ok(/Tuesday, December 22/.test(todayNote(new Date('2026-12-23T03:00:00Z'))), 'the day changes at midnight in Dayton, not in London');
assert.ok(/one more sleep/.test(todayNote(new Date('2026-12-24T20:00:00Z'))));
assert.ok(/Christmas Day\.$/.test(todayNote(new Date('2026-12-25T12:00:00Z'))));
assert.ok(/364 days/.test(todayNote(new Date('2026-12-26T12:00:00Z'))));
for (const f of ['wizarding-orb', 'christmas-bear']) {
  const j = JSON.parse(fs.readFileSync(__dirname + '/../al-panel/' + f + '.json', 'utf8'));
  assert.ok(JSON.stringify(j).includes('"date_aware":true'), f + ' knows the date');
}
console.log('date-aware: ok');
