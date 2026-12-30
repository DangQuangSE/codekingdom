import csv
from collections import defaultdict
from collections.abc import Iterable, Mapping
from pathlib import Path

from codekingdom.oracle.elo import guess_chance
from training.data.answers import Answer, History
from training.data.constants import (
    ANSWER_TYPE,
    COLUMNS,
    EMPTY_SKILLS,
    ENCODING,
    IS_CORRECT,
    IS_MAIN_PROBLEM,
    LEARNER,
    MISSING_COLUMNS,
    ORDER,
    OUTCOMES,
    QUESTION,
    SINGLE_CHOICE,
    SKILL,
    TRUE,
)


def read_assistments(path: Path) -> dict[str, History]:
    with path.open(encoding=ENCODING, newline="") as file:
        reader = csv.DictReader(file)
        if missing := set(COLUMNS) - set(reader.fieldnames or ()):
            raise ValueError(MISSING_COLUMNS.format(names=", ".join(sorted(missing))))
        return clean(reader)


def clean(rows: Iterable[Mapping[str, str]]) -> dict[str, History]:
    # Một lượt gắn nhiều kỹ năng có thể bị lặp thành nhiều dòng, làm AUC cao giả.
    kept = {int(row[ORDER]): row for row in rows if _is_usable(row)}
    histories: dict[str, list[Answer]] = defaultdict(list)
    for order in sorted(kept):
        row = kept[order]
        histories[row[LEARNER]].append(
            Answer(
                question=row[QUESTION],
                skill=row[SKILL],
                is_correct=OUTCOMES[row[IS_CORRECT]],
                guess=guess_chance(row[ANSWER_TYPE] == SINGLE_CHOICE),
            )
        )
    return dict(histories)


def _is_usable(row: Mapping[str, str]) -> bool:
    # Câu gợi ý từng bước chỉ hiện sau khi làm sai câu chính, nên không tính là một lượt riêng.
    return (
        row[IS_MAIN_PROBLEM] == TRUE
        and row[IS_CORRECT] in OUTCOMES
        and row[SKILL] not in EMPTY_SKILLS
    )
