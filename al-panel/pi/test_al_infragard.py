"""The InfraGard reference."""
import json
import os
import tempfile
import unittest

import al_inbox
import al_infragard as ig
import al_sectors


class InfraGard(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.role = os.path.join(self.tmp.name, "role.json")
        with open(self.role, "w") as f:
            json.dump({"name": "Dr. Example", "title": "National Secretary", "chapter": "InfraGard Somewhere"}, f)

    def tearDown(self):
        self.tmp.cleanup()

    def say(self, q, role=None):
        r = ig.reply(q, role or os.path.join(self.tmp.name, "none.json"))
        return r[0] if r else None

    def test_each_kind_of_question(self):
        for q, key in (("Guardian, what is Infragard?", "what"), ("what is infra guard", "what"), ("tell me about InfraGard", "what"),
                       ("how do I join InfraGard", "membership"), ("what are the membership requirements", "membership"),
                       ("how much does InfraGard cost", "cost"), ("is there a background check to join InfraGard", "vetting"),
                       ("what are the benefits of InfraGard", "benefits"), ("when was InfraGard founded", "history"),
                       ("what is the InfraGard mission", "mission"), ("how does InfraGard work with the FBI", "structure"),
                       ("are there local InfraGard chapters", "chapters"), ("what InfraGard councils are there", "councils"),
                       ("why are the 16 sectors important", "sectors_matter"), ("what is critical infrastructure", "sectors_matter")):
            self.assertEqual(self.say(q), ig.ANSWERS[key], q)

    def test_the_board(self):
        self.assertIn("Terry Oroszi", self.say("who is the national secretary of InfraGard"))
        self.assertIn("Daniel Honore", self.say("who is the InfraGard vice president"))
        self.assertIn("Tom Markert", self.say("who is the InfraGard president"))
        self.assertIn("Douglas Farber", self.say("who chairs the InfraGard board"))
        self.assertIn("Treasurer Chris Flacker", self.say("who is on the InfraGard national board"))

    def test_the_owner_line_comes_only_from_the_file(self):
        q = "what is Dr. O's role in InfraGard"
        self.assertIn("Dr. Example is National Secretary", self.say(q, self.role))
        self.assertNotIn("Example", self.say(q) or "")

    def test_left_alone(self):
        for q in ("any InfraGard alerts, thanks", "what is the water sector", "who leads the energy sector", "what is the weather",
                  "list the critical infrastructure sectors", "we are going to InfraGard next week", "who is the president"):
            if q.startswith("any "):
                self.assertTrue(al_inbox.wants(q))        # the inbox is asked first, so alerts stay with the owner's notes
                continue
            self.assertIsNone(self.say(q), q)

    def test_it_does_not_make_things_up(self):
        self.assertEqual(self.say("does InfraGard have a uniform?"), "I don't know that one about InfraGard.")

    def test_the_sector_reference_passes_it_through(self):
        self.assertIn("partnership between the FBI", al_sectors.sector_reply("what is InfraGard")[0])
        self.assertIn("Department of Energy", al_sectors.sector_reply("who leads the energy sector")[0])
        self.assertIn("16 critical", al_sectors.sector_reply("list the critical infrastructure sectors")[0])


if __name__ == "__main__":
    unittest.main()
