"""Ghi hợp đồng API ra backend/openapi.json: python -m codekingdom.api.export_openapi"""

import json
from pathlib import Path

from codekingdom.api.app import app


def render() -> str:
    return json.dumps(app.openapi(), ensure_ascii=False, indent=2) + "\n"


if __name__ == "__main__":
    Path("openapi.json").write_text(render(), encoding="utf-8", newline="\n")
