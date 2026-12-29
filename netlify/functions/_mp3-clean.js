/* _mp3-clean: makes one clean sound file out of a recorded story, 2026-12-29.

   story-record-background joins the voiced pieces end to end. Each piece is a whole little mp3 of its own, with its own tag and often a first frame that is not sound but a note of that
   piece's length. A player that believes the first note thinks a five minute story lasts twenty seconds. This walks the file frame by frame, keeps the sound, drops the tags and the notes,
   and counts the real length. It also says how many bytes were neither (junk), which is how a damaged recording shows itself. The recording it was given is never changed. */
const BR1 = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320];
const BR2 = [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160];
const SR = { 3: [44100, 48000, 32000], 2: [22050, 24000, 16000], 0: [11025, 12000, 8000] };

function frameAt(b, i) {
  if (i + 4 > b.length || b[i] !== 0xff || (b[i + 1] & 0xe0) !== 0xe0) return null;
  const ver = (b[i + 1] >> 3) & 3, layer = (b[i + 1] >> 1) & 3, br = b[i + 2] >> 4, sr = (b[i + 2] >> 2) & 3, pad = (b[i + 2] >> 1) & 1;
  if (ver === 1 || layer !== 1 || br === 0 || br === 15 || sr === 3) return null;
  const rate = SR[ver][sr], kbps = (ver === 3 ? BR1 : BR2)[br], samples = ver === 3 ? 1152 : 576;
  const size = Math.floor((samples / 8) * kbps * 1000 / rate) + pad;
  const mono = (b[i + 3] >> 6) === 3;
  return { size, rate, kbps, samples, mono, side: ver === 3 ? (mono ? 17 : 32) : (mono ? 9 : 17) };
}
function isNote(b, i, f) {       // the frame that only carries a length note
  const t = (at) => b.toString('latin1', at, at + 4);
  return t(i + 4 + f.side) === 'Xing' || t(i + 4 + f.side) === 'Info' || t(i + 36) === 'VBRI';
}

/* -> { audio, seconds, frames, junk, rates, notes }. maxSeconds stops early, for a sample. */
function clean(input, maxSeconds = Infinity) {
  const b = Buffer.from(input);
  const keep = [], rates = new Set();
  let i = 0, seconds = 0, junk = 0, notes = 0;
  while (i < b.length && seconds < maxSeconds) {
    if (b.toString('latin1', i, i + 3) === 'ID3' && i + 10 <= b.length) {
      i += 10 + ((b[i + 6] & 127) << 21 | (b[i + 7] & 127) << 14 | (b[i + 8] & 127) << 7 | (b[i + 9] & 127)); continue;
    }
    if (b.toString('latin1', i, i + 3) === 'TAG' && (i + 128 === b.length || frameAt(b, i + 128) || b.toString('latin1', i + 128, i + 131) === 'ID3')) { i += 128; continue; }
    const f = frameAt(b, i);
    const end = f ? i + f.size : 0;
    // a real frame ends where the next one, a tag, or the file's end is
    if (f && (end === b.length || (end < b.length && (frameAt(b, end) || /^(ID3|TAG)/.test(b.toString('latin1', end, end + 3)))))) {
      if (isNote(b, i, f)) notes++;
      else { keep.push(b.subarray(i, end)); seconds += f.samples / f.rate; rates.add(f.rate); }
      i = end; continue;
    }
    junk++; i++;
  }
  return { audio: Buffer.concat(keep), seconds: Math.round(seconds * 10) / 10, frames: keep.length, junk, rates: Array.from(rates), notes };
}
module.exports = { clean, frameAt };
