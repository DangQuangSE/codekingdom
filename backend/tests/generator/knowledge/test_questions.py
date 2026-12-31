import numpy as np
import pytest
from generator.documents.chunks import Chunk
from generator.knowledge.candidates import Candidate
from generator.knowledge.constants import MAX_OPTION_LENGTH, MAX_PROMPT_LENGTH
from generator.knowledge.repeats import drop_repeats
from generator.knowledge.tasks import Task, plan_tasks, write_checked
from generator.knowledge.writing import WrittenQuestion
from generator.retrieval.index import SearchIndex
from generator.retrieval.topics import SkillTopics

from codekingdom.core.skills.enums import Skill, Topic
from codekingdom.services.content.question_records import QuestionRecord

CHUNK = Chunk("https://example.com/#where", "WHERE", "WHERE filters rows\nbefore they are grouped.")
TASK = Task(Skill.SQL_GROUP_BY, "WHERE and HAVING", CHUNK)
GOOD = WrittenQuestion(
    evidence="WHERE filters rows before they are grouped.",
    prompt="WHERE lọc dòng khi nào?",
    correct_answer="Trước khi gom nhóm",
    wrong_answers=["Sau khi gom nhóm", "Sau khi sắp xếp", "Không bao giờ"],
    explanation="WHERE chạy trước GROUP BY.",
    difficulty="EASY",
)


class FakeModel:
    def __init__(self, *drafts, answer="Trước khi gom nhóm"):
        self.drafts = list(drafts)
        self.answer = answer

    def ask(self, question, shape):
        if shape is WrittenQuestion:
            if not self.drafts:
                raise ValueError("hỏng")
            return self.drafts.pop(0)
        line = next(line for line in question.text.splitlines() if self.answer in line)
        return shape(steps="", number=int(line.split(".")[0]))


def changed(**changes):
    return GOOD.model_copy(update=changes)


def test_a_good_question_becomes_a_candidate():
    candidate = write_checked(TASK, FakeModel(GOOD))
    question = candidate.question
    assert question.key.startswith("sql-doc-")
    assert sorted(question.options) == sorted([GOOD.correct_answer, *GOOD.wrong_answers])
    assert (question.source, question.skill) == (CHUNK.source, TASK.skill)
    assert candidate.evidence == GOOD.evidence


@pytest.mark.parametrize(
    ("draft", "problem"),
    [
        (changed(evidence="HAVING filters groups after aggregation."), "trích dẫn"),
        (changed(evidence="WHERE"), "trích dẫn"),
        (changed(prompt="x" * (MAX_PROMPT_LENGTH + 1)), "quá dài"),
        (changed(wrong_answers=["a", "b", "x" * (MAX_OPTION_LENGTH + 1)]), "quá dài"),
        (changed(wrong_answers=["a", "b", "`TRƯỚC khi gom nhóm`."]), "trùng nhau"),
        (changed(wrong_answers=["a", "a", "b"]), "khuôn dạng"),
        (changed(prompt="Đúng hay sai?\nA. Đúng\nB. Sai"), "liệt kê"),
    ],
)
def test_a_bad_question_is_refused(draft, problem):
    assert problem in write_checked(TASK, FakeModel(draft, draft))


def test_a_question_the_llm_answers_differently_is_refused():
    assert "đáp án khác" in write_checked(TASK, FakeModel(GOOD, GOOD, answer="Sau khi gom nhóm"))


def test_a_second_attempt_is_made():
    bad = changed(evidence="HAVING filters groups after aggregation.")
    assert isinstance(write_checked(TASK, FakeModel(bad, GOOD)), Candidate)


class PromptEmbedder:
    """Hai câu có lời hỏi bắt đầu bằng cùng một chữ thì giống nhau."""

    def embed(self, texts):
        letters = sorted({text[0] for text in texts})
        return np.eye(len(letters))[[letters.index(text[0]) for text in texts]]


def candidate(prompt):
    question = QuestionRecord(
        key="sql-doc-a",
        skill="sql_join",
        kind="knowledge",
        difficulty="EASY",
        prompt=prompt,
        options=["1", "2", "3", "4"],
        correct_answer="1",
        explanation="Một.",
    )
    return Candidate(question=question, topic="join", evidence="Join.")


def test_repeated_questions_are_dropped():
    existing = [candidate("A cũ").question]
    candidates = [candidate("A mới"), candidate("B một"), candidate("B hai"), candidate("C")]
    kept = drop_repeats(candidates, existing, PromptEmbedder())
    assert [kept_one.question.prompt for kept_one in kept] == ["B một", "C"]


def test_the_same_passage_is_used_once_for_a_skill():
    class SameEmbedder:
        def embed(self, texts):
            return np.ones((len(texts), 1))

    index = SearchIndex([CHUNK], np.ones((1, 1)))
    asked = [SkillTopics(skill=Skill.SQL_GROUP_BY, topics=["WHERE and HAVING", "HAVING"])]
    assert list(plan_tasks(asked, {Topic.SQL: index}, SameEmbedder())) == [TASK]
