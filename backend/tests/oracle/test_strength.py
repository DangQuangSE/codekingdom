import pytest

from codekingdom.oracle.strength import strength_of


@pytest.mark.parametrize(
    ("rating", "answered_count", "expected"),
    [
        (None, 0, "unknown"),
        (1500, 4, "unknown"),
        (1149, 5, "weak"),
        (1150, 5, "average"),
        (1299, 5, "average"),
        (1300, 5, "strong"),
    ],
)
def test_strength(rating, answered_count, expected):
    assert strength_of(rating, answered_count) == expected
