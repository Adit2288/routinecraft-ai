from pathlib import Path

import pytest

from src.validators import (
    find_missing_prerequisites,
    load_prerequisite_map,
    max_credits_for_cgpa,
    validate_credit_request,
    validate_prerequisites,
)


PREREQUISITE_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "prerequisites.csv"
)


def test_max_credits_below_3():
    assert max_credits_for_cgpa(1.50) == 9
    assert max_credits_for_cgpa(2.00) == 9
    assert max_credits_for_cgpa(2.99) == 9


def test_max_credits_from_3_to_below_3_5():
    assert max_credits_for_cgpa(3.00) == 14
    assert max_credits_for_cgpa(3.49) == 14


def test_max_credits_3_5_and_above():
    assert max_credits_for_cgpa(3.50) == 16
    assert max_credits_for_cgpa(4.00) == 16


def test_invalid_cgpa_raises_error():
    with pytest.raises(ValueError):
        max_credits_for_cgpa(-0.01)

    with pytest.raises(ValueError):
        max_credits_for_cgpa(4.01)


def test_credit_request_validation():
    assert validate_credit_request(3.25, 14) is True
    assert validate_credit_request(3.25, 15) is False
    assert validate_credit_request(2.50, 9) is True
    assert validate_credit_request(2.50, 10) is False
    assert validate_credit_request(3.50, 0) is False


def test_load_prerequisite_map():
    prerequisite_map = load_prerequisite_map(PREREQUISITE_FILE)

    assert prerequisite_map["AI"] == {"DSA"}
    assert prerequisite_map["OS"] == {"COA"}
    assert prerequisite_map["DB"] == {"OOP"}


def test_find_missing_prerequisites():
    prerequisite_map = {
        "AI": {"DSA"},
        "OS": {"COA"},
        "DB": {"OOP"},
    }

    missing = find_missing_prerequisites(
        selected_courses=["AI", "DB"],
        completed_courses=["DSA"],
        prerequisite_map=prerequisite_map,
    )

    assert missing == {"DB": ["OOP"]}


def test_validate_prerequisites():
    prerequisite_map = {
        "AI": {"DSA"},
        "OS": {"COA"},
        "DB": {"OOP"},
    }

    assert validate_prerequisites(
        ["AI", "OS", "DB"],
        ["DSA", "COA", "OOP"],
        prerequisite_map,
    ) is True

    assert validate_prerequisites(
        ["AI", "OS", "DB"],
        ["DSA", "COA"],
        prerequisite_map,
    ) is False