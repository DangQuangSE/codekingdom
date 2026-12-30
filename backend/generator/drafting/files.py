import json
from pathlib import Path

from codekingdom.core.skills.constants import TOPIC_OF
from generator.variants.templates import QuestionTemplate, Variant


def write_template(template: QuestionTemplate, folder: Path) -> Path:
    topic_folder = folder / TOPIC_OF[template.skill]
    topic_folder.mkdir(parents=True, exist_ok=True)
    path = topic_folder / f"{template.key.partition('-')[2]}.toml"
    path.write_text(_to_toml(template), encoding="utf-8", newline="\n")
    return path


def _to_toml(template: QuestionTemplate) -> str:
    lines = [
        f"key = {_text(template.key)}",
        f"skill = {_text(template.skill)}",
        f"difficulty = {_text(template.difficulty)}",
        f"prompt = {_text(template.prompt)}",
        f"code = {_code(template.code)}",
        f"explanation = {_text(template.explanation)}",
    ]
    if template.source is not None:
        lines.append(f"source = {_text(template.source)}")
    for variant in template.variants:
        lines += ["", *_variant_lines(variant)]
    return "\n".join(lines) + "\n"


def _variant_lines(variant: Variant) -> list[str]:
    values = ", ".join(f"{name} = {_text(value)}" for name, value in variant.values.items())
    lines = ["[[variants]]", f"values = {{ {values} }}"]
    if variant.distractors:
        lines.append(f"distractors = [{', '.join(map(_text, variant.distractors))}]")
    return lines


def _text(value: str | int) -> str:
    # Chuỗi JSON cũng là chuỗi TOML hợp lệ.
    return json.dumps(value, ensure_ascii=False)


def _code(code: str) -> str:
    if "'''" in code:
        return _text(code)
    stripped = code.strip("\n")
    return f"'''\n{stripped}\n'''"
