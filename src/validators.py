import pandas as pd


def max_credits_for_cgpa(cgpa):
    """Return the maximum credits allowed for a CGPA."""

    if isinstance(cgpa, bool) or not isinstance(
        cgpa,
        (int, float),
    ):
        raise TypeError("CGPA must be a number")

    if cgpa < 0 or cgpa > 4:
        raise ValueError("CGPA must be between 0 and 4")

    if cgpa < 3.00:
        return 9

    if cgpa < 3.50:
        return 14

    return 16


def validate_credit_request(cgpa, requested_credits):
    """Check whether the requested credits are allowed."""

    if (
        isinstance(requested_credits, bool)
        or not isinstance(
            requested_credits,
            (int, float),
        )
    ):
        raise TypeError(
            "Requested credits must be a number"
        )

    if requested_credits <= 0:
        return False

    return (
        requested_credits
        <= max_credits_for_cgpa(cgpa)
    )


def load_prerequisite_map(
    file_path="data/prerequisites.csv",
):
    """Load prerequisite relationships from CSV."""

    data = pd.read_csv(file_path)

    required_columns = {
        "course_code",
        "prerequisite_code",
    }

    if not required_columns.issubset(data.columns):
        raise ValueError(
            "Prerequisite CSV must contain "
            "course_code and prerequisite_code"
        )

    prerequisite_map = {}

    for _, row in data.iterrows():
        course = (
            str(row["course_code"])
            .strip()
            .upper()
        )

        prerequisite = (
            str(row["prerequisite_code"])
            .strip()
            .upper()
        )

        prerequisite_map.setdefault(
            course,
            set(),
        ).add(prerequisite)

    return prerequisite_map


def load_eligibility_rules(
    file_path="data/eligibility_rules.csv",
):
    """Load minimum completed-credit rules from CSV."""

    data = pd.read_csv(file_path)

    required_columns = {
        "course_code",
        "minimum_completed_credits",
    }

    if not required_columns.issubset(data.columns):
        raise ValueError(
            "Eligibility CSV must contain "
            "course_code and "
            "minimum_completed_credits"
        )

    eligibility_rules = {}

    for _, row in data.iterrows():
        course = (
            str(row["course_code"])
            .strip()
            .upper()
        )

        credit_value = pd.to_numeric(
            row["minimum_completed_credits"],
            errors="coerce",
        )

        if pd.isna(credit_value):
            raise ValueError(
                f"Invalid completed-credit rule "
                f"for {course}"
            )

        credit_number = float(credit_value)

        if (
            credit_number < 0
            or not credit_number.is_integer()
        ):
            raise ValueError(
                f"Invalid completed-credit rule "
                f"for {course}"
            )

        eligibility_rules[course] = int(
            credit_number
        )

    return eligibility_rules


def _normalize_course_codes(course_codes):
    """Convert course codes to a clean uppercase set."""

    if course_codes is None:
        return set()

    if isinstance(course_codes, str):
        course_codes = [course_codes]

    return {
        str(code).strip().upper()
        for code in course_codes
        if str(code).strip()
    }


def _validate_completed_credits(
    completed_credits,
):
    """Validate the student's completed credits."""

    if (
        isinstance(completed_credits, bool)
        or not isinstance(
            completed_credits,
            (int, float),
        )
    ):
        raise TypeError(
            "Completed credits must be a number"
        )

    if completed_credits < 0:
        raise ValueError(
            "Completed credits cannot be negative"
        )


def find_missing_prerequisites(
    selected_courses,
    completed_courses,
    prerequisite_map,
):
    """Return missing prerequisites for courses."""

    selected = _normalize_course_codes(
        selected_courses
    )

    completed = _normalize_course_codes(
        completed_courses
    )

    normalized_map = {
        str(course).strip().upper():
        _normalize_course_codes(requirements)
        for course, requirements
        in prerequisite_map.items()
    }

    missing = {}

    for course in selected:
        required = normalized_map.get(
            course,
            set(),
        )

        missing_for_course = sorted(
            required - completed
        )

        if missing_for_course:
            missing[course] = (
                missing_for_course
            )

    return missing


def validate_prerequisites(
    selected_courses,
    completed_courses,
    prerequisite_map,
):
    """Return True when prerequisites are complete."""

    missing = find_missing_prerequisites(
        selected_courses,
        completed_courses,
        prerequisite_map,
    )

    return not missing


def find_ineligible_courses(
    selected_courses,
    completed_credits,
    eligibility_rules,
):
    """Return courses blocked by completed credits."""

    _validate_completed_credits(
        completed_credits
    )

    selected = _normalize_course_codes(
        selected_courses
    )

    normalized_rules = {
        str(course).strip().upper(): int(
            minimum_credits
        )
        for course, minimum_credits
        in eligibility_rules.items()
    }

    ineligible = {}

    for course in sorted(selected):
        minimum_credits = normalized_rules.get(
            course
        )

        if (
            minimum_credits is not None
            and completed_credits
            < minimum_credits
        ):
            ineligible[course] = minimum_credits

    return ineligible


def validate_course_eligibility(
    selected_courses,
    completed_credits,
    eligibility_rules,
):
    """Check completed-credit eligibility rules."""

    ineligible = find_ineligible_courses(
        selected_courses,
        completed_credits,
        eligibility_rules,
    )

    return not ineligible