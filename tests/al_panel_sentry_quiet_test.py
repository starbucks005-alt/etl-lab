"""Run: python3 tests/al_panel_sentry_quiet_test.py
2026-12-29, Dr. O: while Sentry is armed she must give nothing away. Every program she starts is caught here, so any sound would be seen. Needs Flask.
The robot's own script, the camera and the speaker are stand-ins, and every file is in a temporary folder."""
import os, sys, tempfile, types, unittest
from unittest import mock

try:
    import flask  # noqa: F401
except ImportError:
    raise unittest.SkipTest("Flask is not installed")

HOME = tempfile.mkdtemp()
with open(os.path.join(HOME, "al.py"), "w") as f:
    f.write('AL_SYSTEM_PROMPT = "You are Elle."\nANTHROPIC_WORKSPACE_ID = "x"\ndef get_al_reply(ask): return "ok"\ndef __getattr__(name): return None\n')
os.environ["HOME"] = os.environ["USERPROFILE"] = HOME
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "al-panel", "pi"))
import al_alert, al_sentry, al_photo  # noqa: E402
import al_panel_server as s  # noqa: E402


class Quiet(unittest.TestCase):
    def setUp(self):
        d = tempfile.mkdtemp()
        self.ran, self.sent, self.care = [], [], []
        def run(cmd, *a, **k):
            self.ran.append(list(cmd))
            if cmd[0] == "rpicam-still":
                open(cmd[-1], "wb").write(b"jpg")
            return types.SimpleNamespace(returncode=0, stdout=b"")
        line = os.path.join(d, "line.wav"); open(line, "wb").write(b"x")
        for p in (mock.patch.object(al_sentry, "STATE_FILE", d + "/s.json"), mock.patch.object(al_sentry, "ALERTS_FILE", d + "/a.json"),
                  mock.patch.object(al_alert, "STATE_FILE", d + "/al.json"), mock.patch.object(al_alert, "LOG_FILE", d + "/al.jsonl"), mock.patch.object(al_alert, "LIGHT_FILE", d + "/light.json"),
                  mock.patch.object(al_photo, "PHOTO_DIR", d + "/ph"), mock.patch.object(al_photo, "LINE_FILE", line), mock.patch.object(al_photo, "PAUSE_SECONDS", 0),
                  mock.patch.object(s.glock, "LOCK_FILE", d + "/lock.json"), mock.patch.object(s.glock, "SECRET_FILE", d + "/key"), mock.patch.object(s.glock, "LOG_FILE", d + "/lock.jsonl"),
                  mock.patch.object(s.gassets, "REF_FILE", d + "/reference.jpg"),
                  mock.patch.object(s, "EYES_FILE", d + "/eyes.json"), mock.patch.object(s, "NECK_FILE", d + "/neck.json"), mock.patch.object(s, "SELF_PERSONA", None),
                  mock.patch.object(s, "_speak_inner", lambda t, p=True: self.ran.append(["aplay", "SPOKE", t])),
                  mock.patch.object(s, "notify_front_office", self.sent.append), mock.patch.object(s, "notify_care", self.care.append),
                  mock.patch("subprocess.run", run)):
            p.start(); self.addCleanup(p.stop)
        al_sentry._last_alert[0] = 0.0
        self.d, self.c = d, s.app.test_client()

    def arm(self):
        al_sentry.set_armed(True, now=1000)           # long ago, so the exit delay is over

    def sounds(self):
        return [r for r in self.ran if r[0] == "aplay"]

    def test_motion_takes_a_silent_photo_and_tells_the_owner(self):
        self.arm(); s._sentry_motion()
        self.assertEqual([r[0] for r in self.ran], ["rpicam-still"])
        v = self.c.get("/api/sentry").get_json()
        self.assertTrue(v["armed"] and v["silent"] and v["quiet_now"])
        self.assertTrue(v["alerts"][0]["ok"] and v["alerts"][0]["photo_kept"] and v["alerts"][0]["silent"])
        self.assertEqual(self.c.get("/photos/" + v["alerts"][0]["photo"]).status_code, 200)
        self.assertIn("A photo was taken", al_alert.view()["active"][0]["text"])
        self.assertEqual(al_alert.light_tier(), 0)
        self.assertEqual(len(self.sent), 1)

    def test_nothing_else_makes_a_sound_while_she_watches(self):
        self.arm(); al_alert.set_speak(True)
        s.speak_now("This is a long enough sentence that she would also turn her head.")
        s._unknown_device_spoken([{"ip": "10.0.0.9"}])
        s._asset_changed(["the vase"], "p.jpg")
        s.play_chime()
        s.ring([{"spoken": "Your tea is ready."}])
        s.photo_command("Guardian, take a photo")
        s.photo_by_herself()
        import time; time.sleep(.3)
        self.assertEqual(self.ran, [])
        self.assertFalse(os.path.exists(self.d + "/neck.json"))
        self.assertIn("Your tea is ready.", [a["text"] for a in al_alert.view()["active"]])

    def test_a_medicine_reminder_goes_to_the_panel_and_the_person_the_owner_chose(self):
        self.arm()
        with mock.patch.object(s.sk, "log_routine") as log:
            s.fire_routine({"kind": "medication", "text": "take the blue pill", "time": "20:00"})
        self.assertEqual(self.ran, [])
        self.assertEqual(len(self.care), 1)
        log.assert_called_once()
        self.assertIn("not said out loud", al_alert.view()["active"][0]["text"])

    def test_the_owners_panel_button_is_silent_while_she_watches(self):
        self.arm()
        self.assertTrue(self.c.post("/api/take-photo").get_json()["ok"])
        self.assertEqual(self.sounds(), [])

    def test_not_armed_she_still_announces_every_photo(self):
        self.assertTrue(self.c.post("/api/take-photo").get_json()["ok"])
        self.assertEqual([r[0] for r in self.ran], ["aplay", "rpicam-still"])

    def test_no_spoken_words_turn_her_watching_off(self):
        said = ("stand down", "Guardian, stand down", "disarm sentry mode", "turn off sentry", "sentry mode off", "stop sentry")
        for now in (1000, None):                      # watching, and still inside the exit delay
            al_sentry.set_armed(True, now=now)
            for words in said:
                self.assertEqual(s.sentry_command(words), "", words)
                self.assertTrue(al_sentry.is_armed(), words)
        self.assertEqual(s.answer_and_say("stand down"), "")
        self.assertEqual(self.ran, [])
        self.assertIn("still watching", al_alert.view()["active"][0]["text"])
        self.assertEqual(al_alert.light_tier(), 0)

    def test_the_panel_button_turns_it_off(self):
        self.arm()
        self.assertFalse(self.c.post("/api/sentry", json={"armed": False}).get_json()["armed"])
        self.assertEqual(s.sentry_command("disarm sentry mode"), "Sentry mode is off.")

    def test_an_armed_robot_watches_even_when_greeting_is_off(self):
        src = open(s.__file__, encoding="utf-8").read()
        seen = src[src.index("    def seen():"):src.index("    def rising():")]
        self.assertLess(seen.index("sentry.is_armed()"), seen.index('motion_on["on"]'))

    def test_a_guardian_needs_a_passcode_to_watch_and_to_show_photos(self):
        with mock.patch.object(s, "ROBOT_ID", "guardian-f"):
            name = self.c.post("/api/take-photo").get_json()["name"]
            open(self.d + "/reference.jpg", "wb").write(b"jpg")
            closed = ("/photos/" + name, "/api/photos", "/photos", "/assets/reference.jpg", "/api/checkin/photo/" + name)
            for path in closed:
                self.assertEqual(self.c.get(path).status_code, 403, path)
            r = self.c.post("/api/sentry", json={"armed": True})
            self.assertEqual((r.status_code, al_sentry.is_armed()), (409, False))
            self.assertIn("passcode", s.sentry_command("arm sentry mode"))
            self.assertFalse(al_sentry.is_armed())
            self.assertTrue(self.c.get("/api/sentry").get_json()["needs_passcode"])
            # the owner is never locked out: the panel opens and the passcode is set there
            self.assertEqual(self.c.get("/api/lock/status").get_json(), {"set": False, "signed_in": True, "wait": 0})
            self.assertEqual(self.c.post("/api/lock/set", json={"new": "a test passcode"}).status_code, 200)
            for path in closed[:4]:
                self.assertEqual(self.c.get(path).status_code, 200, path)
            self.assertTrue(self.c.post("/api/sentry", json={"armed": True}).get_json()["armed"])
            # while she watches the lock stays on, and a stranger's browser gets nothing
            self.assertEqual(self.c.post("/api/lock/clear", json={"current": "a test passcode"}).status_code, 409)
            stranger = s.app.test_client()
            for path in closed + ("/api/sentry", "/sentry"):
                self.assertEqual(stranger.get(path).status_code, 401, path)
            self.assertEqual(stranger.post("/api/sentry", json={"armed": False}).status_code, 401)
            self.assertTrue(al_sentry.is_armed())
            # forgotten: the lock is removed at the robot, she keeps watching, the panel opens, photos close until a new one is set
            os.remove(s.glock.LOCK_FILE)
            self.assertTrue(al_sentry.is_armed())
            self.assertEqual(stranger.get("/api/lock/status").status_code, 200)
            self.assertEqual(stranger.get("/photos/" + name).status_code, 403)

    def test_other_robots_keep_working_without_a_passcode(self):
        for other in (None, "alice", "astrad"):
            with mock.patch.object(s, "ROBOT_ID", other):
                self.assertFalse(s.passcode_missing())
                self.assertEqual(self.c.get("/api/photos").status_code, 200)

    def test_the_panel_page_can_run_her_skill_cards(self):
        """A raw line break inside one quoted line stopped the whole script, so her Sentry card never appeared."""
        page = open(os.path.join(os.path.dirname(s.__file__), "..", "index.html"), encoding="utf-8").read()
        line = page[page.index('msg("scBody", c.name'):]
        self.assertNotIn("\n", line[:line.index("c.source);")])


if __name__ == "__main__":
    unittest.main()
