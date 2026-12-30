from datetime import UTC, datetime, timedelta

from codekingdom.core.quiz.reviews import ReviewPlan, first_plan, next_plan

NOW = datetime(2026, 1, 1, tzinfo=UTC)


def test_reviews_are_spaced_one_three_and_seven_days_apart():
    assert first_plan(NOW) == ReviewPlan(0, NOW + timedelta(days=1))
    assert next_plan(0, True, NOW) == ReviewPlan(1, NOW + timedelta(days=3))
    assert next_plan(1, True, NOW) == ReviewPlan(2, NOW + timedelta(days=7))


def test_third_right_answer_patches_the_bug():
    assert next_plan(2, True, NOW) == ReviewPlan(3, None)


def test_a_mistake_starts_the_schedule_again():
    assert next_plan(2, False, NOW) == first_plan(NOW)
