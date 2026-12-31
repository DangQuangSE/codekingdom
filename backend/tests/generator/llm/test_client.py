from dataclasses import replace

import pytest
from generator.llm.client import LocalModel, Question
from pydantic import BaseModel, ValidationError

QUESTION = Question("1 + 1?", seed=7, temperature=0.5)


class Sum(BaseModel):
    total: int


def ask(server):
    return LocalModel(server.url, "some-model").ask(QUESTION, Sum)


def reply(content, done_reason="stop"):
    return 200, {"message": {"content": content}, "done_reason": done_reason}


def test_the_reply_has_the_asked_shape(server):
    server.reply = reply('{"total": 2}')
    assert ask(server) == Sum(total=2)
    [sent] = server.received
    assert sent["model"] == "some-model"
    assert sent["format"] == Sum.model_json_schema()
    assert sent["options"]["seed"] == 7
    assert sent["think"] is False


def test_only_a_thinking_model_may_write_a_long_reply(server):
    server.reply = reply('{"total": 2}')
    ask(server)
    LocalModel(server.url).ask(replace(QUESTION, can_think=True), Sum)
    short, long = (sent["options"]["num_predict"] for sent in server.received)
    assert short < long


def test_a_reply_of_another_shape_is_refused(server):
    server.reply = reply('{"total": "nhiều"}')
    with pytest.raises(ValidationError):
        ask(server)


def test_a_cut_reply_is_refused(server):
    server.reply = reply('{"total": 2}', done_reason="length")
    with pytest.raises(ValueError, match="cắt giữa chừng"):
        ask(server)


def test_a_server_error_is_shown(server):
    server.reply = (404, {"error": "model not found"})
    with pytest.raises(RuntimeError, match="model not found"):
        ask(server)


def test_a_stopped_server_is_explained():
    with pytest.raises(ConnectionError, match="Ollama"):
        LocalModel("http://127.0.0.1:1/api/chat").ask(QUESTION, Sum)
