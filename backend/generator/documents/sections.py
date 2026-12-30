from dataclasses import dataclass, field
from html.parser import HTMLParser

from generator.documents.constants import (
    BLOCK_TAGS,
    HEADING,
    HEADING_MARKS,
    SECTION_CLASS,
    SECTION_TAGS,
    SKIPPED_TAGS,
)


@dataclass(frozen=True)
class Section:
    anchor: str
    title: str
    paragraphs: list[str]


@dataclass
class _OpenSection:
    tag: str
    anchor: str = ""
    title: str = ""
    paragraphs: list[str] = field(default_factory=list)


def read_sections(html: str) -> list[Section]:
    parser = _SectionParser()
    parser.feed(html)
    parser.close()
    return parser.sections


class _SectionParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.sections: list[Section] = []
        self._open: list[_OpenSection] = []
        self._text: list[str] = []
        self._skipped = 0
        self._is_code = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {name: value or "" for name, value in attrs}
        if tag in SKIPPED_TAGS:
            self._skipped += 1
        if tag in BLOCK_TAGS or HEADING.fullmatch(tag):
            self._end_paragraph()
        if tag in SECTION_TAGS:
            self._open.append(_OpenSection(tag, _section_anchor(tag, attributes)))
        elif tag == "dt":
            self._start_definition(attributes.get("id", ""))
        self._is_code = self._is_code or tag == "pre"

    def handle_endtag(self, tag: str) -> None:
        if tag in SKIPPED_TAGS:
            self._skipped -= 1
        if HEADING.fullmatch(tag):
            self._end_heading()
        elif tag in BLOCK_TAGS:
            self._end_paragraph()
        if tag == "pre":
            self._is_code = False
        if tag in SECTION_TAGS and self._open:
            self._close_section()

    def handle_data(self, data: str) -> None:
        if not self._skipped:
            self._text.append(data)

    def _start_definition(self, anchor: str) -> None:
        # Tài liệu Python mô tả mỗi hàm trong một <dl>, đường dẫn nằm ở <dt> đầu tiên.
        if anchor and self._open and self._open[-1].tag == "dl" and not self._open[-1].anchor:
            self._open[-1].anchor = anchor
            self._open[-1].title = anchor

    def _end_heading(self) -> None:
        title = HEADING_MARKS.sub("", self._take_text()).strip()
        section = self._current()
        if section and not section.title:
            section.title = title

    def _end_paragraph(self) -> None:
        text = self._take_text()
        section = self._current()
        if text and section:
            section.paragraphs.append(text)

    def _close_section(self) -> None:
        closed = self._open.pop()
        if closed.anchor and closed.paragraphs:
            self.sections.append(Section(closed.anchor, closed.title, closed.paragraphs))

    def _current(self) -> _OpenSection | None:
        return next((section for section in reversed(self._open) if section.anchor), None)

    def _take_text(self) -> str:
        text = "".join(self._text)
        self._text.clear()
        return text.strip("\n") if self._is_code else " ".join(text.split())


def _section_anchor(tag: str, attributes: dict[str, str]) -> str:
    if tag == "section" or SECTION_CLASS.search(attributes.get("class", "")):
        return attributes.get("id", "")
    return ""
