from generator.documents.chunks import chunk_page
from generator.documents.constants import MAX_CHUNK_LENGTH, MIN_CHUNK_LENGTH
from generator.documents.pages import read_chunks

URL = "https://example.com/3.13/page.html"


def page(*lengths):
    paragraphs = "".join(f"<p>{'x' * length}</p>" for length in lengths)
    return f'<section id="part"><h1>Part</h1>{paragraphs}</section>'


def test_a_chunk_links_to_its_section():
    [chunk] = chunk_page(URL, page(MIN_CHUNK_LENGTH))
    assert (chunk.source, chunk.title) == (f"{URL}#part", "Part")


def test_long_sections_are_cut_between_paragraphs():
    chunks = chunk_page(URL, page(1200, 700, 1200))
    assert [chunk.text.count("x") for chunk in chunks] == [1900, 1200]


def test_no_chunk_is_too_long_or_too_short():
    chunks = chunk_page(URL, page(MAX_CHUNK_LENGTH * 2, MIN_CHUNK_LENGTH - 1))
    assert [len(chunk.text) for chunk in chunks] == [MAX_CHUNK_LENGTH]


def test_a_page_is_downloaded_only_once(tmp_path):
    fetched = []

    def fetch(url):
        fetched.append(url)
        return page(MIN_CHUNK_LENGTH).encode()

    folder = tmp_path / "documents"
    first = read_chunks([URL], folder, fetch)
    assert read_chunks([URL], folder, fetch) == first
    assert fetched == [URL]
