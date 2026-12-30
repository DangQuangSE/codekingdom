from dataclasses import dataclass
from typing import Protocol

from pydantic import BaseModel

from generator.llm.constants import (
    CHAT_URL,
    CONTEXT_TOKENS,
    FINISHED,
    MAX_SHORT_TOKENS,
    MAX_THINKING_TOKENS,
    MODEL,
    UNFINISHED_REPLY,
)
from generator.llm.server import post


@dataclass(frozen=True)
class Question:
    text: str
    seed: int
    temperature: float
    # Suy nghĩ trước khi trả lời: đúng hơn nhưng chậm hơn nhiều lần.
    can_think: bool = False


class LanguageModel(Protocol):
    def ask[Answer: BaseModel](self, question: Question, shape: type[Answer]) -> Answer: ...


class _Message(BaseModel):
    content: str


class _Reply(BaseModel):
    message: _Message
    done_reason: str


class LocalModel:
    def __init__(self, url: str = CHAT_URL, name: str = MODEL) -> None:
        self._url = url
        self._name = name

    def ask[Answer: BaseModel](self, question: Question, shape: type[Answer]) -> Answer:
        reply = _Reply.model_validate_json(self._post(question, shape))
        if reply.done_reason != FINISHED:
            raise ValueError(UNFINISHED_REPLY)
        return shape.model_validate_json(reply.message.content)

    def _post(self, question: Question, shape: type[BaseModel]) -> bytes:
        body = {
            "model": self._name,
            "messages": [{"role": "user", "content": question.text}],
            "stream": False,
            "think": question.can_think,
            "format": shape.model_json_schema(),
            "options": {
                "seed": question.seed,
                "temperature": question.temperature,
                "num_ctx": CONTEXT_TOKENS,
                "num_predict": MAX_THINKING_TOKENS if question.can_think else MAX_SHORT_TOKENS,
            },
        }
        return post(self._url, body)
