import random
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

from codekingdom.core.skills.enums import Skill
from codekingdom.oracle.constants import (
    BOSS_WEAKEST_SKILL_SHARE,
    PROBABILITY_DECIMALS,
    RANDOM_SHARE,
    REPEAT_GAP,
    SHORTEST_GAP,
    TARGET_PROBABILITY,
    TEMPLATE_GAP,
    WEAKEST_SKILL_SHARE,
)
from codekingdom.oracle.elo import Ratings, probability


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
    allowed = _without_repeated_templates(candidates, now)
    if rng.random() < RANDOM_SHARE:
        chosen = rng.choice(_not_recent(allowed, now))
        return Choice(chosen.question_id, _probability(chosen, skills), is_random=True)

    skill = _pick_skill(allowed, skills, WEAKEST_SKILL_SHARE, rng)
    return _choose_in_skill(allowed, skill, skills, now, rng)


def choose_boss_question(
    candidates: Sequence[Candidate],
    skills: Mapping[Skill, float],
    now: datetime,
    rng: random.Random,
) -> Choice:
    allowed = _without_repeated_templates(candidates, now)
    skill = _pick_skill(allowed, skills, BOSS_WEAKEST_SKILL_SHARE, rng)
    return _choose_in_skill(allowed, skill, skills, now, rng)


def choose_review(
    candidates: Sequence[Candidate], original: Candidate, skill: float, now: datetime
) -> Choice:
    in_skill = [candidate for candidate in candidates if candidate.skill == original.skill]
    allowed = _not_recent(_without_repeated_templates(in_skill, now) or [original], now)
    chosen = min(allowed, key=lambda candidate: abs(candidate.difficulty - original.difficulty))
    return Choice(
        chosen.question_id,
        probability(Ratings(skill, chosen.difficulty), chosen.guess),
        is_random=False,
    )


def _choose_in_skill(
    allowed: Sequence[Candidate],
    skill: Skill,
    skills: Mapping[Skill, float],
    now: datetime,
    rng: random.Random,
) -> Choice:
    in_skill = [candidate for candidate in allowed if candidate.skill == skill]
    chosen = _closest_to_target(_not_recent(in_skill, now), skills, rng)
    return Choice(chosen.question_id, _probability(chosen, skills), is_random=False)


def _pick_skill(
    allowed: Sequence[Candidate],
    skills: Mapping[Skill, float],
    weakest_share: float,
    rng: random.Random,
) -> Skill:
    available = sorted({candidate.skill for candidate in allowed})
    weakest = min(available, key=lambda skill: skills[skill])
    others = [skill for skill in available if skill != weakest]
    if not others or rng.random() < weakest_share:
        return weakest
    return rng.choice(others)


def _closest_to_target(
    candidates: Sequence[Candidate], skills: Mapping[Skill, float], rng: random.Random
) -> Candidate:
    def distance(candidate: Candidate) -> float:
        # Làm tròn để các câu gần như bằng nhau được chọn ngẫu nhiên, không theo thứ tự ID.
        return round(
            abs(_probability(candidate, skills) - TARGET_PROBABILITY), PROBABILITY_DECIMALS
        )

    best = min(map(distance, candidates))
    return rng.choice([candidate for candidate in candidates if distance(candidate) == best])


def _probability(candidate: Candidate, skills: Mapping[Skill, float]) -> float:
    return probability(Ratings(skills[candidate.skill], candidate.difficulty), candidate.guess)


def _without_repeated_templates(
    candidates: Sequence[Candidate], now: datetime
) -> Sequence[Candidate]:
    used = {c.template_key for c in candidates if _is_within(c, TEMPLATE_GAP, now)} - {None}
    return [c for c in candidates if c.template_key not in used] or candidates


def _not_recent(candidates: Sequence[Candidate], now: datetime) -> Sequence[Candidate]:
    gap = REPEAT_GAP
    while gap > SHORTEST_GAP:
        fresh = [candidate for candidate in candidates if not _is_within(candidate, gap, now)]
        if fresh:
            return fresh
        gap /= 2
    return candidates


def _is_within(candidate: Candidate, gap: timedelta, now: datetime) -> bool:
    return candidate.last_asked_at is not None and now - candidate.last_asked_at < gap
