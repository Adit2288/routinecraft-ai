from src.scoring import rank_schedules
from src.solver import generate_schedules


def normalize_selected_courses(selected_courses) -> list[str]:
    """Normalize selected course codes without duplicates."""

    if isinstance(selected_courses, str):
        selected_courses = [selected_courses]

    normalized_courses = []

    for course_code in selected_courses or []:
        clean_code = str(course_code).strip().upper()

        if (
            clean_code
            and clean_code not in normalized_courses
        ):
            normalized_courses.append(clean_code)

    return normalized_courses


def create_response(
    status: str,
    routines=None,
    errors=None,
    warnings=None,
    metrics=None,
) -> dict:
    """Create a consistent service response."""

    return {
        "status": status,
        "routines": routines or [],
        "errors": errors or [],
        "warnings": warnings or [],
        "metrics": metrics or {},
    }


def generate_student_routines(
    clean_request: dict,
    data: dict,
    limit: int = 3,
) -> dict:
    """
    Generate and rank routines for a validated student request.

    clean_request example:

    {
        "selected_courses": ["AI", "OS", "DB"]
    }

    data can be either:

    {
        "course_sections": {
            "AI": [...],
            "OS": [...],
            "DB": [...]
        }
    }

    or the course-section dictionary directly.
    """

    if not isinstance(clean_request, dict):
        return create_response(
            status="invalid_request",
            errors=["The cleaned request must be a dictionary."],
        )

    if not isinstance(data, dict):
        return create_response(
            status="invalid_request",
            errors=["The normalized data must be a dictionary."],
        )

    if (
        not isinstance(limit, int)
        or isinstance(limit, bool)
        or limit <= 0
    ):
        return create_response(
            status="invalid_request",
            errors=["The routine limit must be a positive integer."],
        )

    selected_courses = normalize_selected_courses(
        clean_request.get("selected_courses", [])
    )

    if not selected_courses:
        return create_response(
            status="invalid_request",
            errors=["Select at least one course."],
        )

    # Support both the final wrapped format and the
    # current direct course-section dictionary.
    course_sections = data.get("course_sections", data)

    if not isinstance(course_sections, dict):
        return create_response(
            status="invalid_request",
            errors=[
                "Course-section data must be a dictionary."
            ],
        )

    normalized_course_sections = {
        str(course_code).strip().upper(): sections
        for course_code, sections in course_sections.items()
    }

    missing_courses = [
        course_code
        for course_code in selected_courses
        if course_code not in normalized_course_sections
    ]

    if missing_courses:
        return create_response(
            status="invalid_request",
            errors=[
                "No section data was found for: "
                + ", ".join(missing_courses)
            ],
        )

    selected_course_sections = {
        course_code: normalized_course_sections[course_code]
        for course_code in selected_courses
    }

    courses_without_sections = [
        course_code
        for course_code, sections
        in selected_course_sections.items()
        if not sections
    ]

    if courses_without_sections:
        return create_response(
            status="no_solution",
            warnings=[
                "No available sections for: "
                + ", ".join(courses_without_sections)
            ],
            metrics={
                "selected_course_count": len(
                    selected_courses
                ),
                "candidate_count": 0,
                "returned_count": 0,
            },
        )

    try:
        candidate_schedules = generate_schedules(
            selected_course_sections
        )

        if not candidate_schedules:
            return create_response(
                status="no_solution",
                warnings=[
                    "No conflict-free routine was found."
                ],
                metrics={
                    "selected_course_count": len(
                        selected_courses
                    ),
                    "candidate_count": 0,
                    "returned_count": 0,
                },
            )

        ranked_routines = rank_schedules(
            candidate_schedules,
            limit=limit,
        )

    except (KeyError, TypeError, ValueError) as error:
        return create_response(
            status="data_error",
            errors=[
                f"Routine generation failed: {error}"
            ],
        )

    return create_response(
        status="success",
        routines=ranked_routines,
        metrics={
            "selected_course_count": len(selected_courses),
            "candidate_count": len(candidate_schedules),
            "returned_count": len(ranked_routines),
        },
    )