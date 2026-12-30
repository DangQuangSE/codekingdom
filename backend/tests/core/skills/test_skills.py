from codekingdom.core.skills.skills import STARTER_SKILLS, TOPIC_OF, Skill, Topic


def test_every_skill_has_a_topic():
    assert set(TOPIC_OF) == set(Skill)


def test_new_players_can_study_every_topic():
    assert {TOPIC_OF[skill] for skill in STARTER_SKILLS} == set(Topic)
