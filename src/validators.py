import pandas as pd


def max_credits_for_cgpa(cgpa):
    """Return the maximum credits allowed for a CGPA."""

    if isinstance(cgpa, bool) or not isinstance(cgpa, (int, float)):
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
        or not isinstance(requested_credits, (int, float))
    ):
        raise TypeError("Requested credits must be a number")

    if requested_credits <= 0:
        return False

    return requested_credits <= max_credits_for_cgpa(cgpa)


def load_prerequisite_map(file_path="data/prerequisites.csv"):
    """Load prerequisite relationships from a CSV file."""

    data = pd.read_csv(file_path)
    required_columns = {"course_code", "prerequisite_code"}

    if not required_columns.issubset(data.columns):
        raise ValueError(
            "Prerequisite CSV must contain course_code and prerequisite_code"
        )

    prerequisite_map = {}

    for _, row in data.iterrows():
        course = str(row["course_code"]).strip().upper()
        prerequisite = str(row["prerequisite_code"]).strip().upper()

        prerequisite_map.setdefault(course, set()).add(prerequisite)

    return prerequisite_map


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


def find_missing_prerequisites(
    selected_courses,
    completed_courses,
    prerequisite_map,
):
    """Return the missing prerequisites for selected courses."""

    selected = _normalize_course_codes(selected_courses)
    completed = _normalize_course_codes(completed_courses)

    normalized_map = {
        str(course).strip().upper(): _normalize_course_codes(requirements)
        for course, requirements in prerequisite_map.items()
    }

    missing = {}

    for course in selected:
        required = normalized_map.get(course, set())
        missing_for_course = sorted(required - completed)

        if missing_for_course:
            missing[course] = missing_for_course

    return missing


def validate_prerequisites(
    selected_courses,
    completed_courses,
    prerequisite_map,
):
    """Return True when all prerequisites have been completed."""

    missing = find_missing_prerequisites(
        selected_courses,
        completed_courses,
        prerequisite_map,
    )

    return not missing