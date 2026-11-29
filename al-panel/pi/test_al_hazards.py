"""Today's hazards. No network: the weather lookup is replaced."""
import unittest
from unittest import mock

import al_briefing as bf

CARD = {"county": "Someplace", "risks": [{"hazard": "Tornado", "rating": "Relatively High"}, {"hazard": "Strong wind", "rating": "Relatively High"},
                                          {"hazard": "Heat wave", "rating": "Relatively Moderate"}]}
WEATHER = {"id": "weather", "ok": True, "spoken": "The National Weather Service lists no active alerts for your area.", "lines": []}


def ask(text, card=CARD, active=()):
    with mock.patch.object(bf, "_weather", lambda get, path: WEATHER):
        return bf.reply(text, get=object(), alerts_view=lambda: {"active": list(active)}, card=card)


class Hazards(unittest.TestCase):
    def test_the_ways_it_is_asked(self):
        for q in ("are there any hazards we need to look out for today", "Hazards of Mystery Lookout for this morning.", "any hazards today?",
                  "what hazards should we watch for today", "is there anything we should watch out for today", "any dangers", "are there any security hazards"):
            self.assertTrue(bf.wants_hazards(q), q)

    def test_other_questions_are_left_alone(self):
        for q in ("what do we do in a tornado", "what are the hazards of benzene", "what are the dangers of smoking today",
                  "what is the weather today", "that is a hazard", "look out the window", "brief me"):
            self.assertFalse(bf.wants_hazards(q), q)

    def test_the_answer(self):
        spoken, shown = ask("any hazards today", active=[{"name": "watch", "text": "An unknown device joined the network: 10.0.0.9"}])
        self.assertIn("no active alerts", spoken)
        self.assertIn("1 alert waiting on my panel.", spoken)
        self.assertIn("strong wind and tornado. That is not a forecast for today.", spoken)
        self.assertNotIn("10.0.0.9", spoken)
        self.assertIn("10.0.0.9", shown)
        self.assertNotIn("Someplace", shown)

    def test_no_place_card(self):
        spoken, _ = ask("any hazards today", card={})
        self.assertIn("Nothing is on my alert panel.", spoken)
        self.assertNotIn("long run", spoken)


if __name__ == "__main__":
    unittest.main()
