/* No page or function may name a Claude model that Anthropic has shut off.
   Written 2026-12-28, after Tansy's help chat was down for four weeks because the one model it named was retired on 2026-11-30.
   The list is from https://platform.claude.com/docs/en/about-claude/model-deprecations. Add to it when one is retired. */
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const RETIRED = /claude-(?:sonnet-4-5|sonnet-4-0|sonnet-4-2025|opus-4-0|opus-4-1|opus-4-2025|3-|2|instant)[a-z0-9.-]*/g;
const root = path.join(__dirname, '..');
const files = execFileSync('git', ['ls-files', '-z'], { cwd: root, maxBuffer: 1 << 28 }).toString().split('\0')
  .filter((f) => /\.(js|mjs|cjs|ts|html|json|toml|py)$/.test(f))
  .filter((f) => !f.startsWith('tests/') && !f.startsWith('index- old'));   // the old copy of the front page is not used

let bad = 0;
for (const f of files) {
  let s;
  try { s = fs.readFileSync(path.join(root, f), 'utf8'); } catch (_) { continue; }
  s.split('\n').forEach((line, i) => {
    for (const m of line.match(RETIRED) || []) {
      if (f === 'netlify/functions/gc-help-chat.js' && /Tansy ran on/.test(line)) continue;   // the note saying what happened
      bad++; console.error('FAIL ' + f + ':' + (i + 1) + ' names ' + m);
    }
  });
}
console.log(bad ? bad + ' shut-off model name(s) found' : 'ok, no shut-off Claude model named in ' + files.length + ' files');
process.exit(bad ? 1 : 0);
