"""Chọn câu hỏi vừa sức. Nhận danh sách câu đã lọc sẵn từ database."""

import random
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

from codekingdom.core.skills.skills import Skill
from codekingdom.oracle.elo import Ratings, probability

# Đủ khó để học, đủ dễ để không nản.
TARGET_PROBABILITY = 0.7
WEAKEST_SKILL_SHARE = 0.5
# Các lượt ngẫu nhiên dùng để đánh giá model trên dữ liệu không bị lệch theo chính model đó.
RANDOM_SHARE = 0.1

REPEAT_GAP = timedelta(days=7)
SHORTEST_GAP = timedelta(minutes=1)
TEMPLATE_GAP = timedelta(days=1)


@dataclass(frozen=True)
class Candidate:
    question_id: UUID
    skill: Skill
    difficulty: float
    guess: float
    template_key: str | None = None
    last_asked_at: datetime | None = None


@dataclass(frozen=True)
class Choice:
    question_id: UUID
    probability: float
    is_random: bool


def choose_question(
    candidates: Sequence[Candidate],
    skills: Mapping[Skill, float],
    now: datetime,
    rng: random.Random,
) -> Choice:
    """`skills` là trình độ của người chơi ở mọi kỹ năng có trong `candidates`."""
    allowed = _without_repeated_templates(candidates, now)
    if rng.random() < RANDOM_SHARE:
        chosen = rng.choice(_not_recent(allowed, now))
        return Choice(chosen.question_id, _probability(chosen, skills), is_random=True)

    skill = _pick_skill(sorted({candidate.skill for candidate in allowed}), skills, rng)
    in_skill = [candidate for candidate in allowed if candidate.skill == skill]
    chosen = _closest_to_target(_not_recent(in_skill, now), skills, rng)
    return Choice(chosen.question_id, _probability(chosen, skills), is_random=False)


def choose_review(
    candidates: Sequence[Candidate], original: Candidate, skill: float, now: datetime
) -> Choice:
    """Câu cùng kỹ năng, chưa gặp gần đây, có độ khó gần nhất với câu đã trả lời sai."""
    in_skill = [candidate for candidate in candidates if candidate.skill == original.skill]
    allowed = _not_recent(_without_repeated_templates(in_skill, now) or [original], now)
    chosen = min(allowed, key=lambda candidate: abs(candidate.difficulty - original.difficulty))
    return Choice(
        chosen.question_id,
        probability(Ratings(skill, chosen.difficulty), chosen.guess),
        is_random=False,
    )


def _pick_skill(
    available: Sequence[Skill], skills: Mapping[Skill, float], rng: random.Random
) -> Skill:
    weakest = min(available, key=lambda skill: skills[skill])
    others = [skill for skill in available if skill != weakest]
    if not others or rng.random() < WEAKEST_SKILL_SHARE:
        return weakest
    return rng.choice(others)


def _closest_to_target(
    candidates: Sequence[Candidate], skills: Mapping[Skill, float], rng: random.Random
) -> Candidate:
    def distance(candidate: Candidate) -> float:
        # Làm tròn để các câu gần như bằng nhau được chọn ngẫu nhiên, không theo thứ tự ID.
        return round(abs(_probability(candidate, skills) - TARGET_PROBABILITY), 3)

    best = min(map(distance, candidates))
    return rng.choice([candidate for candidate in candidates if distance(candidate) == best])


def _probability(candidate: Candidate, skills: Mapping[Skill, float]) -> float:
    return probability(Ratings(skills[candidate.skill], candidate.difficulty), candidate.guess)


def _without_repeated_templates(
    candidates: Sequence[Candidate], now: datetime
) -> Sequence[Candidate]:
    """Bỏ mọi biến thể của mẫu câu đã gặp trong ngày, trừ khi không còn câu nào khác."""
    used = {c.template_key for c in candidates if _is_within(c, TEMPLATE_GAP, now)} - {None}
    return [c for c in candidates if c.template_key not in used] or candidates


def _not_recent(candidates: Sequence[Candidate], now: datetime) -> Sequence[Candidate]:
    """Các câu chưa gặp trong 7 ngày. Hết câu thì rút ngắn dần khoảng này cho tới khi có câu."""
    gap = REPEAT_GAP
    while gap > SHORTEST_GAP:
        fresh = [candidate for candidate in candidates if not _is_within(candidate, gap, now)]
        if fresh:
            return fresh
        gap /= 2
    return candidates


def _is_within(candidate: Candidate, gap: timedelta, now: datetime) -> bool:
    return candidate.last_asked_at is not None and now - candidate.last_asked_at < gap
