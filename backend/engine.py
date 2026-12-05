"""Stable facade owned by project leader. Public service signatures unchanged."""
from backend.document import extract_text
from backend.generation import generate_summary as _summary, generate_quiz as _quiz
from backend.feedback import evaluate_quiz
from backend.llm_service import reset_usage, total_usage
from contextvars import ContextVar

_usage = ContextVar("eduflow_service_usage", default=None)

class UsageView:
    def get(self, kind, default=None):
        return (_usage.get() or {}).get(kind, default)

USAGE = UsageView()

def _measure(kind, fn, *args):
    reset_usage()
    try:
        return fn(*args)
    finally:
        values = dict(_usage.get() or {})
        values[kind] = total_usage()
        _usage.set(values)

def generate_summary(text, level):
    return _measure("summary", _summary, text, level)

def generate_quiz(text, level, count=2):
    return _measure("quiz", _quiz, text, level, count)

__all__ = ["extract_text", "generate_summary", "generate_quiz", "evaluate_quiz"]
