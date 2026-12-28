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
        self.assertIn("Is this about studies", result["answer"])
        self.bot.index.search.assert_not_called()

    def test_bare_stress_uses_ontology_clarification_when_map_is_on(self):
        mapped = self.bot.ask("I am stressed", use_ontology=True)
        plain = self.bot.ask("I am stressed", use_ontology=False)

        self.assertEqual(mapped["mode"], "clarify")
        self.assertEqual(plain["mode"], "clarify")
        self.assertEqual(mapped["answer"], self.bot.onto.clarifying_question(
            self.bot.onto.detect("I am stressed")[0]
        ))
        self.assertNotEqual(mapped["answer"], plain["answer"])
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

    def test_answer_labels_only_cited_document_types(self):
        general_hit = {
            "file": "exam_stress.md",
            "title": "Exam stress guide",
            "type": "general",
            "source": "knowledge/exam_stress.md",
            "text": "Try slow breathing.",
            "similarity": 0.8,
            "score": 0.8,
        }
        institutional_hit = {
            "file": "university_services.md",
            "title": "University services",
            "type": "institutional",
            "source": "knowledge/university_services.md",
            "text": "Contact student services.",
            "similarity": 0.7,
            "score": 0.7,
        }
        self.bot.index.search.return_value = ([general_hit, institutional_hit], 0.8)
        self.bot.generate = Mock(return_value="The university service can help [2].")

        result = self.bot.ask("How do I get help?")

        self.assertTrue(
            result["answer"].startswith("**Sources in this answer: University information**")
        )

    def test_answer_labels_all_sources_when_no_documents_are_cited(self):
        general_hit = {
            "file": "exam_stress.md",
            "title": "Exam stress guide",
            "type": "general",
            "source": "knowledge/exam_stress.md",
            "text": "Try slow breathing.",
            "similarity": 0.8,
            "score": 0.8,
        }
        public_hit = {
            "file": "public_helplines.md",
            "title": "Public helplines",
            "type": "public",
            "source": "knowledge/public_helplines.md",
            "text": "Call a support line.",
            "similarity": 0.7,
            "score": 0.7,
        }
        self.bot.index.search.return_value = ([general_hit, public_hit], 0.8)
        self.bot.generate = Mock(return_value="Here are a few possible next steps.")

        result = self.bot.ask("What should I do?")

        self.assertTrue(
            result["answer"].startswith(
                "**Sources in this answer: General guidance, Public service information**"
            )
        )


if __name__ == "__main__":
    unittest.main()
