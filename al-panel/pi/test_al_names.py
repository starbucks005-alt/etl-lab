import unittest

import al_names as n


class Names(unittest.TestCase):
    def test_corrections_are_left_out(self):
        for said in ("I am Guardian, not Astris.", "I am Astri, not Astra.", "I\u2019m Teddy, not Astro!", "It's Astri, not Astra.", "Not Astra, I'm Astri!",
                     "I'm not Alexa.", "My name isn't Ted.", "I am not astra."):
            self.assertEqual(n.scrub(said + " Want to play?"), "Want to play?", said)
        self.assertEqual(n.scrub("I'm Astri. Not Astra. Hi!"), "I'm Astri. Hi!")

    def test_ordinary_talk_stays(self):
        for said in ("I'm not sure.", "I am not a real person.", "I'm Astro and I'm not sleepy.", "I am Guardian, your lookout.",
                     "TB is not a real bear. The time is 3.5 hours."):
            self.assertEqual(n.scrub(said), said)


if __name__ == "__main__":
    unittest.main()
