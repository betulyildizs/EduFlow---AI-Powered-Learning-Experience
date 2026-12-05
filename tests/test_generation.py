"""Unit tests for Owner 3's backend/generation.py module."""

import json
import unittest
from unittest.mock import patch

from backend import generation

SAMPLE_MATERIAL = (
    "Supervised learning trains a predictive model using labeled input-output pairs so the "
    "model learns a mapping from features to target values. Common supervised tasks include "
    "classification for discrete categories and regression for continuous numerical targets. "
    "To measure generalization performance reliably, practitioners separate data into a "
    "training split for parameter fitting, a validation split for hyperparameter tuning, and "
    "a held-out test split for final unbiased evaluation. Overfitting occurs when a model "
    "memorizes noise in the training data and consequently performs poorly on unseen examples."
)


def _valid_item(
    prompt="What is the role of a held-out test split in supervised learning?",
    options=None,
    topic="Model Generalization",
    correct_index=2,
    explanation=(
        "A held-out test split provides an unbiased final evaluation of generalization on "
        "unseen data, whereas training and validation splits fit parameters and tune "
        "hyperparameters."
    ),
    option_notes=None,
    source_quote="a held-out test split for final unbiased evaluation",
):
    item = {
        "prompt": prompt,
        "options": options
        or [
            "Fitting model parameters during training",
            "Tuning model hyperparameters",
            "Providing a final unbiased evaluation of generalization",
            "Generating synthetic training noise",
        ],
        "topic": topic,
        "correct_index": correct_index,
        "explanation": explanation,
        "source_quote": source_quote,
    }
    if option_notes is not None:
        item["option_notes"] = option_notes
    return item


class GenerationPromptTests(unittest.TestCase):
    def test_summary_prompts_differ_by_level(self):
        beginner = generation.build_summary_prompt("Beginner")
        intermediate = generation.build_summary_prompt("Intermediate")
        advanced = generation.build_summary_prompt("Advanced")
        self.assertNotEqual(beginner, intermediate)
        self.assertNotEqual(intermediate, advanced)
        self.assertIn("Beginner", beginner)
        self.assertIn("Intermediate", intermediate)
        self.assertIn("Advanced", advanced)
        self.assertIn(
            "Takeaway/Synthesis must only restate conclusions the material explicitly states",
            beginner,
        )

    def test_quiz_prompts_differ_by_level_and_include_retry_reason(self):
        beginner = generation.build_quiz_prompt("Beginner", 3)
        advanced = generation.build_quiz_prompt("Advanced", 3)
        retried = generation.build_quiz_prompt("Intermediate", 3, retry_reason="duplicate options")
        self.assertNotEqual(beginner, advanced)
        self.assertIn("exactly 3", beginner)
        self.assertIn("duplicate options", retried)


class SummaryGenerationTests(unittest.TestCase):
    def test_generate_summary_returns_stripped_text(self):
        with patch.object(generation, "_request", return_value="  Clean summary text.  ") as req:
            result = generation.generate_summary(SAMPLE_MATERIAL, "Intermediate")
        self.assertEqual(result, "Clean summary text.")
        self.assertEqual(req.call_count, 1)

    def test_generate_summary_rejects_invalid_inputs_before_request(self):
        with patch.object(generation, "_request") as req:
            with self.assertRaises(ValueError):
                generation.generate_summary("   ", "Beginner")
            with self.assertRaises(ValueError):
                generation.generate_summary(SAMPLE_MATERIAL, "Expert")
            with self.assertRaises(ValueError):
                generation.generate_summary(None, "Beginner")
        req.assert_not_called()

    def test_generate_summary_rejects_empty_model_response(self):
        with patch.object(generation, "_request", return_value="   "):
            with self.assertRaises(ValueError):
                generation.generate_summary(SAMPLE_MATERIAL, "Beginner")


class QuizGenerationValidTests(unittest.TestCase):
    def test_valid_quiz_hides_answer_key_and_source_quote(self):
        item = _valid_item()
        keys = {}
        with (
            patch.object(generation, "_request", return_value=json.dumps([item])),
            patch.object(generation, "_store", return_value=keys),
        ):
            quiz = generation.generate_quiz(SAMPLE_MATERIAL, "Intermediate", count=1)

        self.assertEqual(len(quiz), 1)
        self.assertEqual(set(quiz[0].keys()), {"id", "prompt", "options", "topic"})
        self.assertNotIn("correct_index", quiz[0])
        self.assertNotIn("explanation", quiz[0])
        self.assertNotIn("source_quote", quiz[0])
        self.assertIn(quiz[0]["id"], keys)
        stored_index, stored_explanation = keys[quiz[0]["id"]]
        self.assertEqual(
            quiz[0]["options"][stored_index], item["options"][item["correct_index"]]
        )
        self.assertEqual(stored_explanation, item["explanation"])

    def test_shuffles_options_and_remaps_correct_index(self):
        notes = [
            "Training splits fit model parameters, not test splits.",
            "Validation splits are used to tune hyperparameters.",
            "Correct: held-out test splits give an unbiased final generalization estimate.",
            "Test splits do not generate synthetic training noise.",
        ]
        item = _valid_item(correct_index=2, option_notes=notes)
        keys = {}
        with (
            patch.object(generation, "_request", return_value=json.dumps([item])),
            patch.object(generation, "_store", return_value=keys),
            patch.object(generation.random, "shuffle", side_effect=lambda seq: seq.reverse()),
        ):
            quiz = generation.generate_quiz(SAMPLE_MATERIAL, "Intermediate", count=1)

        self.assertEqual(quiz[0]["options"], list(reversed(item["options"])))
        self.assertNotIn("option_notes", quiz[0])
        stored_index, stored_explanation, stored_notes = keys[quiz[0]["id"]]
        self.assertEqual(stored_index, 1)
        self.assertEqual(stored_explanation, item["explanation"])
        self.assertEqual(stored_notes, list(reversed(notes)))
        self.assertEqual(quiz[0]["options"][stored_index], item["options"][2])
        self.assertEqual(stored_notes[stored_index], notes[2])

    def test_parses_fenced_and_prose_wrapped_and_object_wrapped_json(self):
        item = _valid_item()
        payloads = [
            f"```json\n{json.dumps([item])}\n```",
            f"Here are your questions:\n{json.dumps([item])}\nGood luck!",
            json.dumps({"questions": [item]}),
        ]
        for raw in payloads:
            keys = {}
            with (
                patch.object(generation, "_request", return_value=raw),
                patch.object(generation, "_store", return_value=keys),
            ):
                quiz = generation.generate_quiz(SAMPLE_MATERIAL, "Beginner", count=1)
            self.assertEqual(len(quiz), 1)
            self.assertEqual(len(keys), 1)

    def test_retries_once_after_malformed_json_and_succeeds(self):
        item = _valid_item()
        keys = {}
        with (
            patch.object(
                generation, "_request", side_effect=["not valid json", json.dumps([item])]
            ) as req,
            patch.object(generation, "_store", return_value=keys),
        ):
            quiz = generation.generate_quiz(SAMPLE_MATERIAL, "Advanced", count=1)

        self.assertEqual(len(quiz), 1)
        self.assertEqual(req.call_count, 2)
        second_prompt = req.call_args_list[1].args[0]
        self.assertIn("IMPORTANT CORRECTION", second_prompt)


