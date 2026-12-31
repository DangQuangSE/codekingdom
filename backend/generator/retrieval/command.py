import sys

from codekingdom.core.skills.constants import TOPIC_OF
from generator.documents.constants import PAGE_FOLDER, PAGES
from generator.documents.pages import read_chunks
from generator.llm.embedding import LocalEmbedder
from generator.retrieval.constants import RESULT, SHOWN_RESULTS, TOPIC_FILE
from generator.retrieval.index import build_index, search
from generator.retrieval.topics import read_topics


def main() -> int:
    embedder = LocalEmbedder()
    indexes = {
        topic: build_index(read_chunks(urls, PAGE_FOLDER), embedder)
        for topic, urls in PAGES.items()
    }
    asked = [(skills.skill, topic) for skills in read_topics(TOPIC_FILE) for topic in skills.topics]
    # Lấy đều khắp các kỹ năng thay vì chỉ xem kỹ năng đầu tiên.
    step = max(1, len(asked) // SHOWN_RESULTS)
    for skill, topic in asked[::step][:SHOWN_RESULTS]:
        [found] = search(indexes[TOPIC_OF[skill]], topic, 1, embedder)
        sys.stdout.write(
            RESULT.format(
                score=found.score,
                skill=skill,
                topic=topic,
                title=found.chunk.title,
                source=found.chunk.source,
            )
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
