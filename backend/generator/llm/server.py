import json
from collections.abc import Mapping
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from generator.llm.constants import NOT_RUNNING, REPLY_LIMIT_SECONDS


def post(url: str, body: Mapping[str, object]) -> bytes:
    request = Request(url, json.dumps(body).encode(), {"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=REPLY_LIMIT_SECONDS) as response:
            content: bytes = response.read()
            return content
    except HTTPError as error:
        raise RuntimeError(error.read().decode()) from error
    except URLError as error:
        raise ConnectionError(NOT_RUNNING.format(url=url)) from error
