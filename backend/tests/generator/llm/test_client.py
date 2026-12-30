import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

import pytest
from generator.llm.client import LocalModel, Question
from pydantic import BaseModel, ValidationError

QUESTION = Question("1 + 1?", seed=7, temperature=0.5)


class Sum(BaseModel):
    total: int


@pytest.fixture
def server():
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = self.rfile.read(int(self.headers["Content-Length"]))
            self.server.received = json.loads(body)
            status, reply = self.server.reply
            self.send_response(status)
            self.end_headers()
            self.wfile.write(json.dumps(reply).encode())

        def log_message(self, *arguments):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()
    server.server_close()


def ask(server):
    return LocalModel(f"http://127.0.0.1:{server.server_port}/api/chat", "some-model").ask(
        QUESTION, Sum
    )


def reply(content, done_reason="stop"):
    return 200, {"message": {"content": content}, "done_reason": done_reason}


def test_the_reply_has_the_asked_shape(server):
    server.reply = reply('{"total": 2}')
    assert ask(server) == Sum(total=2)
    assert server.received["model"] == "some-model"
    assert server.received["format"] == Sum.model_json_schema()
    assert server.received["options"]["seed"] == 7
    assert server.received["think"] is False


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
