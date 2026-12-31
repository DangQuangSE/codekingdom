from training.data.answers import Answer
from training.models.sequences import cut, number_skills, to_batch


def answer(skill, is_correct):
    return Answer("q", skill, is_correct, 0.0)


LONG = [answer("a", True), answer("b", False), answer("a", True)]
SHORT = [answer("b", True)]


def test_each_step_sees_only_the_answer_before_it():
    batch = to_batch([LONG], number_skills([LONG]))
    assert batch.skills.tolist() == [[1, 2, 1]]
    assert batch.outcomes.tolist() == [[1, 0, 1]]
    # 0 là bước đầu, 4 là kỹ năng 1 làm đúng, 5 là kỹ năng 2 làm sai.
    assert batch.before.tolist() == [[0, 4, 5]]


def test_short_histories_are_filled_but_not_counted():
    batch = to_batch([LONG, SHORT], number_skills([LONG]))
    assert batch.is_real.tolist() == [[True, True, True], [True, False, False]]


def test_an_unknown_skill_gets_the_spare_number():
    batch = to_batch([[answer("new", True)]], number_skills([LONG]))
    assert batch.skills.tolist() == [[0]]


def test_long_histories_are_cut():
    assert [len(part) for part in cut([LONG, SHORT], 2)] == [2, 1, 1]
