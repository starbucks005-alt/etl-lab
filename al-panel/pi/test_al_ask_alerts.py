"""Asking her about her alerts."""
import json
import os
import tempfile
import unittest
from unittest import mock

import al_alert as aa
import al_briefing as bf
import al_think as th


class AskAlerts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.p = os.path.join(self.tmp.name, "alerts.json")
        self.files = (os.path.join(self.tmp.name, "welcome.json"), os.path.join(self.tmp.name, "meeting.json"))

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, *alerts):
        with open(self.p, "w") as f:
            json.dump({"speak": False, "active": [{"id": str(i), "source": "Network watch", "text": t, "tier": tier, "t": at, "n": 1}
                                                  for i, (tier, at, t) in enumerate(alerts)]}, f)

    def say(self, now=10000):
        return aa.say(self.p, now, self.files)

    def test_the_ways_it_is_asked(self):
        for q in ("Guardian, what's your alert?", "what is the alert", "any alerts?", "do you have any alerts", "what alerts do you have",
                  "why are you pulsing", "why is your mouth flashing", "what's wrong", "tell me the alert", "read me your alerts"):
            self.assertTrue(aa.wants(q), q)
        for q in ("any weather alerts", "any InfraGard alerts", "any new CISA alerts", "I got an email alert yesterday", "what do we do in a tornado"):
            self.assertFalse(aa.wants(q), q)

    def test_none(self):
        self.assertEqual(self.say()[0], "I have no alerts.")

    def test_newest_most_serious_first_and_only_the_end_of_an_address(self):
        self.put((2, 100, "An unknown device joined the network: 10.0.0.7"), (2, 9100, "An unknown device joined the network: 10.0.0.146"),
                 (2, 5000, "An unknown device joined the network: 10.0.0.9"))
        spoken, shown = self.say()
        self.assertIn("I have 3 watch alerts. First, 15 minutes ago: An unknown device joined the network, address ending 146.", spoken)
        self.assertIn("Then, 1 hour ago", spoken)
        self.assertIn("And 1 more on my panel.", spoken)
        self.assertNotIn("10.0.0", spoken)
        self.assertIn("10.0.0.7", shown)
        self.put((2, 9990, "A watch thing"), (3, 100, "Water on the floor"))
        self.assertIn("the most serious urgent. First, 2 hours ago: Water on the floor.", self.say()[0])

    def test_in_company_no_address_is_said(self):
        self.put((2, 9990, "An unknown device joined the network: 10.0.0.146"))
        with open(self.files[0], "w") as f:
            json.dump({"crowd": True}, f)
        spoken = self.say()[0]
        self.assertEqual(spoken, "I have one watch alert. Just now: An unknown device joined the network. It is on my panel.")
        self.assertNotIn("146", spoken)

    def test_it_comes_before_the_other_answers_and_needs_no_model(self):
        with mock.patch.object(aa, "say", lambda: ("I have no alerts.", "I have no alerts.")):
            self.assertEqual(bf.reply("Guardian, what's your alert?")[0], "I have no alerts.")
        self.assertTrue(th.her_subject("what's your alert?"))


if __name__ == "__main__":
    unittest.main()
