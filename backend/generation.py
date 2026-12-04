"""Owner 3: summary and quiz generation."""
import json, uuid
from backend.llm_service import _request
from backend.session import _store

def generate_summary(text, level):
    return _request('Create a concise study summary in English with key concepts, adapted to the student level.',text,level)

def generate_quiz(text, level, count=2):
    if type(count) is not int or not 1 <= count <= 10: raise ValueError('Choose 1–10 questions')
    raw=_request(f'Return only a JSON array of exactly {count} questions. Each object must have prompt, options (four distinct strings), topic, correct_index (integer 0–3), explanation (grounded in material). Adapt difficulty to level.',text,level)
    if raw.startswith('```'):
        raw=raw.split('\n',1)[1].rsplit('```',1)[0].strip()
    items=json.loads(raw)
    if not isinstance(items,list) or len(items)!=count: raise ValueError('Unexpected quiz format; retry generation.')
    quiz=[]; keys={}
    for item in items:
        if not isinstance(item,dict): raise ValueError('Invalid question')
        opts=item.get('options'); idx=item.get('correct_index')
        if not isinstance(opts,list) or len(opts)!=4 or not all(isinstance(o,str) and o.strip() for o in opts) or len(set(o.strip().casefold() for o in opts))!=4 or type(idx) is not int or not 0<=idx<4 or not all(isinstance(item.get(k),str) and item[k].strip() for k in ('prompt','topic','explanation')): raise ValueError('Invalid quiz output; retry generation.')
        qid=uuid.uuid4().hex
        quiz.append({'id':qid,'prompt':item['prompt'],'options':opts,'topic':item['topic']})
        keys[qid]=(idx,item['explanation'])
    _store().update(keys)
    return quiz
