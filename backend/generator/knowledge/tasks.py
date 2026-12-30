from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass

from codekingdom.core.skills.constants import TOPIC_OF
from codekingdom.core.skills.enums import Skill, Topic
from generator.documents.chunks import Chunk
from generator.knowledge.candidates import Candidate
from generator.knowledge.checks import find_problem
from generator.knowledge.constants import BAD_REPLY, CHUNKS_PER_TOPIC, WRITE_ATTEMPTS
from generator.knowledge.writing import write_question
from generator.llm.client import LanguageModel
from generator.llm.embedding import Embedder
from generator.retrieval.index import SearchIndex, search
from generator.retrieval.topics import SkillTopics


@dataclass(frozen=True)
class Task:
    skill: Skill
    topic: str
    chunk: Chunk


def plan_tasks(
    asked: Sequence[SkillTopics], indexes: Mapping[Topic, SearchIndex], embedder: Embedder
) -> Iterator[Task]:
    for skills in asked:
        seen: set[Chunk] = set()
        for topic in skills.topics:
            index = indexes[TOPIC_OF[skills.skill]]
            for found in search(index, topic, CHUNKS_PER_TOPIC, embedder):
                # Hai chủ đề gần nhau dễ tìm ra cùng một đoạn, rồi sinh ra cùng một câu.
                if found.chunk not in seen:
                    seen.add(found.chunk)
                    yield Task(skills.skill, topic, found.chunk)


def write_checked(task: Task, model: LanguageModel) -> Candidate | str:
    problem = BAD_REPLY
    for seed in range(WRITE_ATTEMPTS):
        try:
            candidate = write_question(model, task.skill, task.topic, task.chunk, seed)
            found = find_problem(candidate, task.chunk, model)
        except ValueError:
            continue
        if found is None:
            return candidate
        problem = found
    return problem
