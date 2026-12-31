import pytest
from generator.sandbox.sql_order import (
    has_row_limit,
    is_ordered,
    is_single_statement,
    with_tie_breaks,
)


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("SELECT a FROM t ORDER BY a", True),
        ("SELECT a FROM t order\n  by a;", True),
        ("SELECT row_number() OVER (ORDER BY a) FROM t", False),
        ("SELECT a FROM (SELECT a FROM t ORDER BY a) s", False),
        ("SELECT 'ORDER BY a' FROM t -- ORDER BY a", False),
        ("SELECT ')' FROM t ORDER BY a", True),
    ],
)
def test_only_the_outer_order_counts(query, expected):
    assert is_ordered(query) is expected


def test_the_tie_break_goes_before_the_limit():
    ascending, descending = with_tie_breaks("SELECT a FROM t ORDER BY a LIMIT 2;")
    assert ascending == "SELECT a FROM t ORDER BY a , row_number() OVER () ASC LIMIT 2;"
    assert descending == "SELECT a FROM t ORDER BY a , row_number() OVER () DESC LIMIT 2;"


def test_limits_and_statements():
    assert has_row_limit("SELECT a FROM t LIMIT 1")
    assert not has_row_limit("SELECT a FROM (SELECT a FROM t LIMIT 1) s")
    assert is_single_statement("SELECT ';' FROM t; ")
    assert not is_single_statement("SELECT 1; SELECT 2")
