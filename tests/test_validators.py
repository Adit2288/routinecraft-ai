from pathlib import Path

import pytest

from src.validators import (
    find_ineligible_courses,
    find_missing_prerequisites,
    load_eligibility_rules,
    load_prerequisite_map,
    max_credits_for_cgpa,
    validate_course_eligibility,
    validate_credit_request,
    validate_prerequisites,
)


DATA_DIRECTORY = (
    Path(__file__).resolve().parents[1]
    / "data"
)

PREREQUISITE_FILE = (
    DATA_DIRECTORY
    / "prerequisites.csv"
)

ELIGIBILITY_FILE = (
    DATA_DIRECTORY
    / "eligibility_rules.csv"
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
    assert validate_credit_request(
        3.25,
        14,
    ) is True

    assert validate_credit_request(
        3.25,
        15,
    ) is False

    assert validate_credit_request(
        2.50,
        9,
    ) is True

    assert validate_credit_request(
        2.50,
        10,
    ) is False

    assert validate_credit_request(
        3.50,
        0,
    ) is False


def test_load_prerequisite_map():
    prerequisite_map = load_prerequisite_map(
        PREREQUISITE_FILE
    )

    assert prerequisite_map["CSE3811"] == {
        "MATH2205",
        "CSE2217",
    }

    assert prerequisite_map["CSE3411"] == {
        "CSE3521",
    }

    assert prerequisite_map["CSE2215"] == {
        "CSE1111",
    }


def test_find_missing_prerequisites():
    prerequisite_map = {
        "CSE3811": {
            "MATH2205",
            "CSE2217",
        },
        "CSE3411": {
            "CSE3521",
        },
        "CSE2215": {
            "CSE1111",
        },
    }

    missing = find_missing_prerequisites(
        selected_courses=[
            "CSE3811",
            "CSE3411",
        ],
        completed_courses=[
            "MATH2205",
            "CSE2217",
        ],
        prerequisite_map=prerequisite_map,
    )

    assert missing == {
        "CSE3411": [
            "CSE3521",
        ],
    }


def test_validate_prerequisites():
    prerequisite_map = {
        "CSE3811": {
            "MATH2205",
            "CSE2217",
        },
        "CSE3411": {
            "CSE3521",
        },
        "CSE2215": {
            "CSE1111",
        },
    }

    assert validate_prerequisites(
        selected_courses=[
            "CSE3811",
            "CSE3411",
            "CSE2215",
        ],
        completed_courses=[
            "MATH2205",
            "CSE2217",
            "CSE3521",
            "CSE1111",
        ],
        prerequisite_map=prerequisite_map,
    ) is True

    assert validate_prerequisites(
        selected_courses=[
            "CSE3811",
            "CSE3411",
            "CSE2215",
        ],
        completed_courses=[
            "MATH2205",
            "CSE2217",
            "CSE1111",
        ],
        prerequisite_map=prerequisite_map,
    ) is False


def test_load_eligibility_rules():
    eligibility_rules = load_eligibility_rules(
        ELIGIBILITY_FILE
    )

    assert eligibility_rules == {
        "CSE4000A": 85,
        "CSE4451": 70,
    }


def test_find_ineligible_courses():
    eligibility_rules = {
        "CSE4000A": 85,
        "CSE4451": 70,
    }

    ineligible = find_ineligible_courses(
        selected_courses=[
            "CSE4000A",
            "CSE4451",
            "CSE3811",
        ],
        completed_credits=75,
        eligibility_rules=eligibility_rules,
    )

    assert ineligible == {
        "CSE4000A": 85,
    }


def test_validate_course_eligibility():
    eligibility_rules = {
        "CSE4000A": 85,
        "CSE4451": 70,
    }

    assert validate_course_eligibility(
        selected_courses=[
            "CSE4451",
        ],
        completed_credits=70,
        eligibility_rules=eligibility_rules,
    ) is True

    assert validate_course_eligibility(
        selected_courses=[
            "CSE4451",
        ],
        completed_credits=69,
        eligibility_rules=eligibility_rules,
    ) is False

    assert validate_course_eligibility(
        selected_courses=[
            "CSE3811",
        ],
        completed_credits=0,
        eligibility_rules=eligibility_rules,
    ) is True


def test_invalid_completed_credits():
    eligibility_rules = {
        "CSE4000A": 85,
    }

    with pytest.raises(ValueError):
        find_ineligible_courses(
            selected_courses=[
                "CSE4000A",
            ],
            completed_credits=-1,
            eligibility_rules=eligibility_rules,
        )

    with pytest.raises(TypeError):
        find_ineligible_courses(
            selected_courses=[
                "CSE4000A",
            ],
            completed_credits="85",
            eligibility_rules=eligibility_rules,
        )