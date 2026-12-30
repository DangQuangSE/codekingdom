import random
from collections import Counter
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest

from codekingdom.core.skills.enums import Skill
from codekingdom.oracle.elo import Ratings, probability, update
from codekingdom.oracle.selection import (
    Candidate,
    choose_boss_question,
    choose_question,
    choose_review,
)

NOW = datetime(2026, 1, 31, tzinfo=UTC)
TYPES, JOIN, NULL = Skill.PYTHON_TYPES, Skill.SQL_JOIN, Skill.SQL_NULL
EVEN = {TYPES: 1200.0, JOIN: 1200.0, NULL: 1200.0}


def candidate(number, days_ago=None, **fields):
    asked_at = None if days_ago is None else NOW - timedelta(days=days_ago)
    defaults = {"skill": TYPES, "difficulty": 1200.0, "guess": 0.25}
    return Candidate(UUID(int=number), last_asked_at=asked_at, **defaults | fields)


def choices(candidates, skills=EVEN, rounds=2000):
    rng = random.Random(1)
    return [choose_question(candidates, skills, NOW, rng) for _ in range(rounds)]


def picked(candidates, skills=EVEN):
    """Chỉ tính các lượt không ngẫu nhiên."""
    return Counter(c.question_id.int for c in choices(candidates, skills) if not c.is_random)


def test_picks_the_question_closest_to_seventy_percent():
    # P lần lượt là 0,82; 0,70; 0,625 và 0,43.
    difficulties = [1000, 1130, 1200, 1400]
    candidates = [candidate(n, difficulty=d) for n, d in enumerate(difficulties)]
    assert set(picked(candidates)) == {1}


def test_ties_are_broken_at_random():
    assert set(picked([candidate(1), candidate(2), candidate(3)])) == {1, 2, 3}


def test_half_of_the_questions_train_the_weakest_skill():
    candidates = [candidate(1), candidate(2, skill=JOIN), candidate(3, skill=NULL)]
    counts = picked(candidates, EVEN | {JOIN: 1000.0})
    total = counts.total()
    assert counts[2] / total == pytest.approx(0.5, abs=0.05)
    assert counts[1] / total == pytest.approx(0.25, abs=0.05)
    assert counts[3] / total == pytest.approx(0.25, abs=0.05)


def test_the_boss_aims_at_the_weakest_skill():
    candidates = [candidate(1), candidate(2, skill=JOIN), candidate(3, skill=NULL)]
    skills = EVEN | {JOIN: 1000.0}
    rng = random.Random(1)
    results = [choose_boss_question(candidates, skills, NOW, rng) for _ in range(2000)]
    counts = Counter(choice.question_id.int for choice in results)
    assert counts[2] / 2000 == pytest.approx(0.6, abs=0.04)
    assert counts[1] / 2000 == pytest.approx(0.2, abs=0.04)
    assert not any(choice.is_random for choice in results)


def test_one_in_ten_is_random_and_marked():
    candidates = [candidate(1, difficulty=1130), candidate(2, difficulty=3000)]
    results = choices(candidates)
    marked = [c for c in results if c.is_random]
    assert len(marked) / len(results) == pytest.approx(0.1, abs=0.03)
    assert {c.question_id.int for c in marked} == {1, 2}


def test_choice_reports_the_predicted_probability():
    [choice] = choices([candidate(1)], rounds=1)
    assert choice.probability == probability(Ratings(1200, 1200), 0.25)


def test_questions_seen_this_week_are_skipped():
    assert set(picked([candidate(1), candidate(2, 6), candidate(3, 7)])) == {1, 3}


def test_gap_shrinks_when_everything_was_seen():
    assert set(picked([candidate(1, 5), candidate(2, 1), candidate(3, 0)])) == {1}


def test_a_question_is_always_available():
    assert set(picked([candidate(1, 0)])) == {1}


def test_variants_of_a_template_seen_today_are_skipped():
    seen = candidate(1, 0.5, template_key="a")
    variant = candidate(2, template_key="a")
    assert set(picked([seen, variant, candidate(3, 3, template_key="b"), candidate(4, 3)])) == {
        3,
        4,
    }
    assert set(picked([seen, variant])) == {2}


def simulate(true_skill, seed, rounds=150):
    """Một người chơi giả có trình độ thật cố định, trả lời theo đúng xác suất của mình."""
    rng = random.Random(seed)
    levels = [900 + 10 * n for n in range(80)]
    candidates = [candidate(n, difficulty=float(level)) for n, level in enumerate(levels)]
    estimate, asked = 1200.0, []
    for _ in range(rounds):
        choice = choose_question(candidates, {TYPES: estimate}, NOW, rng)
        difficulty = candidates[choice.question_id.int].difficulty
        is_correct = rng.random() < probability(Ratings(true_skill, difficulty), 0.25)
        estimate = update(Ratings(estimate, difficulty), 0.25, is_correct).skill
        if not choice.is_random:
            asked.append((difficulty, is_correct))
    return asked[50:]


def test_players_of_different_levels_get_different_questions():
    for seed in range(5):
        weak, strong = simulate(1050, seed), simulate(1450, seed)
        average = [sum(d for d, _ in asked) / len(asked) for asked in (weak, strong)]
        assert average[1] - average[0] > 200


@pytest.mark.parametrize("true_skill", [1050, 1200, 1450])
def test_players_of_every_level_succeed_about_seventy_percent(true_skill):
    answers = [is_correct for seed in range(20) for _, is_correct in simulate(true_skill, seed)]
    assert sum(answers) / len(answers) == pytest.approx(0.7, abs=0.05)


def test_review_asks_a_similar_question_of_the_same_skill():
    original = candidate(1, 1, difficulty=1300)
    others = [
        candidate(2, difficulty=1000),
        candidate(3, difficulty=1320),
        candidate(4, skill=JOIN, difficulty=1300),
    ]
    assert choose_review([original, *others], original, 1200, NOW).question_id.int == 3


def test_review_falls_back_to_the_original_question():
    original = candidate(1, 1)
    assert choose_review([original], original, 1200, NOW).question_id.int == 1
    assert choose_review([], original, 1200, NOW).question_id.int == 1
