"""Owner 4: grading, feedback and adaptation."""
from backend.llm_service import LEVELS
from backend.session import _store
from shared.mock_data import next_level

def evaluate_quiz(quiz, answers, level):
    if level not in LEVELS or not quiz or set(answers)!={q['id'] for q in quiz}: raise ValueError('Answer all questions')
    keys=_store(); details=[]
    for q in quiz:
        selected=answers[q['id']]
        if type(selected) is not int or not 0<=selected<len(q['options']): raise ValueError('Invalid answer')
        if q['id'] not in keys: raise ValueError('Generate a new quiz first')
        correct, explanation=keys[q['id']]
        details.append({'id':q['id'],'prompt':q['prompt'],'topic':q['topic'],'selected_index':selected,'correct_index':correct,'is_correct':selected==correct,'explanation':explanation})
    correct=sum(d['is_correct'] for d in details); score=100*correct/len(details)
    weak=sorted({d['topic'] for d in details if not d['is_correct']})
    return {'score':score,'correct':correct,'total':len(details),'details':details,'recommendation':('Review: '+', '.join(weak)+'. Then retry.') if weak else 'Great work. Try the recommended level.','next_level':next_level(level,score)}
