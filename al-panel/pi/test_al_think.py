"""Think first. The model is pretended."""
import os
import tempfile
import unittest

import al_think as th


class Reply:
    def __init__(self, status, text=""):
        self.status_code, self.text = status, text

    def json(self):
        return {"content": [{"type": "text", "text": self.text}]}


class Think(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.switch = os.path.join(self.tmp.name, "think_first")
        open(self.switch, "w").close()
        self.sent, self.logged = [], []

    def tearDown(self):
        self.tmp.cleanup()

    def ask(self, text, *replies, **kw):
        queue = list(replies)

        def post(url, **k):
            self.sent.append(k["json"])
            r = queue.pop(0)
            if isinstance(r, Exception):
                raise r
            return r

        return th.should_answer(text, kw.get("recent", ""), "Guardian F", lambda: "k", post=post,
                                switch=kw.get("switch", self.switch), log=self.logged.append)

    def test_yes_answers_and_no_stays_quiet(self):
        self.assertTrue(self.ask("what color is the sky", Reply(200, "YES")))
        self.assertFalse(self.ask("put the bracket on the plate and slice it", Reply(200, "NO")))
        self.assertFalse(self.ask("hmm", Reply(200, "I am not sure")))

    def test_without_the_file_nothing_changes_and_nothing_is_asked(self):
        self.assertTrue(self.ask("slice it", switch=os.path.join(self.tmp.name, "missing")))
        self.assertEqual(self.sent, [])

    def test_quiet_requests_always_go_through_unasked(self):
        self.assertTrue(self.ask("quiet for an hour"))
        self.assertEqual(self.sent, [])

    def test_the_small_model_is_tried_first(self):
        self.assertTrue(self.ask("what time is it", Reply(404), Reply(200, "yes")))
        self.assertEqual([m["model"] for m in self.sent], th.MODELS)

    def test_no_network_means_quiet_and_says_why(self):
        self.assertFalse(self.ask("what color is the sky", OSError("no network")))
        self.assertIn("could not ask", self.logged[-1])
        self.assertFalse(self.ask("what color is the sky", Reply(500)))
        self.assertEqual(len(self.sent), 2)

    def test_her_own_subjects_need_no_model(self):
        for q in ("How do I join InfraGard", "Are there any hazards we need to look out for today", "What is phishing",
                  "Who leads the energy sector", "Brief me"):
            self.assertTrue(self.ask(q), q)
        self.assertEqual(self.sent, [])

    def test_talk_about_her_subjects_is_still_judged(self):
        for q in ("We are going to InfraGard next week", "I printed the sector poster", "She did not understand me when I asked that"):
            self.assertFalse(self.ask(q, Reply(200, "NO")), q)
        self.assertEqual(len(self.sent), 3)

    def test_her_last_words_are_passed_along(self):
        self.ask("yes please", Reply(200, "YES"), recent='You said "Shall I read them?".')
        self.assertIn("Shall I read them", self.sent[0]["messages"][0]["content"])


if __name__ == "__main__":
    unittest.main()
