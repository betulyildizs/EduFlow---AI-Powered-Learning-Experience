import os
from dotenv import load_dotenv
load_dotenv()
MODE = os.getenv('EDUFLOW_MODE','mock').lower()
if MODE == 'real':
    from backend.engine import extract_text, generate_summary, generate_quiz, evaluate_quiz, USAGE
elif MODE == 'mock':
    from shared.mock_data import extract_text, generate_summary, generate_quiz, evaluate_quiz
else:
    raise ValueError('EDUFLOW_MODE must be mock or real')
