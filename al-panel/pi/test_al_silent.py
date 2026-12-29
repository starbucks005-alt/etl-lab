import os
import tempfile
import unittest

import al_photo as ph
import al_sentry as sn


class SilentPhoto(unittest.TestCase):
    def setUp(self):
        d = tempfile.mkdtemp()
        self.folder = os.path.join(d, "photos")
        self.line = os.path.join(d, "line.wav")
        self.played = []
        self.slept = []

    def shoot(self, **kw):
        return ph.take_photo(play=lambda: self.played.append(1), capture_fn=lambda p: open(p, "wb").write(b"jpg"),
                             sleep=lambda s: self.slept.append(s), folder=self.folder, line_file=self.line, **kw)

    def test_the_default_still_says_it_first_and_needs_the_line(self):
        r = self.shoot()
        self.assertFalse(r["ok"])
        self.assertIn("spoken line is missing", r["why"])
        self.assertEqual(self.played, [])
        open(self.line, "wb").write(b"x")
        r = self.shoot()
        self.assertTrue(r["ok"])
        self.assertEqual(self.played, [1])
        self.assertEqual(len(self.slept), 1)

    def test_a_failed_announcement_still_means_no_photo(self):
        open(self.line, "wb").write(b"x")
        def boom():
            raise OSError("speaker busy")
        r = ph.take_photo(play=boom, capture_fn=lambda p: open(p, "wb").write(b"jpg"), sleep=lambda s: None, folder=self.folder, line_file=self.line)
        self.assertFalse(r["ok"])

    def test_silent_says_nothing_waits_for_nothing_and_needs_no_line(self):
        r = self.shoot(silent=True)
        self.assertTrue(r["ok"])
        self.assertEqual(self.played, [])
        self.assertEqual(self.slept, [])
        self.assertTrue(os.path.isfile(os.path.join(self.folder, r["name"])))


class SilentSentry(unittest.TestCase):
    def setUp(self):
        d = tempfile.mkdtemp()
        self.st, self.al = os.path.join(d, "s.json"), os.path.join(d, "a.json")
        sn._last_alert[0] = 0.0
        self.calls = []

    def arm(self, now=1000):
        sn.set_armed(True, now=now, path=self.st)

    def motion(self, now=2000, silent_fn=True):
        return sn.on_motion(lambda: self.calls.append("announced") or {"ok": True, "name": "a.jpg"},
                            alarm_fn=lambda: self.calls.append("alarm"), clock=lambda: now, state_path=self.st, alerts_path=self.al,
                            silent_fn=(lambda: self.calls.append("silent") or {"ok": True, "name": "s.jpg"}) if silent_fn else None)

    def test_silent_is_how_she_starts(self):
        """Dr. O, 2026-12-29: announcing while she watches could hurt the family."""
        self.arm()
        self.assertTrue(sn.load_state(self.st)["silent"])
        r = self.motion()
        self.assertEqual(self.calls, ["silent"])
        self.assertTrue(r["silent"])
        self.assertEqual(r["photo"], "s.jpg")
        self.assertTrue(sn.alerts(self.al)[0]["silent"])

    def test_a_robot_armed_under_the_old_file_is_silent_too(self):
        import json
        json.dump({"armed": True, "since": 1, "live_at": 2, "alarm": True, "silent": False, "silent_ack_t": None}, open(self.st, "w"))
        self.motion()
        self.assertEqual(self.calls, ["silent"])

    def test_silent_also_means_no_alarm_even_when_the_alarm_is_on(self):
        self.arm()
        sn.set_alarm(True, path=self.st)
        self.motion()
        self.assertEqual(self.calls, ["silent"])

    def test_the_owner_can_switch_announcing_back_on(self):
        self.arm()
        sn.set_alarm(True, path=self.st)
        sn.set_silent(False, path=self.st)
        r = self.motion()
        self.assertEqual(self.calls, ["announced", "alarm"])
        self.assertFalse(r["silent"])
        sn.set_silent(True, path=self.st)
        self.assertTrue(sn.load_state(self.st)["silent"])

    def test_without_a_silent_function_no_photo_is_announced_by_mistake(self):
        self.arm()
        r = self.motion(silent_fn=False)
        self.assertEqual(self.calls, [])
        self.assertFalse(r["ok"])

    def test_arming_and_disarming_keep_the_choice(self):
        sn.set_silent(False, path=self.st)
        self.arm()
        self.assertFalse(sn.load_state(self.st)["silent"])
        sn.set_armed(False, path=self.st)
        self.assertFalse(sn.load_state(self.st)["silent"])

    def test_not_armed_does_nothing_even_when_silent(self):
        self.assertIsNone(self.motion())
        self.assertEqual(self.calls, [])

    def test_quiet_only_while_armed_and_after_the_exit_delay(self):
        self.assertFalse(sn.is_quiet(now=5000, path=self.st))
        self.arm(now=1000)
        self.assertFalse(sn.is_quiet(now=1000 + sn.EXIT_DELAY_SECONDS - 1, path=self.st))
        self.assertTrue(sn.is_quiet(now=1000 + sn.EXIT_DELAY_SECONDS, path=self.st))
        sn.set_silent(False, path=self.st)
        self.assertFalse(sn.is_quiet(now=5000, path=self.st))


class Hushed(unittest.TestCase):
    """While she is watching silently a photo is never announced, whoever asks for it."""
    def tearDown(self):
        ph.hushed = None

    def test_an_announced_photo_is_refused_and_a_silent_one_is_taken(self):
        d = tempfile.mkdtemp()
        line, played = os.path.join(d, "line.wav"), []
        open(line, "wb").write(b"x")
        kw = dict(play=lambda: played.append(1), capture_fn=lambda p: open(p, "wb").write(b"jpg"), sleep=lambda s: None, folder=d, line_file=line)
        ph.hushed = lambda: True
        self.assertFalse(ph.take_photo(**kw)["ok"])
        self.assertTrue(ph.take_photo(silent=True, **kw)["ok"])
        self.assertEqual(played, [])
        ph.hushed = lambda: False
        self.assertTrue(ph.take_photo(**kw)["ok"])
        self.assertEqual(played, [1])


if __name__ == "__main__":
    unittest.main()
