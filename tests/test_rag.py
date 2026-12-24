import unittest
from unittest.mock import patch

import numpy as np

from rag import VectorIndex


class VectorIndexTests(unittest.TestCase):
    def test_lexical_overlap_can_promote_matching_adjustment_chunk(self):
        index = VectorIndex.__new__(VectorIndex)
        index.chunks = [
            {
                "file": "exam_stress.md",
                "title": "Exam stress guide",
                "text": "Exam revision timing sleep and nerves.",
            },
            {
                "file": "adjustment_wellbeing.md",
                "title": "Adjustment and wellbeing guide",
                "text": "Feeling lonely or homesick in the first months is common.",
            },
        ]
        index.vectors = np.array([[0.9, 0.0], [0.85, 0.5268]])

        with patch("rag.embed", return_value=np.array([[1.0, 0.0]])):
            with patch("rag.config.TOP_K", 2):
                hits, best_similarity = index.search(
                    "first year student feel lonely homesick university"
                )

        self.assertEqual(hits[0]["file"], "adjustment_wellbeing.md")
        self.assertEqual(best_similarity, 0.9)


if __name__ == "__main__":
    unittest.main()
