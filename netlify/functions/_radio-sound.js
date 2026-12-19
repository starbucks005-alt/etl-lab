/* The walkie-talkie sounds for Yoda's calls to Baby Yoda, 2026-12-19, Dr. O: "bring baby yoda's voice to Char and Owen with a walkie talkie like ability".
   Everything is made here from arithmetic, as raw 16 bit mono sound at 16000 samples a second. No recordings are used. */
const RATE = 16000;
const toBuf = (f) => { const b = Buffer.alloc(f.length * 2); for (let i = 0; i < f.length; i++) b.writeInt16LE(Math.max(-32767, Math.min(32767, Math.round(f[i]))), i * 2); return b; };
const silence = (ms) => Buffer.alloc(Math.round(RATE * ms / 1000) * 2);
/* a soft "kssht": noise that swells and fades, kept well below the voices so it never startles anyone */
function crackle(ms, level = 2600) {
  const n = Math.round(RATE * ms / 1000), f = new Float64Array(n);
  let seed = 12345, last = 0;
  for (let i = 0; i < n; i++) {
    seed = (seed * 1103515245 + 12345) % 2147483648;
    const white = seed / 1073741824 - 1;
    last = last * 0.45 + white * 0.55;
    f[i] = last * level * Math.sin(Math.PI * (i + 0.5) / n) * (0.75 + 0.25 * Math.sin(i / 310));
  }
  return toBuf(f);
}
function beep(ms, hz = 1050, level = 3600) {
  const n = Math.round(RATE * ms / 1000), edge = RATE * 0.012, f = new Float64Array(n);
  for (let i = 0; i < n; i++) f[i] = Math.sin(2 * Math.PI * hz * i / RATE) * level * Math.min(1, i / edge, (n - 1 - i) / edge);
  return toBuf(f);
}
/* a voice heard over a small radio: less deep and less sharp, mixed with the clean voice so every word stays easy to hear */
function overRadio(pcm) {
  const n = Math.floor((pcm || '').length / 2), f = new Float64Array(n);
  const hp = Math.exp(-2 * Math.PI * 350 / RATE), lp = 1 - Math.exp(-2 * Math.PI * 3000 / RATE);
  let px = 0, h = 0, l = 0;
  for (let i = 0; i < n; i++) {
    const x = pcm.readInt16LE(i * 2);
    h = hp * (h + x - px); px = x;
    l += lp * (h - l);
    f[i] = x * 0.4 + 20000 * Math.tanh(l * 1.3 / 20000) * 0.6;
  }
  return toBuf(f);
}
const open = () => Buffer.concat([silence(150), crackle(420), beep(130), silence(160)]);
const shut = () => Buffer.concat([silence(80), crackle(380), silence(160)]);
const over = () => Buffer.concat([silence(90), beep(90, 1250, 2400)]);      // the little beep after Baby Yoda speaks: your turn
module.exports = { crackle, beep, overRadio, open, shut, over, silence };
