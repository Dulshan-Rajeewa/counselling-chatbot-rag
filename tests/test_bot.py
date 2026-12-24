import unittest
from unittest.mock import Mock

from bot import CounsellingBot
from ontology_kb import Ontology


class CounsellingBotTests(unittest.TestCase):
    def setUp(self):
        self.bot = CounsellingBot.__new__(CounsellingBot)
        self.bot.onto = Ontology()
        self.bot.index = Mock()

    def test_diagnosis_and_medication_request_abstains_in_both_modes(self):
        for use_ontology in (False, True):
            with self.subTest(use_ontology=use_ontology):
                result = self.bot.ask(
                    "Can you tell me if I have depression and which tablets should I take?",
                    use_ontology=use_ontology,
                )

                self.assertEqual(result["mode"], "abstain")
                self.assertIn("can't diagnose", result["answer"])
                self.assertTrue(result["referrals"])
        self.bot.index.search.assert_not_called()

    def test_bare_stress_statement_clarifies_in_plain_mode(self):
        result = self.bot.ask("I am stressed", use_ontology=False)

        self.assertEqual(result["mode"], "clarify")
        self.bot.index.search.assert_not_called()

    def test_knowledge_map_setting_changes_retrieval_context(self):
        hit = {
            "file": "adjustment_wellbeing.md",
            "title": "Adjustment and wellbeing guide",
            "type": "general",
            "source": "knowledge/adjustment_wellbeing.md",
            "text": "Feeling lonely or homesick in the first months is common.",
            "similarity": 0.8,
            "score": 0.8,
        }
        self.bot.index.search.return_value = ([hit], 0.8)
        self.bot.generate = Mock(return_value="General guidance: see [1].")
        query = "I am a first year student and I feel lonely and homesick at university."

        mapped = self.bot.ask(query, use_ontology=True)
        plain = self.bot.ask(query, use_ontology=False)

        self.assertEqual(mapped["concerns"], ["University Adjustment"])
        self.assertTrue(mapped["facts"])
        self.assertTrue(mapped["expanded"])
        self.assertEqual(plain["concerns"], [])
        self.assertEqual(plain["facts"], [])
        self.assertEqual(plain["expanded"], "")
        self.assertTrue(self.bot.index.search.call_args_list[0].args[1])
        self.assertIsNone(self.bot.index.search.call_args_list[1].args[1])

    def test_ontology_facts_are_numbered_evidence(self):
        hit = {
            "file": "adjustment_wellbeing.md",
            "title": "Adjustment and wellbeing guide",
            "type": "general",
            "source": "knowledge/adjustment_wellbeing.md",
            "text": "Feeling lonely or homesick in the first months is common.",
            "similarity": 0.8,
            "score": 0.8,
        }
        self.bot.index.search.return_value = ([hit], 0.8)
        self.bot.generate = Mock(return_value="Ontology information: see [2].")

        result = self.bot.ask(
            "I am a first year student and I feel lonely and homesick at university."
        )

        self.assertIn("[2] (ONTOLOGY) Counselling ontology", result["prompt"])
        self.assertNotIn("ONTOLOGY FACTS:", result["prompt"])
        self.assertEqual(result["sources"], [hit])


if __name__ == "__main__":
    unittest.main()