class QuizGenerationInvalidTests(unittest.TestCase):
    def test_invalid_arguments_fail_before_llm_call(self):
        with patch.object(generation, "_request") as req:
            for bad_count in (0, 11, True, False, 2.5, "2"):
                with self.assertRaises(ValueError):
                    generation.generate_quiz(SAMPLE_MATERIAL, "Beginner", count=bad_count)
            with self.assertRaises(ValueError):
                generation.generate_quiz("", "Beginner", count=1)
            with self.assertRaises(ValueError):
                generation.generate_quiz(SAMPLE_MATERIAL, "Unknown", count=1)
        req.assert_not_called()

    def test_malformed_json_raises_after_retries_without_mock_fallback(self):
        keys = {}
        with (
            patch.object(generation, "_request", return_value="broken output") as req,
            patch.object(generation, "_store", return_value=keys),
        ):
            with self.assertRaises(ValueError):
                generation.generate_quiz(SAMPLE_MATERIAL, "Beginner", count=1)
        self.assertEqual(req.call_count, generation.MAX_GENERATION_ATTEMPTS)
        self.assertEqual(keys, {})

    def test_rejects_duplicate_options_and_bool_index_and_wrong_count(self):
        bad_payloads = [
            json.dumps([_valid_item(options=["Same", "same", "Other", "Fourth"])]),
            json.dumps([_valid_item(correct_index=True)]),
            json.dumps([_valid_item(correct_index=4)]),
            json.dumps([_valid_item(explanation="   ")]),
            json.dumps([_valid_item(option_notes=["Only", "three", "notes"])]),
            json.dumps([_valid_item(option_notes=["A", " ", "C", "D"])]),
            json.dumps([_valid_item(option_notes="not a list")]),
            json.dumps([_valid_item(), _valid_item()]),  # wrong count for count=1
        ]
        for payload in bad_payloads:
            keys = {}
            with (
                patch.object(generation, "_request", return_value=payload),
                patch.object(generation, "_store", return_value=keys),
            ):
                with self.assertRaises(ValueError):
                    generation.generate_quiz(SAMPLE_MATERIAL, "Beginner", count=1)
            self.assertEqual(keys, {})

    def test_rejects_duplicate_prompts_within_quiz(self):
        item = _valid_item()
        keys = {}
        with (
            patch.object(generation, "_request", return_value=json.dumps([item, item])),
            patch.object(generation, "_store", return_value=keys),
        ):
            with self.assertRaises(ValueError):
                generation.generate_quiz(SAMPLE_MATERIAL, "Intermediate", count=2)
        self.assertEqual(keys, {})

    def test_rejects_ungrounded_question_and_fabricated_quote(self):
        off_topic = _valid_item(
            prompt="Which European monarch signed the Treaty of Westphalia in 1648?",
            options=["Louis XIV", "Ferdinand III", "Philip IV", "Christina"],
            topic="European History",
            correct_index=1,
            explanation="Ferdinand III negotiated the Peace of Westphalia ending the Thirty Years War.",
            source_quote="Treaty of Westphalia signed in 1648",
        )
        self.assertFalse(generation.is_grounded_in_material(off_topic, SAMPLE_MATERIAL))

        fabricated_quote = _valid_item(
            source_quote="quantum entanglement teleportation protocol in superconducting qubits"
        )
        self.assertFalse(generation.is_grounded_in_material(fabricated_quote, SAMPLE_MATERIAL))

        keys = {}
        with (
            patch.object(generation, "_request", return_value=json.dumps([off_topic])),
            patch.object(generation, "_store", return_value=keys),
        ):
            with self.assertRaises(ValueError):
                generation.generate_quiz(SAMPLE_MATERIAL, "Intermediate", count=1)
        self.assertEqual(keys, {})

    def test_provider_failure_propagates_without_retry(self):
        with patch.object(generation, "_request", side_effect=RuntimeError("API timeout")) as req:
            with self.assertRaises(RuntimeError):
                generation.generate_quiz(SAMPLE_MATERIAL, "Beginner", count=1)
        self.assertEqual(req.call_count, 1)


if __name__ == "__main__":
    unittest.main()
