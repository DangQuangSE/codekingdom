import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from codekingdom.services.content.constants import CONTENT_FOLDER
from codekingdom.services.content.question_bank import read_content
from codekingdom.services.content.question_records import parse_questions
from generator.documents.constants import PAGE_FOLDER, PAGES
from generator.documents.pages import read_chunks
from generator.knowledge.candidates import Candidate, write_candidates
from generator.knowledge.constants import CANDIDATE_FILE, REJECTED_ROW, SAME_AS_OTHER, WRITTEN
from generator.knowledge.repeats import drop_repeats
from generator.knowledge.tasks import plan_tasks, write_checked
from generator.llm.client import LocalModel
from generator.llm.constants import PARALLEL_QUESTIONS
from generator.llm.embedding import LocalEmbedder
from generator.retrieval.constants import TOPIC_FILE
from generator.retrieval.index import build_index
from generator.retrieval.topics import read_topics


def main() -> int:
    embedder = LocalEmbedder()
    model = LocalModel()
    indexes = {
        topic: build_index(read_chunks(urls, PAGE_FOLDER), embedder)
        for topic, urls in PAGES.items()
    }
    tasks = list(plan_tasks(read_topics(TOPIC_FILE), indexes, embedder))
    with ThreadPoolExecutor(PARALLEL_QUESTIONS) as pool:
        results = list(pool.map(lambda task: write_checked(task, model), tasks))
    good = [result for result in results if isinstance(result, Candidate)]
    kept = drop_repeats(good, parse_questions(read_content(CONTENT_FOLDER)), embedder)
    write_candidates(kept, CANDIDATE_FILE)
    rejected = Counter(result for result in results if isinstance(result, str))
    rejected[SAME_AS_OTHER] = len(good) - len(kept)
    sys.stdout.write(WRITTEN.format(tried=len(tasks), kept=len(kept), path=CANDIDATE_FILE))
    for reason, count in rejected.most_common():
        sys.stdout.write(REJECTED_ROW.format(count=count, reason=reason))
    return 0


if __name__ == "__main__":
    sys.exit(main())
