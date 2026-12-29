/* Runs story_core.h on a computer against a stand-in website. Usage: ./test <site> <box id> <key> <card code> <folder>      See run.sh. */
#include "../story_core.h"
#include <openssl/sha.h>
#include <stdio.h>
#include <dirent.h>
#include <sys/stat.h>
#include <unistd.h>
static int bad = 0; static void ok(bool c, const char *m) { printf("%s %s\n", c ? "ok  " : "FAIL", m); if (!c) bad++; }
struct Disk : story::Card {
  std::string dir; uint64_t room = 1ull << 40; bool failWrites = false;
  std::string p(const std::string &f) { return dir + "/" + f; }
  std::vector<std::string> names() override { std::vector<std::string> v; DIR *d = opendir(dir.c_str()); while (dirent *e = readdir(d)) if (e->d_name[0] != '.') v.push_back(e->d_name); closedir(d); return v; }
  long size(const std::string &f) override { struct stat s; return stat(p(f).c_str(), &s) ? -1 : (long)s.st_size; }
  bool add(const std::string &f, const uint8_t *d, size_t n) override { if (failWrites) return false; FILE *h = fopen(p(f).c_str(), "ab"); size_t w = fwrite(d, 1, n, h); fclose(h); return w == n; }
  int read(const std::string &f, uint32_t from, uint8_t *d, size_t n) override { FILE *h = fopen(p(f).c_str(), "rb"); if (!h) return -1; fseek(h, from, 0); int r = fread(d, 1, n, h); fclose(h); return r; }
  bool remove(const std::string &f) override { return !unlink(p(f).c_str()); }
  bool rename(const std::string &a, const std::string &b) override { return !::rename(p(a).c_str(), p(b).c_str()); }
  uint64_t freeBytes() override { return room; }
  std::string sha256(const std::string &f) override { std::string s(size(f), 0); read(f, 0, (uint8_t *)&s[0], s.size()); uint8_t h[32]; SHA256((const uint8_t *)s.data(), s.size(), h); char o[65]; for (int i = 0; i < 32; i++) sprintf(o + 2 * i, "%02x", h[i]); return o; }
};
struct Curl : story::Net {
  std::string site, auth; int asked = 0; bool down = false, twist = false;
  int run(const std::string &c, std::function<bool(const uint8_t *, size_t)> sink) { asked++; if (down) return -1; FILE *h = popen((c + " -w '%{stderr}%{http_code}' 2>/tmp/code").c_str(), "r"); uint8_t b[1024]; size_t n; bool go = true; while ((n = fread(b, 1, sizeof(b), h)) > 0) { if (twist) b[0] ^= 1; if (go) go = sink(b, n); } pclose(h); FILE *f = fopen("/tmp/code", "r"); int code = -1; if (fscanf(f, "%d", &code) != 1) code = -1; fclose(f); return code; }
  int get(const std::string &q, std::function<bool(const uint8_t *, size_t)> sink) override { return run("curl -s " + auth + " '" + site + "?" + q + "'", sink); }
  int post(const std::string &b) override { return run("curl -s " + auth + " -d '" + b + "' '" + site + "'", [](const uint8_t *, size_t) { return true; }); }
};
int main(int, char **a) {
  setvbuf(stdout, NULL, _IOLBF, 0);
  std::string root = a[1]; Disk card; card.dir = a[5]; Curl net; net.site = root + "/.netlify/functions/story-box"; net.auth = std::string("-H 'x-robot-id: ") + a[2] + "' -H 'x-robot-key: " + a[3] + "'";
  auto buyer = [&](const std::string &rest) { std::string o; Curl c; c.site = net.site; c.run("curl -s -d '{\"code\":\"" + std::string(a[4]) + "\"," + rest + "}' '" + net.site + "'", [&](const uint8_t *d, size_t n) { o.append((const char *)d, n); return true; }); return o; };
  auto hour = [&](const char *ms) { return system(("curl -s '" + root + "/night?ms=" + ms + "' >/dev/null").c_str()); };
  auto visits = [&](int most) { story::Result r; for (int i = 0; i < most; i++) { r = story::sync(card, net); if (r.listed && !r.waiting) break; } return r; };

  story::List l; ok(!story::parseList("go=1\nwait=60\ns|a/b|1|5000|", l) && !story::parseList("go=1\nend=1\n", l) && !story::parseList("<html>504</html>\n", l), "a list cut short, or an error page, is refused");
  std::string id; int v; ok(story::readName(story::fileOf("reggie-biscuit-mochi/trash", 12), id, v) && id == "reggie-biscuit-mochi/trash" && v == 12 && !story::readName("place.txt", id, v), "file names go there and back");

  // the buyer picks two in the daytime: the box waits, then fetches them at night over a connection that keeps dropping
  buyer("\"action\":\"save\",\"picks\":[\"reggie-biscuit-mochi/trash\",\"cressida-observations/ghost-hunters\"],\"zone\":\"UTC\"");
  hour(a[6]); story::Result r = story::sync(card, net); ok(r.listed && r.waiting == 2 && r.fetched == 0, "in the daytime nothing is downloaded");
  hour(a[7]); int before = net.asked; r = visits(20); story::Shelf shelf(card); shelf.load(); ok(shelf.count() == 2 && !r.waiting, "at night both stories arrive, through a connection that keeps dropping"); printf("     (%d requests)\n", net.asked - before);
  ok(buyer("\"action\":\"open\"").find("\"on_box\":[\"reggie-biscuit-mochi/trash\",\"cressida-observations/ghost-hunters\"]") != std::string::npos, "the buyer's page says both are on the box");

  // no Wi-Fi at all
  net.down = true; r = story::sync(card, net); shelf.load(); ok(!r.listed && shelf.count() == 2, "with no Wi-Fi the stories stay and the shelf is the same");
  long out = 0, peak = 0; uint32_t end = story::play(card, shelf.file(), 0, [&](const int16_t *s, int n) { out += n; for (int i = 0; i < n; i++) if (labs(s[i]) > peak) peak = labs(s[i]); return true; });
  double sec = out / 16000.0; printf("     (%s: %d seconds listed, %.1f played, loudest %ld)\n", shelf.now().title.c_str(), shelf.now().seconds, sec, peak);
  ok(end == shelf.now().bytes && fabs(sec - shelf.now().seconds) < 1 && peak > 3000, "the whole story plays, to its last second");

  // stop part way, switch off, carry on
  long half = 0; end = story::play(card, shelf.file(), 0, [&](const int16_t *, int n) { half += n; return half < 16000 * 60; }); shelf.paused(end);
  story::Shelf again(card); again.load(); ok(again.now().id == shelf.now().id && again.place() == end - 16000, "after the power is off and on it knows the place");
  long rest = 0; story::play(card, again.file(), again.place(), [&](const int16_t *, int n) { rest += n; return true; }); double back = (half + rest) / 16000.0 - sec; printf("     (repeats %.1f seconds)\n", back); ok(back > 0 && back < 3, "it carries on a moment before where it stopped");
  again.next(); ok(again.now().id == "cressida-observations/ghost-hunters" && again.place() == 0, "next goes to the next story"); again.next(); ok(again.now().id == "reggie-biscuit-mochi/trash", "and round to the first");
  net.down = false;

  // damaged on the way, a full card, a card that will not write
  buyer("\"action\":\"save\",\"picks\":[\"reggie-biscuit-mochi/trash\",\"cressida-observations/ghost-hunters\",\"nora-adventures/serum-run\"],\"zone\":\"UTC\"");
  card.room = 1000; r = story::sync(card, net); ok(r.trouble == "card_full" && r.waiting == 1, "a full card is reported and nothing is lost"); card.room = 1ull << 40;
  card.failWrites = true; r = story::sync(card, net); ok(r.trouble == "card_trouble", "a card that will not write is reported"); card.failWrites = false;
  const std::string sr = "nora-adventures+serum-run+1.mp3"; long keptAt = 0;
  for (int i = 0; i < 20 && keptAt < 50000; i++) { int asked = 0; story::sync(card, net, [&] { return ++asked > 2; }); keptAt = card.size(sr + ".part"); }      // somebody wants the box part way
  ok(keptAt >= 50000 && card.size(sr) < 0, "a download that is interrupted keeps what it has");
  { FILE *h = fopen(card.p(sr + ".part").c_str(), "r+b"); fseek(h, 40000, 0); fputs("spoiled", h); fclose(h); }
  for (int i = 0; i < 20; i++) { r = story::sync(card, net); if (r.trouble == "bad_download" || !r.waiting) break; }
  ok(r.trouble == "bad_download" && card.size(sr) < 0, "a story damaged on the way is thrown out, never played"); r = visits(20); shelf.load(); ok(shelf.count() == 3, "and fetched again");

  // taken off, but not while it plays
  buyer("\"action\":\"save\",\"picks\":[\"nora-adventures/serum-run\"],\"zone\":\"UTC\"");
  r = story::sync(card, net, nullptr, "reggie-biscuit-mochi+trash+1.mp3"); ok(r.removed == 1 && card.size("reggie-biscuit-mochi+trash+1.mp3") > 0, "a story that is no longer picked goes, but not the one playing");
  r = story::sync(card, net); shelf.load(); ok(r.removed == 1 && shelf.count() == 1 && shelf.now().id == "nora-adventures/serum-run", "that one goes afterwards");
  int asked = 0; r = story::sync(card, net, [&] { asked++; return true; }); ok(r.listed, "a visit gives way when somebody wants the box");

  // the sound: a tone it should keep, and one above its range that must not come back as a hiss
  for (int hz : {1000, 12000}) { story::To16k d; d.start(44100); std::vector<int16_t> in(44100), o(16010); for (int i = 0; i < 44100; i++) in[i] = 12000 * sin(2 * M_PI * hz * i / 44100); int n = d.run(in.data(), 44100, o.data()); double e = 0; for (int i = 200; i < n; i++) e += (double)o[i] * o[i]; e = sqrt(e / (n - 200)); printf("     (%d Hz: %d samples, level %.0f)\n", hz, n, e); ok(abs(n - 16000) < 3 && (hz == 1000 ? fabs(e - 8485) < 200 : e < 60), hz == 1000 ? "speech range is kept" : "what is above it is taken off"); }
  printf(bad ? "%d FAILED\n" : "box stories: all checks passed\n", bad); return bad;
}
