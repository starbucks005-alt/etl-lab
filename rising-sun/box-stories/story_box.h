/* story_box.h: joins story_core.h to the real board (memory card, Wi-Fi, speaker), 2026-12-29. Include it from the box's program after secrets.h, which needs BOX_ID and BOX_ROBOT_KEY.

     StoryBox stories;
     stories.begin(sound, trust);           in setup, after the speaker is on. sound(samples, count) plays mono sound at 16,000 a second. trust(client) sets how the website's certificate is checked.
     stories.visit(online, busy);           in loop. Does nothing until it is time, then asks the website and, at night, downloads.
     stories.button(down);                  in loop, true while the story button is down. A tap plays or pauses, holding it for a second goes to the next story.
     stories.onShow = ...                   for a box with a screen: called with the story's series, number, title, whether it is playing and the seconds left.

   NOT TRIED on a board. story_core.h, where the work is done, has been run on a computer (host-test). */
#pragma once
#include <Arduino.h>
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include "FS.h"
#include "SD_MMC.h"
#include "mbedtls/sha256.h"
#include "story_core.h"

#define STORY_DIR "/box-stories"                       // apart from /stories, which the Christmas Bear's card uses

class BoardCard : public story::Card {
  File w; std::string open;                             // the file being added to stays open, or every small piece would open and close it
  String path(const std::string &f) { return String(STORY_DIR "/") + f.c_str(); }
  File r; std::string reading;                         // so does the story being played
  void shut() { if (w) w.close(); open.clear(); }
  void letGo() { shut(); if (r) r.close(); reading.clear(); }                 // before a file is taken off or renamed
 public:
  bool begin() {
    SD_MMC.setPins(40, 42, 41);                         // clock, command, data, as in robot-head.ino
    if (!SD_MMC.begin("/sdcard", true)) return false;   // one data wire. It never formats a card it cannot read.
    if (!SD_MMC.exists(STORY_DIR)) SD_MMC.mkdir(STORY_DIR);
    return true;
  }
  std::vector<std::string> names() override { shut(); std::vector<std::string> v; File d = SD_MMC.open(STORY_DIR); for (File f = d.openNextFile(); f; f = d.openNextFile()) if (!f.isDirectory()) v.push_back(f.name()); return v; }
  long size(const std::string &f) override { shut(); if (!SD_MMC.exists(path(f))) return -1; File h = SD_MMC.open(path(f)); long n = h ? (long)h.size() : -1; if (h) h.close(); return n; }
  bool add(const std::string &f, const uint8_t *d, size_t n) override { if (open != f) { shut(); w = SD_MMC.open(path(f), FILE_APPEND, true); open = f; } return w && w.write(d, n) == n; }
  int read(const std::string &f, uint32_t from, uint8_t *d, size_t n) override {
    if (reading != f || !r) { letGo(); r = SD_MMC.open(path(f)); if (!r) return -1; reading = f; }
    if (r.position() != from && !r.seek(from)) return -1;
    int got = r.read(d, n);
    if (got < (int)n) letGo();                          // the end
    return got;
  }
  bool remove(const std::string &f) override { letGo(); return SD_MMC.remove(path(f)); }
  bool rename(const std::string &a, const std::string &b) override { letGo(); return SD_MMC.rename(path(a), path(b)); }
  uint64_t freeBytes() override { return SD_MMC.totalBytes() - SD_MMC.usedBytes(); }
  std::string sha256(const std::string &f) override {
    shut(); File h = SD_MMC.open(path(f)); if (!h) return "";
    mbedtls_sha256_context c; mbedtls_sha256_init(&c); mbedtls_sha256_starts(&c, 0);
    std::vector<uint8_t> b(4096); int n; while ((n = h.read(b.data(), b.size())) > 0) { mbedtls_sha256_update(&c, b.data(), n); delay(1); }
    h.close(); uint8_t o[32]; mbedtls_sha256_finish(&c, o); mbedtls_sha256_free(&c);
    char t[65]; for (int i = 0; i < 32; i++) snprintf(t + 2 * i, 3, "%02x", o[i]); return t;
  }
};

