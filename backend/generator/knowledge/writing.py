import hashlib
from random import Random

from pydantic import BaseModel, Field

from codekingdom.core.quiz.enums import Difficulty, QuestionKind
from codekingdom.core.skills.constants import TOPIC_OF
from codekingdom.core.skills.enums import Skill
from codekingdom.services.content.question_records import QuestionRecord
from generator.documents.chunks import Chunk
from generator.knowledge.candidates import Candidate
from generator.knowledge.constants import (
    KEY_HASH_LENGTH,
    KEY_PREFIX,
    LANGUAGE,
    WRITE_REQUEST,
    WRITE_TEMPERATURE,
    WRONG_COUNT,
)
from generator.llm.client import LanguageModel, Question


class WrittenQuestion(BaseModel):
    evidence: str
    prompt: str
    correct_answer: str
    wrong_answers: list[str] = Field(min_length=WRONG_COUNT, max_length=WRONG_COUNT)
    explanation: str
    difficulty: Difficulty


def write_question(
    model: LanguageModel, skill: Skill, topic: str, chunk: Chunk, seed: int
) -> Candidate:
    text = WRITE_REQUEST.format(
        language=LANGUAGE[TOPIC_OF[skill]],
        topic=topic,
        title=chunk.title,
        text=chunk.text,
        wrong_count=WRONG_COUNT,
    )
    written = model.ask(Question(text, seed, WRITE_TEMPERATURE), WrittenQuestion)
    key_hash = hashlib.sha256(written.prompt.encode()).hexdigest()[:KEY_HASH_LENGTH]
    key = f"{KEY_PREFIX[TOPIC_OF[skill]]}-{key_hash}"
    options = [written.correct_answer, *written.wrong_answers]
    # LLM luôn viết đáp án trước, để nguyên thì người chơi đoán được vị trí.
    Random(key).shuffle(options)
    question = QuestionRecord(
        key=key,
        skill=skill,
        kind=QuestionKind.KNOWLEDGE,
        difficulty=written.difficulty,
        prompt=written.prompt,
        options=options,
        correct_answer=written.correct_answer,
        explanation=written.explanation,
        source=chunk.source,
    )
    return Candidate(question=question, topic=topic, evidence=written.evidence)
