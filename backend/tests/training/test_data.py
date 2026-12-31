from random import Random

import pytest
from training.data.assistments import clean, read_assistments
from training.data.split import split_by_learner

ROW = {
    "order_id": "10",
    "user_id": "1",
    "problem_id": "100",
    "original": "1",
    "correct": "1",
    "answer_type": "algebra",
    "skill_id": "5",
}


def test_answers_are_in_time_order():
    histories = clean([ROW | {"order_id": "9", "problem_id": "b"}, ROW | {"order_id": "10"}])
    assert [answer.question for answer in histories["1"]] == ["b", "100"]


def test_order_is_numeric():
    histories = clean([ROW | {"order_id": "10"}, ROW | {"order_id": "9", "problem_id": "b"}])
    assert [answer.question for answer in histories["1"]] == ["b", "100"]


def test_repeated_rows_count_once():
    assert len(clean([ROW, ROW | {"skill_id": "6"}])["1"]) == 1


@pytest.mark.parametrize(
    "change", [{"original": "0"}, {"correct": "0.5"}, {"skill_id": ""}, {"skill_id": "NA"}]
)
def test_unusable_rows_are_dropped(change):
    assert clean([ROW | change]) == {}


def test_only_single_choice_questions_can_be_guessed():
    [typed] = clean([ROW])["1"]
    [choice] = clean([ROW | {"answer_type": "choose_1"}])["1"]
    assert (typed.guess, choice.guess) == (0.0, 0.25)


def test_a_file_without_the_needed_columns_is_refused(tmp_path):
    path = tmp_path / "answers.csv"
    path.write_text("user_id,correct\n1,1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="problem_id"):
        read_assistments(path)


def test_a_learner_is_never_in_both_sets(histories):
    split = split_by_learner(histories, 0.2, Random(1))
    train, test = ({id(history) for history in side} for side in (split.train, split.test))
    assert (len(train), len(test)) == (240, 60)
    assert train.isdisjoint(test)
    assert split == split_by_learner(histories, 0.2, Random(1))
