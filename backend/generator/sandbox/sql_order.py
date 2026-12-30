from generator.sandbox.constants import SQL_HIDDEN_TEXT, SQL_ORDER_BY, SQL_ROW_LIMIT, SQL_TIE_BREAKS


def is_single_statement(query: str) -> bool:
    return ";" not in _top_level(query).rstrip("; \n")


def is_ordered(query: str) -> bool:
    return SQL_ORDER_BY.search(_top_level(query)) is not None


def has_row_limit(query: str) -> bool:
    return SQL_ROW_LIMIT.search(_top_level(query)) is not None


def with_tie_breaks(query: str) -> tuple[str, ...]:
    # Đảo thứ tự các dòng đồng hạng. ORDER BY đã duy nhất thì kết quả không đổi.
    text = _top_level(query)
    orders = list(SQL_ORDER_BY.finditer(text))
    limit = SQL_ROW_LIMIT.search(text, orders[-1].end())
    end = limit.start() if limit else len(text.rstrip("; \n"))
    return tuple(f"{query[:end]}{tie_break}{query[end:]}" for tie_break in SQL_TIE_BREAKS)


def _top_level(query: str) -> str:
    # Thay bằng khoảng trắng cùng độ dài để vị trí vẫn khớp với câu gốc.
    text = SQL_HIDDEN_TEXT.sub(lambda match: " " * len(match[0]), query)
    depth = 0
    kept = []
    for character in text:
        depth += character == "("
        kept.append(character if depth == 0 else " ")
        depth -= character == ")"
    return "".join(kept)
