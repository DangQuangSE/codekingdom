import pytest

from codekingdom.core.quiz.questions import is_answer_correct


@pytest.mark.parametrize("answer", ["a\nNone", "a\nNone\n", "a  \r\nNone\t\n\n"])
def test_typed_answer_ignores_invisible_whitespace(answer):
    assert is_answer_correct(answer, "a\nNone", has_options=False)


@pytest.mark.parametrize("answer", ["", " a\nNone", "a None", "a\n\nNone", "A\nNone", "a\nNone."])
def test_typed_answer_must_match_what_is_visible(answer):
    assert not is_answer_correct(answer, "a\nNone", has_options=False)


def test_choice_must_match_exactly():
    assert is_answer_correct("[1]", "[1]", has_options=True)
    assert not is_answer_correct("[1] ", "[1]", has_options=True)
