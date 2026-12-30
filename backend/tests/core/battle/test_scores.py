from codekingdom.core.battle.scores import SkillScore, skill_to_review
from codekingdom.core.skills.enums import Skill

JOIN, NULL, TYPES = Skill.SQL_JOIN, Skill.SQL_NULL, Skill.PYTHON_TYPES


def test_the_lowest_success_rate_is_suggested():
    scores = [SkillScore(JOIN, 3, 4), SkillScore(NULL, 1, 3), SkillScore(TYPES, 2, 2)]
    assert skill_to_review(scores) is NULL


def test_equal_rates_prefer_more_mistakes():
    assert skill_to_review([SkillScore(JOIN, 0, 1), SkillScore(NULL, 0, 3)]) is NULL


def test_no_mistakes_means_nothing_to_review():
    assert skill_to_review([SkillScore(JOIN, 4, 4)]) is None
    assert skill_to_review([]) is None
