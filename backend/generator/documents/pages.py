from collections.abc import Callable, Sequence
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import urlopen

from generator.documents.chunks import Chunk, chunk_page
from generator.documents.constants import DOWNLOAD_LIMIT_SECONDS


def download(url: str) -> bytes:
    with urlopen(url, timeout=DOWNLOAD_LIMIT_SECONDS) as response:
        content: bytes = response.read()
        return content


def read_chunks(
    urls: Sequence[str], folder: Path, fetch: Callable[[str], bytes] = download
) -> list[Chunk]:
    return [chunk for url in urls for chunk in chunk_page(url, _page(url, folder, fetch).decode())]


def _page(url: str, folder: Path, fetch: Callable[[str], bytes]) -> bytes:
    path = folder / urlparse(url).path.strip("/").replace("/", "_")
    if path.exists():
        return path.read_bytes()
    content = fetch(url)
    folder.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return content
