import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from codekingdom.core.skills.constants import TOPIC_OF
from codekingdom.core.skills.enums import Topic
from generator.drafting.checked import check_variants
from generator.drafting.constants import DRAFT_FOLDER, GUESSED, NO_DRAFTS
from generator.drafting.files import write_template
from generator.drafting.guessed import add_guesses
from generator.llm.client import LanguageModel, LocalModel
from generator.llm.constants import PARALLEL_QUESTIONS
from generator.sandbox.python import PythonSandbox
from generator.sandbox.sql import SqlSandbox
from generator.variants.build import Sandbox
from generator.variants.templates import QuestionTemplate, read_templates


def guess_all(
    drafts: Sequence[QuestionTemplate],
    model: LanguageModel,
    sandboxes: Mapping[Topic, Sandbox],
    folder: Path,
) -> list[str]:
    def guess(draft: QuestionTemplate) -> list[str]:
        # Bỏ lựa chọn nhiễu cũ, vì người soạn có thể vừa sửa code của bản nháp.
        plain = [variant.model_copy(update={"distractors": []}) for variant in draft.variants]
        template = draft.model_copy(update={"variants": plain})
        report = check_variants(template, sandboxes[TOPIC_OF[draft.skill]])
        if report.problems:
            return report.problems
        guessed = add_guesses(template, report.good, model)
        write_template(guessed.template, folder)
        sys.stdout.write(
            GUESSED.format(
                key=draft.key,
                right_share=guessed.right_share,
                difficulty=guessed.template.difficulty,
            )
        )
        sys.stdout.flush()
        return []

    with ThreadPoolExecutor(PARALLEL_QUESTIONS) as pool:
        return [problem for problems in pool.map(guess, drafts) for problem in problems]


def main() -> int:
    drafts = read_templates(DRAFT_FOLDER)
    if not drafts:
        sys.stdout.write(NO_DRAFTS.format(folder=DRAFT_FOLDER))
        return 0
    with SqlSandbox() as sql:
        sandboxes: dict[Topic, Sandbox] = {Topic.PYTHON: PythonSandbox(), Topic.SQL: sql}
        problems = guess_all(drafts, LocalModel(), sandboxes, DRAFT_FOLDER)
    if problems:
        sys.stderr.write("\n".join(problems) + "\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
