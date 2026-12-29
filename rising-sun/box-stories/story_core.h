/* story_core.h: the stories on a companion box's memory card, 2026-12-29. Dr. O: the box downloads the stories a buyer picked overnight and plays them with no Wi-Fi.

   This part knows nothing about the board, so it can be run and tested on a computer (host-test). story_box.h joins it to the real card, network and speaker.
   What it does: reads the website's list, works out what to fetch and what to take off, checks every download against its fingerprint before it counts, remembers the place in a story,
   and turns the mp3 on the card into the 16,000 a second sound that the rest of the box uses.
   The rule it is built on: nothing on the card is ever lost because the network, the website or the power failed part way. */
#pragma once
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <string>
#include <vector>
#include <functional>
#include "mp3dec.h"                                  // comes with the ESP32 Arduino core (the same decoder I2SClass::playMP3 uses)

namespace story {

struct Item { std::string id, sha, series, title; int v = 0, seconds = 0, n = 0; uint32_t bytes = 0; };
struct List { std::vector<Item> items; bool go = false, keep = false; int wait = 1800; };

/* The website's list (story-box.js, listText). False when any of it is missing or wrong: then nothing is changed. */
inline bool parseList(const std::string &t, List &out) {
  List l; int end = -1; size_t p = 0;
  while (p < t.size()) {
    size_t e = t.find('\n', p); if (e == std::string::npos) return false;          // the last line always ends too
    std::string s = t.substr(p, e - p); p = e + 1;
    if (s.compare(0, 3, "go=") == 0) l.go = s[3] == '1';
    else if (s.compare(0, 5, "wait=") == 0) l.wait = atoi(s.c_str() + 5);
    else if (s == "keep=1") l.keep = true;
    else if (s.compare(0, 4, "end=") == 0) end = atoi(s.c_str() + 4);
    else if (s.compare(0, 2, "s|") == 0) {
      std::vector<std::string> f; size_t a = 2;
      for (;;) { size_t b = s.find('|', a); if (b == std::string::npos) { f.push_back(s.substr(a)); break; } f.push_back(s.substr(a, b - a)); a = b + 1; }
      if (f.size() != 8) return false;
      Item i; i.id = f[0]; i.v = atoi(f[1].c_str()); i.bytes = strtoul(f[2].c_str(), NULL, 10); i.sha = f[3]; i.seconds = atoi(f[4].c_str()); i.n = atoi(f[5].c_str()); i.series = f[6]; i.title = f[7];
      if (i.v < 1 || i.bytes < 1000 || i.sha.size() != 64 || i.id.find('/') == std::string::npos || i.id.find("..") != std::string::npos) return false;
      l.items.push_back(i);
    }
  }
  if (end != (int)l.items.size()) return false;
  if (l.wait < 60 || l.wait > 86400) l.wait = 1800;
  out = l; return true;
}

/* reggie-biscuit-mochi/trash, version 2  ->  reggie-biscuit-mochi+trash+2.mp3 */
inline std::string fileOf(const std::string &id, int v) { std::string s = id; s[s.find('/')] = '+'; char b[16]; snprintf(b, sizeof(b), "+%d.mp3", v); return s + b; }
inline bool readName(const std::string &f, std::string &id, int &v) {
  if (f.size() < 8 || f.compare(f.size() - 4, 4, ".mp3")) return false;
  size_t a = f.find('+'), b = f.rfind('+'); if (a == std::string::npos || a == b) return false;
  id = f.substr(0, a) + "/" + f.substr(a + 1, b - a - 1); v = atoi(f.c_str() + b + 1); return v > 0;
}

/* What the board has to give. All names are inside the stories folder. */
struct Card {
  virtual ~Card() {}
  virtual std::vector<std::string> names() = 0;
  virtual long size(const std::string &f) = 0;                                     // -1 when it is not there
  virtual bool add(const std::string &f, const uint8_t *d, size_t n) = 0;          // at the end of the file, true only when every byte went on
  virtual int read(const std::string &f, uint32_t from, uint8_t *d, size_t n) = 0;
  virtual bool remove(const std::string &f) = 0;
  virtual bool rename(const std::string &from, const std::string &to) = 0;
  virtual uint64_t freeBytes() = 0;
  virtual std::string sha256(const std::string &f) = 0;
  bool write(const std::string &f, const std::string &s) {                         // the old one stays until the new one is whole
    std::string t = f + ".new"; remove(t);
    if (!add(t, (const uint8_t *)s.data(), s.size())) { remove(t); return false; }
    remove(f); return rename(t, f);
  }
  std::string text(const std::string &f, size_t most = 60000) {
    long z = size(f); if (z < 0) z = size((f + ".new")) > 0 ? -2 : -1;
    std::string name = z == -2 ? f + ".new" : f; z = size(name); if (z <= 0 || (size_t)z > most) return "";
    std::string s(z, 0); int n = read(name, 0, (uint8_t *)&s[0], z); s.resize(n > 0 ? n : 0); return s;
  }
};
struct Net {
  virtual ~Net() {}
  virtual int get(const std::string &query, std::function<bool(const uint8_t *, size_t)> sink) = 0;       // the website's answer (200, 404), or below 0. sink returns false to stop.
  virtual int post(const std::string &body) = 0;
};

struct Result { bool listed = false; int wait = 1800, fetched = 0, removed = 0, waiting = 0; std::string trouble; };

/* One visit to the website. busy() is asked between pieces: when somebody wants the box, the visit stops there and carries on from the same byte next time.
   playing is the file being played now, which is never taken off. */
inline Result sync(Card &card, Net &net, std::function<bool()> busy = nullptr, const std::string &playing = "") {
  Result r; std::string t;
  int code = net.get("list=1", [&](const uint8_t *d, size_t n) { t.append((const char *)d, n); return t.size() < 60000; });
  List l;
  if (code != 200 || !parseList(t, l)) { r.trouble = code == 200 ? "bad_list" : "no_answer"; return r; }
  r.listed = true; r.wait = l.wait;
  if (t != card.text("list.txt")) card.write("list.txt", t);

  for (const Item &i : l.items) {
    const std::string f = fileOf(i.id, i.v), part = f + ".part";
    if (card.size(f) == (long)i.bytes) continue;
    if (!l.go || (busy && busy())) { r.waiting++; continue; }
    long at = card.size(part); if (at < 0) at = 0;
    if (at > (long)i.bytes) { card.remove(part); at = 0; }
    if (card.freeBytes() < (uint64_t)(i.bytes - at) + 2000000) { r.trouble = "card_full"; r.waiting++; continue; }
    bool ok = true;
    while (ok && at < (long)i.bytes) {
      if (busy && busy()) { ok = false; break; }
      const long was = at; bool wrote = true; char q[220];
      snprintf(q, sizeof(q), "get=%s&v=%d&from=%ld", i.id.c_str(), i.v, at);
      code = net.get(q, [&](const uint8_t *d, size_t n) { if (at + (long)n > (long)i.bytes) return false; wrote = card.add(part, d, n); if (wrote) at += n; return wrote; });
      if (!wrote) { r.trouble = "card_trouble"; ok = false; }
      else if (at == was) { r.trouble = "download_stopped"; ok = false; }             // a cut connection that brought something is simply asked for the rest
    }
    if (!ok) { r.waiting++; continue; }
    if (card.sha256(part) != i.sha) { card.remove(part); r.trouble = "bad_download"; r.waiting++; continue; }
    card.remove(f);
    if (card.rename(part, f)) r.fetched++; else { r.trouble = "card_trouble"; r.waiting++; }
  }

  // take off what is no longer wanted, and an older version once its new one is here
  if (!l.keep) for (const std::string &name : card.names()) {
    std::string base = name.size() > 5 && name.compare(name.size() - 5, 5, ".part") == 0 ? name.substr(0, name.size() - 5) : name, id; int v;
    if (!readName(base, id, v) || base == playing) continue;
    const Item *want = NULL; for (const Item &i : l.items) if (i.id == id) want = &i;
    if (want && (want->v == v || card.size(fileOf(want->id, want->v)) != (long)want->bytes)) continue;
    if (card.remove(name) && name == base) r.removed++;
  }

  std::string have;
  for (const Item &i : l.items) if (card.size(fileOf(i.id, i.v)) == (long)i.bytes) { char b[12]; snprintf(b, sizeof(b), ":%d\"", i.v); have += (have.empty() ? "\"" : ",\"") + i.id + b; }
  char tail[120]; snprintf(tail, sizeof(tail), "],\"free_mb\":%lu,\"trouble\":\"%s\"}", (unsigned long)(card.freeBytes() / 1000000), r.trouble.c_str());
  net.post("{\"action\":\"report\",\"have\":[" + have + tail);
  return r;
}

/* The stories that can be played this minute, with or without Wi-Fi, in the order of the library, and the place the listener is up to. */
class Shelf {
 public:
  explicit Shelf(Card &c) : card(c) {}
  void load() {
    items.clear(); List l;
    if (parseList(card.text("list.txt"), l)) for (const Item &i : l.items) if (card.size(fileOf(i.id, i.v)) == (long)i.bytes) items.push_back(i);
    std::string p = card.text("place.txt", 200); at = 0; from = 0;
    size_t s = p.find(' '); if (s != std::string::npos) for (size_t k = 0; k < items.size(); k++) if (items[k].id == p.substr(0, s)) { at = k; from = strtoul(p.c_str() + s + 1, NULL, 10); if (from >= items[k].bytes) from = 0; }
  }
  bool empty() const { return items.empty(); }
  size_t count() const { return items.size(); }
  const Item &now() const { return items[at]; }                                     // ask empty() first
  std::string file() const { return items.empty() ? "" : fileOf(items[at].id, items[at].v); }
  uint32_t place() const { return from; }
  void next() { if (!items.empty()) { at = (at + 1) % items.size(); from = 0; save(); } }
  void paused(uint32_t byte) { if (items.empty()) return; from = byte > 16000 ? byte - 16000 : 0; save(); }      // two seconds back, so the sentence is not lost
  void finished() { next(); }
 private:
  Card &card; std::vector<Item> items; size_t at = 0; uint32_t from = 0;
  void save() { char b[16]; snprintf(b, sizeof(b), " %lu", (unsigned long)from); card.write("place.txt", items[at].id + b); }
};

/* Any mp3 speed down to 16,000 a second. The top of the sound is taken off first, or it would come back as a hiss. */
class To16k {
 public:
  void start(int rate) {
    if (rate == in) return;
    in = rate; int a = rate, b = 16000; while (b) { int c = a % b; a = b; b = c; }
    L = 16000 / a; M = rate / a; h.assign((size_t)L * TAPS, 0); memset(past, 0, sizeof(past)); w = 0; phase = 0;
    const double cut = 7200.0 / rate, mid = (TAPS * L - 1) / 2.0;
    for (int p = 0; p < L; p++) {
      double sum = 0; std::vector<double> g(TAPS);
      for (int k = 0; k < TAPS; k++) { double x = (k * L + p - mid) / L, s = fabs(x) < 1e-9 ? 2 * cut : sin(2 * M_PI * cut * x) / (M_PI * x); g[k] = s * (0.54 - 0.46 * cos(2 * M_PI * (k * L + p) / (TAPS * L - 1))); sum += g[k]; }
      for (int k = 0; k < TAPS; k++) h[p * TAPS + k] = (int16_t)lrint(g[k] / sum * 16384);
    }
  }
  /* n mono samples in, returns how many came out. out needs room for n * 16000 / rate + 2. */
  int run(const int16_t *s, int n, int16_t *out) {
    int o = 0;
    for (int i = 0; i < n; i++) {
      past[w] = past[w + TAPS] = s[i]; w = (w + 1) % TAPS;                             // past[w .. w+TAPS-1] is oldest to newest
      while (phase < L) {
        const int16_t *c = &h[phase * TAPS], *x = &past[w + TAPS - 1]; int32_t acc = 8192;
        for (int k = 0; k < TAPS; k++) acc += (int32_t)c[k] * x[-k];
        acc >>= 14; out[o++] = acc > 32767 ? 32767 : acc < -32768 ? -32768 : (int16_t)acc; phase += M;
      }
      phase -= L;
    }
    return o;
  }
 private:
  static const int TAPS = 64;
  int in = 0, L = 1, M = 1, w = 0, phase = 0; std::vector<int16_t> h; int16_t past[TAPS * 2];
};

/* The decoder's makers changed the kind of number it takes between versions; this fits either one. */
template <class P, class N> inline int decodeWith(int (*f)(HMP3Decoder, P **, N *, short *, int), HMP3Decoder d, uint8_t *&p, int &left, int16_t *pcm) { P *q = p; N n = left; int e = f(d, &q, &n, pcm, 0); p = const_cast<uint8_t *>(q); left = (int)n; return e; }

/* Plays one file. out gets mono sound at 16,000 a second and returns false to stop. Returns the byte it stopped at, or the file's size when it played to the end. */
inline uint32_t play(Card &card, const std::string &f, uint32_t from, std::function<bool(const int16_t *, int)> out) {
  const long total = card.size(f); if (total <= 0) return 0;
  HMP3Decoder dec = MP3InitDecoder(); if (!dec) return from;
  std::vector<uint8_t> buf(4096); std::vector<int16_t> pcm(1152 * 2), low(1152 + 8);
  To16k down; uint32_t at = from; int have = 0; bool end = false, stopped = false;
  uint8_t *p = buf.data();
  while (!stopped) {
    if (have < 2048 && !end) {
      memmove(buf.data(), p, have); p = buf.data();
      int n = card.read(f, at + have, p + have, buf.size() - have);
      if (n <= 0) end = true; else have += n;
    }
    if (have < 4) break;
    int skip = MP3FindSyncWord(p, have);
    if (skip < 0) { int gone = end ? have : have - 1; p += gone; at += gone; have -= gone; if (end) break; continue; }
    p += skip; at += skip; have -= skip;
    uint8_t *was = p; int left = have, err = decodeWith(MP3Decode, dec, p, left, pcm.data());
    if (err == ERR_MP3_NONE) {
      at += have - left; have = left;
      MP3FrameInfo fi; MP3GetLastFrameInfo(dec, &fi);
      int n = fi.outputSamps;
      if (fi.nChans == 2) { n /= 2; for (int i = 0; i < n; i++) pcm[i] = (int16_t)(((int)pcm[2 * i] + pcm[2 * i + 1]) / 2); }
      down.start(fi.samprate);
      int o = down.run(pcm.data(), n, low.data());
      if (o && !out(low.data(), o)) stopped = true;
    } else if (err == ERR_MP3_MAINDATA_UNDERFLOW) { at += have - left; have = left; }    // the first frame or two after starting part way: it needs the ones before
    else if (err == ERR_MP3_INDATA_UNDERFLOW) { if (end) break; p = was; if (have >= 2048) { p++; at++; have--; } }
    else { p = was + 1; at++; have--; }                                                  // not a real frame: look for the next one
  }
  MP3FreeDecoder(dec);
  return stopped ? at : (uint32_t)total;
}

}  // namespace story
