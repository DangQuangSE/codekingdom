from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from random import Random
from typing import Protocol

from codekingdom.core.quiz.enums import QuestionKind
from codekingdom.core.skills.constants import TOPIC_OF
from codekingdom.core.skills.enums import Topic
from codekingdom.services.content.question_records import QuestionRecord
from generator.sandbox.docker import RunResult
from generator.variants.constants import (
    ANSWER_AMONG_DISTRACTORS,
    DISTRACTOR_COUNT,
    NO_OUTPUT,
    PARALLEL_RUNS,
    PROBLEM,
    REPEATED_CODE,
    RUN_PROBLEMS,
)
from generator.variants.render import RenderedVariant, render
from generator.variants.templates import QuestionTemplate, Variant


class Sandbox(Protocol):
    def run(self, code: str) -> RunResult: ...


@dataclass(frozen=True)
class BuildReport:
    records: list[QuestionRecord]
    problems: list[str]


def build_variants(
    templates: Sequence[QuestionTemplate], sandboxes: Mapping[Topic, Sandbox]
) -> BuildReport:
    jobs = [
        (template, number, variant)
        for template in templates
        for number, variant in enumerate(template.variants, start=1)
    ]

    def build(job: tuple[QuestionTemplate, int, Variant]) -> QuestionRecord | str:
        template, number, variant = job
        try:
            return _build_one(template, variant, sandboxes[TOPIC_OF[template.skill]])
        except ValueError as error:
            return PROBLEM.format(key=template.key, number=number, reason=error)

    with ThreadPoolExecutor(PARALLEL_RUNS) as pool:
        results = list(pool.map(build, jobs))

    records: dict[str, QuestionRecord] = {}
    problems = []
    for (template, number, _), result in zip(jobs, results, strict=True):
        if isinstance(result, str):
            problems.append(result)
        elif result.key in records:
            problems.append(PROBLEM.format(key=template.key, number=number, reason=REPEATED_CODE))
        else:
            records[result.key] = result
    return BuildReport(list(records.values()), problems)


def _build_one(template: QuestionTemplate, variant: Variant, sandbox: Sandbox) -> QuestionRecord:
    rendered = render(template, variant)
    result = sandbox.run(rendered.code)
    if result.status in RUN_PROBLEMS:
        raise ValueError(RUN_PROBLEMS[result.status])
    if not result.output.strip():
        raise ValueError(NO_OUTPUT)
    return QuestionRecord(
        key=rendered.key,
        skill=template.skill,
        kind=QuestionKind.OUTPUT,
        difficulty=template.difficulty,
        prompt=template.prompt,
        code=rendered.code,
        options=_options(rendered, result.output, variant.distractors),
        correct_answer=result.output,
        explanation=rendered.explanation,
        template_key=template.key,
        source=template.source,
    )


def _options(
    rendered: RenderedVariant, answer: str, distractors: Sequence[str]
) -> list[str] | None:
    if answer in distractors:
        raise ValueError(ANSWER_AMONG_DISTRACTORS.format(answer=answer))
    different = list(dict.fromkeys(distractors))[:DISTRACTOR_COUNT]
    # Thiếu lựa chọn nhiễu thì thành câu tự gõ.
    if len(different) < DISTRACTOR_COUNT:
        return None
    options = [answer, *different]
    # Xáo trộn theo key để tạo lại file không làm đổi thứ tự.
    Random(rendered.key).shuffle(options)
    return options
