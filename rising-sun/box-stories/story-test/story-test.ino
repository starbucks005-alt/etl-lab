/* story-test: the stories and nothing else, to try the download and the no Wi-Fi playing on one box, 2026-12-29.
   Same board, pins and Arduino settings as box-chat. Put a memory card in. Copy secrets.h.example to secrets.h, and copy es8311.h, es8311_reg.h and es8311.cpp from ../box-chat, and story_core.h and story_box.h
   from the folder above, next to this file.
   The story button is the board's KEY2 or the lid button on GPIO5: a tap plays or pauses, holding it goes to the next story.
   First light on the ring: blue = ready, green = playing, red = no memory card. (Red and green may be swapped on this ring.)
   NOT TRIED on a board. TEST ONLY: it does not check the website's certificate. That has to be on before a box is sold. */
#include <Arduino.h>
#include <Wire.h>
#include "ESP_I2S.h"
#include "driver/i2c.h"
#include "es8311.h"
#include "secrets.h"
#include "story_box.h"

SET_LOOP_TASK_STACK_SIZE(16 * 1024);

#define TCA_ADDR 0x20
#define LID_STORY_PIN 5
#define RING_PIN 38
#define SAMPLE_RATE 16000

I2SClass i2s;
StoryBox stories;

bool speakerOn() {
  Wire.beginTransmission(TCA_ADDR); Wire.write(0x07); Wire.write(0xFE); if (Wire.endTransmission() != 0) return false;
  Wire.beginTransmission(TCA_ADDR); Wire.write(0x03); Wire.write(0xFF); return Wire.endTransmission() == 0;
}
bool storyKey() {
  if (digitalRead(LID_STORY_PIN) == LOW) return true;
  Wire.beginTransmission(TCA_ADDR); Wire.write(0x01); if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((uint8_t)TCA_ADDR, (uint8_t)1) != 1) return false;
  return !(Wire.read() & 0x04);
}
bool codecStart() {
  es8311_handle_t codec = es8311_create(I2C_NUM_0, 0x18); if (!codec) return false;
  es8311_clock_config_t clk = {}; clk.mclk_from_mclk_pin = true; clk.mclk_frequency = SAMPLE_RATE * 256; clk.sample_frequency = SAMPLE_RATE;
  if (es8311_init(codec, &clk, ES8311_RESOLUTION_16, ES8311_RESOLUTION_16) != ESP_OK) return false;
  es8311_voice_volume_set(codec, 70, NULL); es8311_microphone_config(codec, false); return true;
}
void ring(uint8_t r, uint8_t g, uint8_t b) { rgbLedWrite(RING_PIN, r / 12, g / 12, b / 12); }     // the first light only
void sound(const int16_t *s, int n) { static int16_t two[2400]; for (int i = 0; i < n; i++) two[2 * i] = two[2 * i + 1] = s[i]; i2s.write((uint8_t *)two, n * 4); }
void trust(WiFiClientSecure &c) { c.setInsecure(); }   // TEST ONLY

void setup() {
  Serial.begin(115200); delay(1500); Serial.println("\nCompanion box, story test");
  pinMode(LID_STORY_PIN, INPUT_PULLUP);
  Wire.begin(11, 10);
  bool c = codecStart(), a = speakerOn();
  i2s.setPins(13, 14, 16, 15, 12); i2s.setTimeout(1000);
  bool s = i2s.begin(I2S_MODE_STD, SAMPLE_RATE, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO, I2S_STD_SLOT_BOTH);
  Serial.printf("Speaker chip %s, amplifier %s, sound %s\n", c ? "ok" : "FAILED", a ? "ok" : "FAILED", s ? "ok" : "FAILED");
  stories.onShow = [](const char *series, int n, const char *title, bool playing, int left) { ring(0, playing ? 255 : 0, playing ? 0 : 255); static bool was = false; if (playing != was || !playing) Serial.printf("[screen] %s | %d | %s | %s | %d:%02d left\n", series, n, title, playing ? "playing" : "ready", left / 60, left % 60); was = playing; };
  if (!stories.begin(sound, trust)) ring(255, 0, 0);
  WiFi.mode(WIFI_STA); WiFi.begin(WIFI_NAME, WIFI_PASSWORD);        // joins by itself when it can. The stories do not wait for it.
}
void loop() {
  stories.button(storyKey);
  if (WiFi.status() == WL_CONNECTED) stories.visit(true, storyKey);
  delay(10);
}
