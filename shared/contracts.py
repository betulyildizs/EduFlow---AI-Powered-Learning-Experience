from typing import Literal, TypedDict
Level = Literal['Beginner','Intermediate','Advanced']
class Question(TypedDict):
    id: str
    prompt: str
    options: list[str]
    topic: str
class Feedback(TypedDict):
    score: float
    correct: int
    total: int
    details: list[dict]
    recommendation: str
    next_level: Level
