from pydantic import BaseModel

from codekingdom.core.skills.constants import TOPIC_OF
from generator.documents.chunks import Chunk
from generator.knowledge.candidates import Candidate
from generator.knowledge.constants import (
    ANSWER_ATTEMPTS,
    ANSWER_REQUEST,
    ANSWER_TEMPERATURE,
    LANGUAGE,
    LISTED_OPTION,
    MAX_OPTION_LENGTH,
    MAX_PROMPT_LENGTH,
    MIN_EVIDENCE_LENGTH,
    NO_EVIDENCE,
    OPTIONS_IN_PROMPT,
    OTHER_ANSWER,
    REPEATED_OPTIONS,
    TOO_LONG,
)
from generator.llm.client import LanguageModel, Question


class _Answer(BaseModel):
    steps: str
    number: int


def find_problem(candidate: Candidate, chunk: Chunk, model: LanguageModel) -> str | None:
    options = candidate.question.options or []
    if len({_plain(option) for option in options}) < len(options):
        return REPEATED_OPTIONS
    if LISTED_OPTION.search(candidate.question.prompt):
        return OPTIONS_IN_PROMPT
    if len(candidate.question.prompt) > MAX_PROMPT_LENGTH:
        return TOO_LONG
    if any(len(option) > MAX_OPTION_LENGTH for option in options):
        return TOO_LONG
    if not _is_quoted(candidate.evidence, chunk.text):
        return NO_EVIDENCE
    if not _has_same_answer(candidate, chunk, model):
        return OTHER_ANSWER
    return None


def _is_quoted(evidence: str, text: str) -> bool:
    quote = _plain(evidence)
    return len(quote) >= MIN_EVIDENCE_LENGTH and quote in _plain(text)


def _has_same_answer(candidate: Candidate, chunk: Chunk, model: LanguageModel) -> bool:
    options = candidate.question.options or []
    text = ANSWER_REQUEST.format(
        language=LANGUAGE[TOPIC_OF[candidate.question.skill]],
        text=chunk.text,
        prompt=candidate.question.prompt,
        options="\n".join(f"{number}. {option}" for number, option in enumerate(options, 1)),
    )
    right = options.index(candidate.question.correct_answer) + 1
    return all(
        model.ask(Question(text, seed, ANSWER_TEMPERATURE), _Answer).number == right
        for seed in range(ANSWER_ATTEMPTS)
    )


def _plain(text: str) -> str:
    return " ".join(text.replace("`", "").split()).casefold().rstrip(".")
