import time
import unittest

import al_fireside


class Ears(unittest.TestCase):
    def setUp(self):
        self.sent, self.view, self.heard = [], {"on": True, "stop": 0, "cue": None, "every": 1}, []
        self.words, self.hold = "Ted, hello", 0.0

    def post(self, url, body):
        self.sent.append(body)
        return dict(self.view)

    def hear(self, seconds, started, abort):
        self.heard.append(seconds)
        started()
        t0 = time.time()
        while time.time() - t0 < self.hold and not abort():
            time.sleep(0.02)
        return self.words

    def bot(self, hear=True):
        return al_fireside.Fireside("astrad", "Ted", self.post, lambda a: "x", lambda w: None, lambda: None,
                                    here=".", log=lambda t: None, hear=self.hear if hear else None)

    def acts(self, name):
        return [b for b in self.sent if b["action"] == name]

    def wait(self, cond):
        for _ in range(100):
            if cond():
                return True
            time.sleep(0.02)
        return False

    def test_she_says_she_can_hear_only_when_she_can(self):
        self.bot().once()
        self.assertTrue(self.acts("poll")[0]["ears"])
        self.sent.clear()
        self.bot(hear=False).once()
        self.assertNotIn("ears", self.acts("poll")[0])

    def test_asked_to_listen_she_listens_once_and_reports(self):
        f = self.bot()
        self.view["listen"] = {"id": "w1", "ms": 7000}
        f.once()
        self.assertTrue(self.wait(lambda: self.acts("heard")))
        f.once()
        time.sleep(0.1)
        self.assertEqual(len(self.heard), 1)
        self.assertEqual(self.heard[0], 6.0)
        self.assertEqual((self.acts("heard")[0]["window"], self.acts("heard")[0]["said"]), ("w1", "Ted, hello"))
        self.assertTrue(self.wait(lambda: self.acts("hearing")))

    def test_never_without_being_asked_or_after_the_chat(self):
        f = self.bot()
        f.once()
        self.view.update(on=False, listen={"id": "w2", "ms": 7000})
        f.once()
        time.sleep(0.1)
        self.assertEqual(self.heard, [])

    def test_a_closed_pause_stops_her_listening_and_nothing_is_sent(self):
        f = self.bot()
        self.hold = 5.0
        self.view["listen"] = {"id": "w3", "ms": 7000}
        f.once()
        self.assertTrue(self.wait(lambda: self.heard))
        del self.view["listen"]
        f.once()
        self.assertTrue(self.wait(lambda: f.ear is None))
        self.assertEqual(self.acts("heard"), [])


if __name__ == "__main__":
    unittest.main()
