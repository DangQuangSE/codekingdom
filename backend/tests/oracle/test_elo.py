import pytest

from codekingdom.core.quiz.enums import Difficulty
from codekingdom.oracle.constants import STARTING_DIFFICULTY
from codekingdom.oracle.elo import Ratings, guess_chance, probability, starting_skill, update


def test_equal_ratings_mean_even_odds_plus_guessing():
    even = Ratings(1200, 1200)
    assert probability(even, guess_chance(has_options=False)) == 0.5
    assert probability(even, guess_chance(has_options=True)) == 0.625


def test_probability_never_drops_below_guessing():
    assert probability(Ratings(0, 4000), 0.25) == pytest.approx(0.25)


def test_harder_questions_are_less_likely_to_be_answered():
    chances = [probability(Ratings(1200, STARTING_DIFFICULTY[d]), 0.25) for d in Difficulty]
    assert chances == sorted(chances, reverse=True)


def test_update_follows_the_design_document():
    """P = 0,625 nên đúng thì cộng 32 * 0,375 = 12, sai thì trừ 32 * 0,625 = 20."""
    assert update(Ratings(1200, 1200), 0.25, is_correct=True) == Ratings(1212, 1194)
    assert update(Ratings(1200, 1200), 0.25, is_correct=False) == Ratings(1180, 1210)


def test_new_skill_starts_from_the_rest_of_its_topic():
    assert starting_skill([]) == 1200
    assert starting_skill([1300, 1400]) == 1350