class BoardNet : public story::Net {
  void (*trust)(WiFiClientSecure &) = NULL;
  int ask(const char *method, const String &url, const std::string *body, std::function<bool(const uint8_t *, size_t)> sink) {
    WiFiClientSecure client; trust(client);
    HTTPClient http; http.useHTTP10(true); http.setTimeout(20000);
    if (!http.begin(client, url)) return -1;
    http.addHeader("x-robot-id", BOX_ID); http.addHeader("x-robot-key", BOX_ROBOT_KEY);
    if (body) http.addHeader("Content-Type", "application/json");
    int code = body ? http.POST((uint8_t *)body->data(), body->size()) : http.GET();
    if (code == 200 && sink) {
      WiFiClient *s = http.getStreamPtr(); int left = http.getSize(); std::vector<uint8_t> b(4096); uint32_t last = millis();
      while (left != 0 && (http.connected() || s->available())) {
        size_t a = s->available(); if (!a) { if (millis() - last > 15000) break; delay(2); continue; }
        int n = s->readBytes(b.data(), min(a, b.size())); if (n <= 0) break; last = millis();
        if (left > 0) left -= n;
        if (!sink(b.data(), n)) break;
      }
    }
    http.end(); return code;
  }
  String site() { return "https://emerging-tech-lab.com/.netlify/functions/story-box"; }
 public:
  void begin(void (*t)(WiFiClientSecure &)) { trust = t; }
  int get(const std::string &q, std::function<bool(const uint8_t *, size_t)> sink) override { return ask("GET", site() + "?" + q.c_str(), NULL, sink); }
  int post(const std::string &b) override { return ask("POST", site(), &b, nullptr); }
};

class StoryBox {
 public:
  std::function<void(const char *series, int n, const char *title, bool playing, int secondsLeft)> onShow;
  bool cardOk = false;

  bool begin(void (*play)(const int16_t *, int), void (*trust)(WiFiClientSecure &)) {
    sound = play; net.begin(trust); cardOk = card.begin();
    if (cardOk) shelf.load();
    Serial.printf("Stories: card %s, %u ready to play\n", cardOk ? "ok" : "NOT FOUND", (unsigned)shelf.count());
    show(false); return cardOk;
  }
  bool empty() const { return shelf.empty(); }

  /* Asks the website when it is time. busy is true when somebody wants the box, and the download gives way. */
  void visit(bool online, std::function<bool()> busy) {
    if (!cardOk || !online || (asked && millis() - last < wait * 1000UL)) return;
    asked = true; story::Result r = story::sync(card, net, busy); last = millis(); wait = r.waiting && r.fetched ? 60 : r.wait;
    Serial.printf("Stories: website %s, %d new, %d taken off, %d to come%s%s. Asking again in %d minutes.\n", r.listed ? "answered" : "did not answer", r.fetched, r.removed, r.waiting, r.trouble.empty() ? "" : ", trouble: ", r.trouble.c_str(), (int)(wait / 60));
    if (r.fetched || r.removed || !hadList) { shelf.load(); show(false); } hadList = r.listed;
  }

  /* Call often. down() is asked again while a story plays, so the same button pauses it. */
  void button(std::function<bool()> down) {
    if (!down()) return;
    if (held(down)) { if (!shelf.empty()) { shelf.next(); show(false); chirp(2); while (down()) delay(10); } return; }
    if (shelf.empty()) { chirp(1); Serial.println("Stories: none on the card yet"); return; }
    run(down);
  }

 private:
  BoardCard card; BoardNet net; story::Shelf shelf{card};
  void (*sound)(const int16_t *, int) = NULL;
  uint32_t last = 0, wait = 0; bool asked = false, hadList = false;

  bool held(std::function<bool()> &down) { uint32_t t = millis(); while (down()) { if (millis() - t > 1000) return true; delay(10); } return false; }
  void show(bool playing, int left = -1) { if (!onShow) return; if (shelf.empty()) onShow("", 0, "", false, 0); else { const story::Item &i = shelf.now(); onShow(i.series.c_str(), i.n, i.title.c_str(), playing, left < 0 ? (int)((uint64_t)i.seconds * (i.bytes - shelf.place()) / i.bytes) : left); } }
  void chirp(int times) { int16_t s[160]; for (int k = 0; k < times; k++) { for (int b = 0; b < 8; b++) { for (int i = 0; i < 160; i++) s[i] = 4000 * sinf(2 * PI * 880 * (b * 160 + i) / 16000.0f); sound(s, 160); } delay(80); } }

  void run(std::function<bool()> &down) {
    const story::Item it = shelf.now(); Serial.printf("Story: %s, episode %d, %s\n", it.series.c_str(), it.n, it.title.c_str());
    uint32_t done = 0, look = millis(), shown = 0; const uint32_t start = shelf.place(); bool skip = false;
    show(true);
    uint32_t end = story::play(card, shelf.file(), start, [&](const int16_t *s, int n) {
      sound(s, n); done += n;
      if (onShow && done / 16000 != shown) { shown = done / 16000; int left = (int)((uint64_t)it.seconds * (it.bytes - start) / it.bytes) - (int)shown; show(true, left > 0 ? left : 0); }
      if (millis() - look > 60) { look = millis(); if (down()) return false; }
      return true;
    });
    if (down()) skip = held(down);
    if (skip) { shelf.next(); chirp(2); while (down()) delay(10); }
    else if (end >= it.bytes) shelf.finished();
    else shelf.paused(end);
    show(false);
  }
};
