"""Stable facade owned by project leader. Public service signatures unchanged."""
from backend.document import extract_text
from backend.generation import generate_summary, generate_quiz
from backend.feedback import evaluate_quiz

__all__ = ["extract_text", "generate_summary", "generate_quiz", "evaluate_quiz"]
