from shared.contracts import Level, Question, Feedback
QUESTIONS: list[Question] = [
    {'id':'q1','prompt':'What is the main purpose of supervised learning?','options':['Learn from labeled examples','Compress files','Encrypt data','Render images'],'topic':'Supervised learning'},
    {'id':'q2','prompt':'Which data is used to measure generalization?','options':['Training data only','Held-out test data','Passwords','Source code only'],'topic':'Evaluation'},
]
KEY = {'q1':0,'q2':1}
def next_level(level: Level, score: float) -> Level:
    levels = ['Beginner','Intermediate','Advanced']
    i = levels.index(level)
    return levels[min(2,max(0,i+(1 if score >= 80 else -1 if score < 50 else 0)))]
def extract_text(pdf_bytes: bytes) -> str:
    if not pdf_bytes: raise ValueError('Empty file')
    return 'DEMO ONLY: supervised learning uses labeled examples; held-out data measures generalization.'
def generate_summary(text: str, level: Level) -> str:
    if not text.strip(): raise ValueError('No material')
    return f'DEMO ONLY ({level}): Supervised learning uses labeled examples. Evaluation uses held-out data.'
def generate_quiz(text: str, level: Level, count: int = 2) -> list[Question]:
    if not text.strip(): raise ValueError('No material')
    if not 1 <= count <= len(QUESTIONS): raise ValueError('Mock supports 1–2 questions')
    return [dict(q,options=list(q['options'])) for q in QUESTIONS[:count]]
def evaluate_quiz(quiz: list[Question], answers: dict[str,int], level: Level) -> Feedback:
    if not quiz or set(answers) != {q['id'] for q in quiz}: raise ValueError('Answer all questions')
    if any(not isinstance(answers[q['id']],int) or not 0 <= answers[q['id']] < len(q['options']) for q in quiz): raise ValueError('Invalid answer')
    details = [{'id':q['id'],'prompt':q['prompt'],'topic':q['topic'],'selected_index':answers[q['id']],'correct_index':KEY[q['id']],'is_correct':answers[q['id']]==KEY[q['id']],'explanation':'Labeled examples train a supervised model.' if q['id']=='q1' else 'Held-out data checks generalization.'} for q in quiz]
    correct = sum(d['is_correct'] for d in details)
    score = 100*correct/len(quiz)
    return {'score':score,'correct':correct,'total':len(quiz),'details':details,'recommendation':'Review incorrect topics and retry.' if correct<len(quiz) else 'Try a more challenging quiz.','next_level':next_level(level,score)}
