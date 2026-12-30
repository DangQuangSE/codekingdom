import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from codekingdom.core.skills.constants import TOPIC_OF
from codekingdom.core.skills.enums import Topic
from generator.drafting.constants import (
    DRAFT_FOLDER,
    DRAFTED,
    IDEA_FILE,
    NOTHING_LEFT,
    REFUSED,
)
from generator.drafting.drafts import DraftRefusedError, draft_template
from generator.drafting.files import write_template
from generator.drafting.ideas import Idea, read_ideas
from generator.llm.client import LanguageModel, LocalModel
from generator.llm.constants import PARALLEL_QUESTIONS
from generator.sandbox.python import PythonSandbox
from generator.sandbox.sql import SqlSandbox
from generator.variants.build import Sandbox
from generator.variants.constants import TEMPLATE_FOLDER
from generator.variants.templates import QuestionTemplate, read_templates


def draft_all(
    ideas: Sequence[Idea],
    examples: Mapping[Topic, QuestionTemplate],
    model: LanguageModel,
    sandboxes: Mapping[Topic, Sandbox],
    folder: Path,
) -> None:
    def draft(idea: Idea) -> str:
        topic = TOPIC_OF[idea.skill]
        try:
            drafted = draft_template(idea, examples[topic], model, sandboxes[topic])
        except DraftRefusedError as error:
            return REFUSED.format(key=idea.key, problems=error)
        # Ghi ngay từng mẫu, để dừng giữa chừng không mất các mẫu đã viết.
        write_template(drafted.template, folder)
        return DRAFTED.format(
            key=idea.key,
            variants=len(drafted.template.variants),
            right_share=drafted.right_share,
            difficulty=drafted.template.difficulty,
        )

    with ThreadPoolExecutor(PARALLEL_QUESTIONS) as pool:
        for line in pool.map(draft, ideas):
            sys.stdout.write(line)
            sys.stdout.flush()


def main() -> int:
    templates = read_templates(TEMPLATE_FOLDER)
    examples = {TOPIC_OF[template.skill]: template for template in reversed(templates)}
    written = {template.key for template in [*templates, *read_templates(DRAFT_FOLDER)]}
    ideas = [idea for idea in read_ideas(IDEA_FILE) if idea.key not in written]
    if not ideas:
        sys.stdout.write(NOTHING_LEFT)
        return 0
    with SqlSandbox() as sql:
        sandboxes: dict[Topic, Sandbox] = {Topic.PYTHON: PythonSandbox(), Topic.SQL: sql}
        draft_all(ideas, examples, LocalModel(), sandboxes, DRAFT_FOLDER)
    return 0


if __name__ == "__main__":
    sys.exit(main())
