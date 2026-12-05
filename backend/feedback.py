"""Owner 4: grading, feedback and adaptation.

Public contract (unchanged, see shared/contracts.py):
    evaluate_quiz(quiz: list[Question], answers: dict[str, int], level: Level) -> Feedback

What this module does:
* validates that every question is answered exactly once with a valid option index;
* grades multiple-choice answers deterministically against the per-session answer keys
  (no LLM call, so grading is instant, free and reproducible);
* returns per-question feedback built from the grounded explanation produced at generation time;
  when generation also stored option_notes (one note per option), a wrong answer is explained
  with the note for the option the student actually chose plus the note for the correct option;
* identifies weak topics and writes a recommendation that names them;
* recommends the next level with the agreed rule: score >= 80 -> up one level,
  score < 50 -> down one level, otherwise unchanged; clamped at Beginner / Advanced.

Student answers are treated as data only: they are integer indices and are never sent to a model.
"""

from backend.llm_service import LEVELS
from backend.session import _store

PROMOTE_AT = 80.0      # score >= PROMOTE_AT  -> next level up
DEMOTE_BELOW = 50.0    # score <  DEMOTE_BELOW -> next level down


def next_level(level, score):
    """Agreed adaptation rule (same thresholds as shared.mock_data.next_level)."""
    if level not in LEVELS:
        raise ValueError(f"Level must be one of: {', '.join(LEVELS)}.")
    i = LEVELS.index(level)
    if score >= PROMOTE_AT:
        i += 1
    elif score < DEMOTE_BELOW:
        i -= 1
    return LEVELS[min(len(LEVELS) - 1, max(0, i))]


def _validate(quiz, answers, level):
    if level not in LEVELS:
        raise ValueError(f"Level must be one of: {', '.join(LEVELS)}.")
    if not isinstance(quiz, list) or not quiz:
        raise ValueError("Generate a quiz first.")
    if not isinstance(answers, dict):
        raise ValueError("Answers must map question IDs to option indices.")

    ids = []
    for q in quiz:
        if not isinstance(q, dict) or not isinstance(q.get("id"), str) or not isinstance(q.get("options"), list) or not q["options"]:
            raise ValueError("Invalid quiz; generate a new quiz.")
        ids.append(q["id"])
    if len(set(ids)) != len(ids):
        raise ValueError("Invalid quiz: duplicate question IDs; generate a new quiz.")

    missing = [i for i, qid in enumerate(ids, start=1) if qid not in answers]
    if missing:
        listed = ", ".join(str(n) for n in missing)
        raise ValueError(f"Answer all questions (missing: question {listed}).")
    if set(answers) - set(ids):
        raise ValueError("Answers contain unknown question IDs; generate a new quiz.")

    for n, q in enumerate(quiz, start=1):
        selected = answers[q["id"]]
        # type(...) is int rejects bool (True/False) as well as floats and strings.
        if type(selected) is not int or not 0 <= selected < len(q["options"]):
            raise ValueError(f"Invalid answer for question {n}.")


def _unpack_key(key, n_options):
    """Answer key stored by generation: (correct_index, explanation) or
    (correct_index, explanation, option_notes). option_notes[i] explains why options[i]
    is right or wrong; it is ignored unless it has one non-empty string per option."""
    if not isinstance(key, (tuple, list)) or len(key) not in (2, 3):
        raise ValueError("Invalid answer key; generate a new quiz.")
    correct, explanation = key[0], key[1]
    notes = key[2] if len(key) == 3 else None
    if type(correct) is not int or not 0 <= correct < n_options:
        raise ValueError("Invalid answer key; generate a new quiz.")
    if not (isinstance(notes, (list, tuple)) and len(notes) == n_options
            and all(isinstance(n, str) and n.strip() for n in notes)):
        notes = None
    return correct, (explanation or "").strip(), [n.strip() for n in notes] if notes else None


def _question_feedback(q, selected, correct, explanation, notes=None):
    options = q["options"]
    chosen = options[selected]
    right = options[correct]
    if selected == correct:
        return f"Correct: \"{chosen}\". {explanation}".strip()
    if notes:
        # Explain the option the student actually chose, then why the keyed option is right.
        return (f"Not quite. You chose \"{chosen}\": {notes[selected]} "
                f"The correct answer is \"{right}\": {notes[correct]}").strip()
    return f"Not quite. You chose \"{chosen}\"; the correct answer is \"{right}\". {explanation}".strip()


def _recommendation(score, weak_topics, level, new_level):
    if new_level != level:
        direction = "up" if LEVELS.index(new_level) > LEVELS.index(level) else "down"
        move = f"Recommended level: {new_level} (moved {direction} from {level})."
    else:
        move = f"Recommended level: stay at {level}."

    if not weak_topics:
        if score >= PROMOTE_AT and level == LEVELS[-1]:
            return f"Excellent work. You answered everything correctly at the highest level. {move}"
        return f"Great work, all answers correct. {move}"
    review = "Review: " + ", ".join(weak_topics) + "."
    if score < DEMOTE_BELOW:
        if level == LEVELS[0]:
            return f"{review} Re-read these parts of the material, then retry this level. {move}"
        return f"{review} Re-read these parts of the material and try an easier quiz. {move}"
    if score < PROMOTE_AT:
        return f"{review} You are close; revisit these topics, then retry. {move}"
    return f"{review} Strong result overall. {move}"


def evaluate_quiz(quiz, answers, level):
    """Grade an MCQ quiz, explain each answer and recommend the next level."""
    _validate(quiz, answers, level)
    keys = _store()

    details = []
    for q in quiz:
        if q["id"] not in keys:
            raise ValueError("Generate a new quiz first.")
        correct, explanation, notes = _unpack_key(keys[q["id"]], len(q["options"]))
        selected = answers[q["id"]]
        is_correct = selected == correct
        details.append({
            # Agreed detail keys (unchanged):
            "id": q["id"],
            "prompt": q.get("prompt", ""),
            "topic": q.get("topic", ""),
            "selected_index": selected,
            "correct_index": correct,
            "is_correct": is_correct,
            "explanation": explanation,
            # Additional keys (backward compatible; UI may ignore them):
            "selected_option": q["options"][selected],
            "correct_option": q["options"][correct],
            "selected_note": notes[selected] if notes else None,
            "correct_note": notes[correct] if notes else None,
            "feedback": _question_feedback(q, selected, correct, explanation, notes),
        })

    total = len(details)
    n_correct = sum(d["is_correct"] for d in details)
    score = round(100 * n_correct / total, 1)

    # Weak topics in quiz order, without duplicates; a topic counts as weak if any of its questions was wrong.
    weak = []
    for d in details:
        if not d["is_correct"] and d["topic"] and d["topic"] not in weak:
            weak.append(d["topic"])

    new_level = next_level(level, score)
    return {
        "score": score,
        "correct": n_correct,
        "total": total,
        "details": details,
        "recommendation": _recommendation(score, weak, level, new_level),
        "next_level": new_level,
    }
