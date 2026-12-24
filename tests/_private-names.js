/* No real child's or family member's name belongs in this public repository, not even in a test that looks for one. The names to look for are kept in
   tests/private-names.local.txt, one to a line, on Dr. O's computer only (.gitignore keeps it out). Without that file nothing is looked for. */
const assert = require('assert');
const fs = require('fs');
const path = require('path');
function noPrivateNames(text) {
  let names = [];
  try { names = fs.readFileSync(path.join(__dirname, 'private-names.local.txt'), 'utf8').split(/\r?\n/).map((n) => n.trim()).filter(Boolean); } catch (_) { return; }
  for (const n of names) assert.ok(!new RegExp('\\b' + n + '\\b', 'i').test(text), 'a private name is in the repository');
}
module.exports = { noPrivateNames };
