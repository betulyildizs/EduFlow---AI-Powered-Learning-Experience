"""Tests for backend/feedback.py (Member 4)."""
import unittest
from unittest.mock import patch

from backend import feedback
from shared.mock_data import next_level as mock_next_level


def make_quiz(topics):
    quiz = [{"id": f"q{i}", "prompt": f"Question {i}?", "options": ["A", "B", "C", "D"], "topic": t}
            for i, t in enumerate(topics)]
    keys = {q["id"]: (1, f"B is correct for question {i}.") for i, q in enumerate(quiz)}
    return quiz, keys


class FeedbackTests(unittest.TestCase):
    def run_quiz(self, topics, answers, level="Intermediate"):
        quiz, keys = make_quiz(topics)
        with patch.object(feedback, "_store", return_value=keys):
            return feedback.evaluate_quiz(quiz, {f"q{i}": a for i, a in enumerate(answers)}, level)

    # ---- grading and details
    def test_all_correct(self):
        r = self.run_quiz(["RAG", "Transformers"], [1, 1])
        self.assertEqual((r["score"], r["correct"], r["total"]), (100.0, 2, 2))
        self.assertTrue(all(d["is_correct"] for d in r["details"]))
        self.assertEqual(r["next_level"], "Advanced")

    def test_incorrect_answer_feedback(self):
        r = self.run_quiz(["RAG", "Transformers"], [1, 3])
        d = r["details"][1]
        self.assertFalse(d["is_correct"])
        self.assertEqual((d["selected_index"], d["correct_index"]), (3, 1))
        self.assertIn('"D"', d["feedback"])
        self.assertIn('"B"', d["feedback"])
        self.assertIn("B is correct", d["feedback"])
        self.assertEqual(r["score"], 50.0)

    def test_contract_keys_present(self):
        r = self.run_quiz(["RAG"], [1])
        self.assertEqual(set(r), {"score", "correct", "total", "details", "recommendation", "next_level"})
        for k in ("id", "prompt", "topic", "selected_index", "correct_index", "is_correct", "explanation"):
            self.assertIn(k, r["details"][0])

    def test_score_rounded(self):
        r = self.run_quiz(["A", "B", "C"], [1, 0, 0])
        self.assertEqual(r["score"], 33.3)

    # ---- weak topics and recommendation
    def test_weak_topics_unique_and_named(self):
        r = self.run_quiz(["RAG", "RAG", "Transformers", "Quantization"], [0, 0, 1, 2])
        self.assertIn("Review: RAG, Quantization.", r["recommendation"])
        self.assertEqual(r["recommendation"].count("RAG"), 1)

    def test_recommendation_mentions_level_move(self):
        r = self.run_quiz(["A", "B"], [0, 0], level="Intermediate")
        self.assertEqual(r["next_level"], "Beginner")
        self.assertIn("moved down from Intermediate", r["recommendation"])

    # ---- validation
    def test_missing_answer(self):
        quiz, keys = make_quiz(["A", "B"])
        with patch.object(feedback, "_store", return_value=keys):
            with self.assertRaisesRegex(ValueError, "missing: question 2"):
                feedback.evaluate_quiz(quiz, {"q0": 1}, "Beginner")

    def test_unknown_question_id(self):
        quiz, keys = make_quiz(["A"])
        with patch.object(feedback, "_store", return_value=keys):
            with self.assertRaises(ValueError):
                feedback.evaluate_quiz(quiz, {"q0": 1, "zzz": 0}, "Beginner")

    def test_invalid_answer_values(self):
        quiz, keys = make_quiz(["A"])
        with patch.object(feedback, "_store", return_value=keys):
            for bad in (4, -1, "1", 1.0, True, None):
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    feedback.evaluate_quiz(quiz, {"q0": bad}, "Beginner")

    def test_invalid_level_and_empty_quiz(self):
        quiz, keys = make_quiz(["A"])
        with patch.object(feedback, "_store", return_value=keys):
            with self.assertRaises(ValueError):
                feedback.evaluate_quiz(quiz, {"q0": 1}, "Expert")
            with self.assertRaises(ValueError):
                feedback.evaluate_quiz([], {}, "Beginner")

    def test_stale_quiz_without_keys(self):
        quiz, _ = make_quiz(["A"])
        with patch.object(feedback, "_store", return_value={}):
            with self.assertRaisesRegex(ValueError, "Generate a new quiz"):
                feedback.evaluate_quiz(quiz, {"q0": 1}, "Beginner")

    def test_duplicate_ids(self):
        quiz, keys = make_quiz(["A", "B"])
        quiz[1]["id"] = "q0"
        with patch.object(feedback, "_store", return_value=keys):
            with self.assertRaises(ValueError):
                feedback.evaluate_quiz(quiz, {"q0": 1}, "Beginner")

    # ---- option_notes (3-tuple keys from generation)
    def notes_quiz(self, correct=2):
        quiz = [{"id": "q0", "prompt": "Q?", "options": ["Alpha", "Beta", "Gamma", "Delta"], "topic": "T"}]
        notes = [f"Note for {o}." for o in quiz[0]["options"]]
        return quiz, {"q0": (correct, "General explanation.", notes)}

    def test_wrong_answer_explains_chosen_option(self):
        quiz, keys = self.notes_quiz(correct=2)
        with patch.object(feedback, "_store", return_value=keys):
            d = feedback.evaluate_quiz(quiz, {"q0": 0}, "Beginner")["details"][0]
        self.assertIn('You chose "Alpha": Note for Alpha.', d["feedback"])
        self.assertIn('correct answer is "Gamma": Note for Gamma.', d["feedback"])
        self.assertNotIn("Note for Beta", d["feedback"])
        self.assertEqual((d["selected_note"], d["correct_note"]), ("Note for Alpha.", "Note for Gamma."))
        self.assertEqual(d["explanation"], "General explanation.")

    def test_correct_answer_with_notes_uses_explanation(self):
        quiz, keys = self.notes_quiz(correct=3)
        with patch.object(feedback, "_store", return_value=keys):
            d = feedback.evaluate_quiz(quiz, {"q0": 3}, "Beginner")["details"][0]
        self.assertTrue(d["is_correct"])
        self.assertEqual(d["feedback"], 'Correct: "Delta". General explanation.')

    def test_notes_follow_shuffled_order(self):
        # generation shuffles options and notes together; feedback must index both the same way
        for correct in range(4):
            for chosen in range(4):
                if chosen == correct:
                    continue
                quiz, keys = self.notes_quiz(correct=correct)
                with patch.object(feedback, "_store", return_value=keys):
                    d = feedback.evaluate_quiz(quiz, {"q0": chosen}, "Beginner")["details"][0]
                opt = quiz[0]["options"]
                self.assertIn(f'"{opt[chosen]}": Note for {opt[chosen]}.', d["feedback"])
                self.assertIn(f'"{opt[correct]}": Note for {opt[correct]}.', d["feedback"])

    def test_two_tuple_key_still_supported(self):
        r = self.run_quiz(["RAG"], [0])
        d = r["details"][0]
        self.assertIsNone(d["selected_note"])
        self.assertIn("B is correct for question 0.", d["feedback"])

    def test_malformed_notes_fall_back_to_explanation(self):
        quiz = [{"id": "q0", "prompt": "Q?", "options": ["A", "B", "C", "D"], "topic": "T"}]
        for bad in (["only", "three", "notes"], ["a", "b", "", "d"], "not a list", None):
            with self.subTest(bad=bad), patch.object(feedback, "_store", return_value={"q0": (1, "Expl.", bad)}):
                d = feedback.evaluate_quiz(quiz, {"q0": 0}, "Beginner")["details"][0]
                self.assertIn("Expl.", d["feedback"])
                self.assertIsNone(d["selected_note"])

    def test_invalid_key_rejected(self):
        quiz = [{"id": "q0", "prompt": "Q?", "options": ["A", "B", "C", "D"], "topic": "T"}]
        for bad in ((7, "x"), ("1", "x"), (1,), (1, "x", [], "extra")):
            with self.subTest(bad=bad), patch.object(feedback, "_store", return_value={"q0": bad}):
                with self.assertRaises(ValueError):
                    feedback.evaluate_quiz(quiz, {"q0": 0}, "Beginner")

    # ---- level rule
    def test_threshold_boundaries(self):
        cases = [("Intermediate", 80, "Advanced"), ("Intermediate", 79.9, "Intermediate"),
                 ("Intermediate", 50, "Intermediate"), ("Intermediate", 49.9, "Beginner"),
                 ("Advanced", 100, "Advanced"), ("Beginner", 0, "Beginner")]
        for level, score, expected in cases:
            with self.subTest(level=level, score=score):
                self.assertEqual(feedback.next_level(level, score), expected)

    def test_rule_matches_mock(self):
        for level in feedback.LEVELS:
            for score in (0, 33.3, 49.9, 50, 66.7, 79.9, 80, 100):
                self.assertEqual(feedback.next_level(level, score), mock_next_level(level, score))


if __name__ == "__main__":
    unittest.main()
