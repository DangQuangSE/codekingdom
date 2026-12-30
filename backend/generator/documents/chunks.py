from collections.abc import Iterator
from dataclasses import dataclass

from generator.documents.constants import MAX_CHUNK_LENGTH, MIN_CHUNK_LENGTH
from generator.documents.sections import Section, read_sections


@dataclass(frozen=True)
class Chunk:
    source: str
    title: str
    text: str


def chunk_page(url: str, html: str) -> list[Chunk]:
    return [
        Chunk(f"{url}#{section.anchor}", section.title, text)
        for section in read_sections(html)
        for text in _split(section)
        if len(text) >= MIN_CHUNK_LENGTH
    ]


def _split(section: Section) -> Iterator[str]:
    # Cắt giữa hai đoạn văn, để mỗi phần vẫn đọc được một mình.
    kept: list[str] = []
    length = 0
    for paragraph in section.paragraphs:
        if kept and length + len(paragraph) > MAX_CHUNK_LENGTH:
            yield "\n".join(kept)
            kept, length = [], 0
        kept.append(paragraph[:MAX_CHUNK_LENGTH])
        length += len(paragraph)
    if kept:
        yield "\n".join(kept)
