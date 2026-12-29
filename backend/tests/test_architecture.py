from pathlib import Path

SOURCE = Path(__file__).parents[1] / "src"
MAX_LINES = 300


def test_source_files_stay_small():
    """BE-15"""
    too_long = [
        path.name
        for path in SOURCE.rglob("*.py")
        if len(path.read_text(encoding="utf-8").splitlines()) > MAX_LINES
    ]
    assert too_long == []
