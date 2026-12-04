"""
SAHTE (mock) tutor fonksiyonları.

Kişi 1-4'ün gerçek kodu hazır olana kadar evaluation script'ini bununla test ediyoruz.
Gerçek kod hazır olunca run_eval.py içinde sadece şu satırı değiştir:
    from mock_tutor import generate_quiz, grade_answer
yerine
    from tutor import generate_quiz, grade_answer   # (Kişi 1'in modülü)

ANLAŞMA (interface) – Kişi 1 ile bu formatta anlaşın:

generate_quiz(pdf_path: str, level: str) -> dict
    level: "easy" | "medium" | "hard"
    return {
        "questions": [
            {"question": str, "type": "mcq" | "short",
             "options": list[str] (mcq ise), "answer": str}
        ],
        "tokens": int,          # bu çağrıda kullanılan toplam token
    }

grade_answer(question: str, correct_answer: str, student_answer: str) -> dict
    return {"is_correct": bool, "feedback": str, "tokens": int}
"""
import random
import time


def generate_quiz(pdf_path: str, level: str) -> dict:
    time.sleep(0.05)  # gerçek API gecikmesini taklit eder
    return {
        "questions": [
            {
                "question": f"[MOCK] {level} question {i + 1} about {pdf_path}",
                "type": "mcq",
                "options": ["A", "B", "C", "D"],
                "answer": "A",
            }
            for i in range(5)
        ],
        "tokens": random.randint(800, 1500),
    }


def grade_answer(question: str, correct_answer: str, student_answer: str) -> dict:
    time.sleep(0.02)
    is_correct = student_answer.strip().lower() == correct_answer.strip().lower()
    return {
        "is_correct": is_correct,
        "feedback": "[MOCK] Correct!" if is_correct
        else f"[MOCK] Not quite. The correct answer is: {correct_answer}",
        "tokens": random.randint(150, 300),
    }
