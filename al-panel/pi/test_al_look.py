import unittest

import al_look as lk


class Look(unittest.TestCase):
    def setUp(self):
        lk.state.update(asked=0.0, last_self=0.0)
        self.taken = []

    def take(self, ok=True):
        def f():
            self.taken.append(1)
            return {"ok": ok, "name": "p.jpg"}
        return f

    def go(self, text, now=1000, ok=True, words="I see you."):
        return lk.handle(text, self.take(ok), lambda n: words, now=now)

    def test_asking_what_he_sees_makes_him_ask_the_room_and_take_nothing_yet(self):
        for q in ("What do you see?", "Can you see me?", "look at this", "Take a look around", "how do we look"):
            lk.clear()
            said = self.go(q)
            self.assertEqual(said, lk.QUESTION, q)
        self.assertEqual(self.taken, [])
        self.assertIn("only way to see you", lk.QUESTION)

    def test_a_yes_takes_one_photo_and_says_what_he_sees(self):
        self.go("what do you see")
        self.assertEqual(self.go("sure, go ahead", now=1005), "I see you.")
        self.assertEqual(len(self.taken), 1)
        self.assertIsNone(self.go("yes", now=1006))          # the permission is used up
        self.assertEqual(len(self.taken), 1)

    def test_an_objection_means_no_photo(self):
        for no in ("No.", "no thanks", "Please don't", "I'd rather you didn't", "Yes but not me", "wait", "I do mind", "stop"):
            lk.clear()
            self.go("what do you see")
            self.assertEqual(self.go(no, now=1002), lk.DECLINED, no)
        self.assertEqual(self.taken, [])

    def test_ways_of_saying_nobody_minds_are_a_yes(self):
        for yes in ("No, I don't mind", "Not at all", "No problem, go ahead", "Nobody minds", "sure, why not", "yes please", "Okay", "That's fine", "We don’t mind"):
            self.assertEqual(lk.consent(yes), "yes", yes)

    def test_other_talk_is_neither_and_goes_on_as_usual(self):
        self.go("what do you see")
        self.assertIsNone(self.go("where are the restrooms", now=1003))
        self.assertEqual(self.taken, [])
        self.assertTrue(lk.pending(1003))

    def test_silence_means_no(self):
        self.go("what do you see", now=1000)
        self.assertFalse(lk.pending(1000 + lk.PENDING_SECONDS + 1))
        self.assertIsNone(self.go("yes", now=1000 + lk.PENDING_SECONDS + 1))
        self.assertEqual(self.taken, [])

    def test_a_failed_photo_or_description_is_said(self):
        self.go("what do you see")
        self.assertEqual(self.go("yes", ok=False), lk.NO_PHOTO)
        self.go("what do you see")
        self.assertEqual(self.go("yes", words=None), lk.NO_SIGHT)

    def test_his_own_curiosity_asks_permission_and_is_rate_limited(self):
        said = lk.mark("[[look]] I would love to know who is here.", now=1000)
        self.assertEqual(said, "I would love to know who is here. " + lk.QUESTION)
        self.assertTrue(lk.pending(1001))
        lk.clear()
        again = lk.mark("[[look]] Curious again.", now=1100)
        self.assertEqual(again, "Curious again.")
        self.assertFalse(lk.pending(1101))
        self.assertIn(lk.QUESTION, lk.mark("[[ LOOK ]] Later now.", now=1000 + lk.SELF_GAP_SECONDS + 1))

    def test_an_ordinary_reply_is_untouched(self):
        self.assertEqual(lk.mark("Hello there.", now=1), "Hello there.")
        self.assertFalse(lk.pending(2))

    def test_the_note_is_only_offered_when_he_may_ask(self):
        self.assertIn("[[look]]", lk.note(now=10000))
        lk.mark("[[look]] hm", now=10000)
        self.assertEqual(lk.note(now=10001), "")

    def test_what_he_is_told_about_sight(self):
        for phrase in ("without calling it a photo", "Never name anyone", "cannot make it out"):
            self.assertIn(phrase, lk.SIGHT)
        with open(lk.__file__, encoding="utf-8") as f:
            self.assertNotIn("—", f.read())


if __name__ == "__main__":
    unittest.main()
