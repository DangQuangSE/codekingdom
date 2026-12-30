from collections.abc import Sequence
from dataclasses import dataclass

from codekingdom.core.skills.enums import Skill


@dataclass(frozen=True)
class SkillScore:
    skill: Skill
    correct: int
    total: int


def skill_to_review(scores: Sequence[SkillScore]) -> Skill | None:
    with_mistakes = [score for score in scores if score.correct < score.total]
    if not with_mistakes:
        return None
    # Cùng tỷ lệ đúng thì ưu tiên kỹ năng sai nhiều câu hơn.
    worst = min(
        with_mistakes, key=lambda score: (score.correct / score.total, score.correct - score.total)
    )
    return worst.skill
