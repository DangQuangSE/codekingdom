import pytest

from codekingdom.core.accounts.credentials import (
    Credentials,
    is_valid_password,
    is_valid_username,
    normalize_username,
)


@pytest.mark.parametrize("username", ["abc", "lord_of_code", "a" * 20, "123"])
def test_valid_usernames(username):
    assert is_valid_username(username)


@pytest.mark.parametrize("username", ["", "ab", "a" * 21, "có dấu", "a-b-c", "abc\n", "ABC"])
def test_invalid_usernames(username):
    assert not is_valid_username(username)


def test_username_ignores_case_and_outer_spaces():
    assert normalize_username("  An_2048 ") == "an_2048"


@pytest.mark.parametrize(("length", "expected"), [(7, False), (8, True), (128, True), (129, False)])
def test_password_length(length, expected):
    assert is_valid_password("x" * length) is expected


def test_printing_credentials_hides_the_password():
    assert "matkhau123" not in repr(Credentials("an", "matkhau123"))
