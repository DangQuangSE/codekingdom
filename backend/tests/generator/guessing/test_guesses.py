import pytest
from generator.guessing.guesses import (
    GuessResult,
    guess_output,
    pick_distractors,
    suggest_difficulty,
)

from codekingdom.core.skills.enums import Topic


class FakeModel:
    def __init__(self, *outputs):
        self.outputs = outputs
        self.questions = []

    def ask(self, question, shape):
        self.questions.append(question)
        output = self.outputs[question.seed % len(self.outputs)]
        if output is None:
            raise ValueError("cắt giữa chừng")
        return shape(steps="", output=output)


def test_guesses_are_compared_with_the_real_output():
    result = guess_output(FakeModel("1 2", "1 3"), Topic.PYTHON, "print(1, 2)", "1 2")
    assert result.right_share == 0.5
    assert set(result.wrong) == {"1 3"}


@pytest.mark.parametrize("guess", ["a \nb\n", "a |\nb |", "a, b"])
def test_separators_do_not_make_a_guess_wrong(guess):
    result = guess_output(FakeModel(guess), Topic.SQL, "SELECT 1", "a\nb")
    assert result.right_share == 1


def test_a_broken_reply_counts_as_wrong_but_is_not_a_distractor():
    result = guess_output(FakeModel(None, "7"), Topic.PYTHON, "print(1)", "1")
    assert result.right_share == 0
    assert pick_distractors(result.wrong, "1", 3) == ["7"]


def test_each_guess_sees_the_code_and_has_its_own_seed():
    model = FakeModel("1")
    guess_output(model, Topic.PYTHON, "print(41 + 1)", "42")
    assert all("print(41 + 1)" in question.text for question in model.questions)
    assert len({question.seed for question in model.questions}) == len(model.questions)
    # Đáp án không được lộ cho LLM, nếu không thì tỷ lệ đoán đúng vô nghĩa.
    assert not any("42" in question.text for question in model.questions)


def test_the_most_common_wrong_guesses_become_distractors():
    wrong = ["a", "b", "b", "c", "c", "c", "d", "d"]
    assert pick_distractors(wrong, "x", 3) == ["c", "b", "d"]


def test_distractors_must_look_different():
    wrong = ["15, 25", "15 15", "15, 15", "'15' 25", "-15 25"]
    assert pick_distractors(wrong, "15 25", 3) == ["15 15", "-15 25"]


def test_columns_are_written_the_same_way_as_the_answer():
    result = guess_output(FakeModel("1|3\n2|4"), Topic.SQL, "SELECT 1", "1 | 2")
    assert set(result.wrong) == {"1 | 3\n2 | 4"}


def test_distractors_have_as_many_columns_as_the_answer():
    wrong = ["1", "1 | 2 | 3", "1 |", " | 2", "1 | 3", "1 | 3\n2 | 4"]
    assert pick_distractors(wrong, "1 | 2", 3) == ["1 | 3", "1 | 3\n2 | 4"]


@pytest.mark.parametrize(
    ("wrong_share", "difficulty"),
    [(0, "EASY"), (0.19, "EASY"), (0.2, "MEDIUM"), (0.6, "HARD"), (1, "HARD")],
)
def test_more_wrong_guesses_mean_a_harder_question(wrong_share, difficulty):
    assert suggest_difficulty(wrong_share) == difficulty


def test_right_share_counts_every_guess():
    assert GuessResult(3, ["a"]).right_share == 0.75
