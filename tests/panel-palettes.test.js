/* The palette menu on the twins' panel and the dog care page: every palette offered has its colors, and every one is readable (measured). Run: node tests/panel-palettes.test.js */
const assert = require('assert'), fs = require('fs'), path = require('path'), at = (f) => fs.readFileSync(path.join(__dirname, '../al-panel', f), 'utf8');
const css = at('panel-palettes_v1.css'), L = (h) => { const c = [1, 3, 5].map((i) => parseInt(h.substr(i, 2), 16) / 255).map((v) => (v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4))); return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]; };
const R = (a, b) => (Math.max(L(a), L(b)) + .05) / (Math.min(L(a), L(b)) + .05), sets = {};
for (const m of css.matchAll(/\[data-palette="([a-z-]+)"\]\{([^}]*)\}/g)) sets[m[1]] = Object.fromEntries(Array.from(m[2].matchAll(/--([a-z]+):(#[0-9A-F]{6})/gi), (x) => [x[1], x[2]]));
assert.strictEqual(Object.keys(sets).length, 26);
for (const [k, v] of Object.entries(sets)) {
  for (const n of ['ink', 'text', 'mute', 'bad', 'astri', 'astro', 'reggie', 'biscuit', 'mochi']) for (const b of ['bg', 'panel']) assert.ok(R(v[n], v[b]) >= 4.49, k + ' ' + n + ' on ' + b);
  assert.ok(R(v.on, v.accent) >= 4.49 && R(v.accent, v.panel) >= 3 && R(v.accent, v.bg) >= 3, k + ' buttons');
}
for (const f of ['dog-care.html', 'twin-control.html']) {
  const h = at(f), sel = h.slice(h.indexOf('<select id="palette"'));
  assert.deepStrictEqual(Array.from(sel.slice(0, sel.indexOf('</select>')).matchAll(/value="([a-z-]+)"/g), (x) => x[1]), Object.keys(sets), f);
  assert.ok(h.indexOf('panel-palettes_v1.css') > h.indexOf('</style>') && h.indexOf("getItem('robot_palette')") < h.indexOf('<body>'), f); assert.ok(!/[\u2011\u2013\u2014]/.test(h), f);
  for (const s of h.matchAll(/<script>([\s\S]*?)<\/script>/g)) new Function(s[1]);
}
console.log('panel-palettes: all checks passed');
