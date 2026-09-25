from src.scoring import schedule_signature
from src.service import generate_student_routines


def make_section(
    section_id,
    class_days,
    class_start,
    class_end,
    exam_date,
):
    """Create section data for service testing."""

    return {
        "section_id": section_id,
        "class_days": class_days,
        "class_start": class_start,
        "class_end": class_end,
        "exam_date": exam_date,
        "exam_start": "09:00",
        "exam_end": "11:00",
    }


def create_course_sections():
    """Create four valid routine combinations."""

    return {
        "AI": [
            make_section(
                "AI-A",
                ["Mon"],
                "09:00",
                "10:00",
                "2026-12-01",
            ),
            make_section(
                "AI-B",
                ["Tue"],
                "09:00",
                "10:00",
                "2026-12-01",
            ),
        ],
        "OS": [
            make_section(
                "OS-A",
                ["Mon"],
                "10:30",
                "11:30",
                "2026-12-02",
            ),
            make_section(
                "OS-B",
                ["Wed"],
                "09:00",
                "10:00",
                "2026-12-02",
            ),
        ],
    }


def test_service_returns_top_three_routines():
    request = {
        "selected_courses": ["AI", "OS"],
    }

    data = {
        "course_sections": create_course_sections(),
    }

    result = generate_student_routines(
        request,
        data,
        limit=3,
    )

    assert result["status"] == "success"
    assert len(result["routines"]) == 3
    assert result["errors"] == []
    assert result["metrics"]["candidate_count"] == 4
    assert result["metrics"]["returned_count"] == 3


def test_empty_course_selection_is_invalid():
    result = generate_student_routines(
        {"selected_courses": []},
        {"course_sections": create_course_sections()},
    )

    assert result["status"] == "invalid_request"
    assert result["routines"] == []
    assert result["errors"]


def test_missing_course_is_invalid():
    result = generate_student_routines(
        {"selected_courses": ["AI", "DB"]},
        {"course_sections": create_course_sections()},
    )

    assert result["status"] == "invalid_request"
    assert "DB" in result["errors"][0]


def test_course_without_sections_has_no_solution():
    data = {
        "course_sections": {
            "AI": [],
        }
    }

    result = generate_student_routines(
        {"selected_courses": ["AI"]},
        data,
    )

    assert result["status"] == "no_solution"
    assert result["routines"] == []
    assert result["warnings"]


def test_fully_conflicting_courses_have_no_solution():
    data = {
        "course_sections": {
            "AI": [
                make_section(
                    "AI-A",
                    ["Sun"],
                    "09:00",
                    "10:00",
                    "2026-12-01",
                )
            ],
            "OS": [
                make_section(
                    "OS-A",
                    ["Sun"],
                    "09:30",
                    "10:30",
                    "2026-12-02",
                )
            ],
        }
    }

    result = generate_student_routines(
        {"selected_courses": ["AI", "OS"]},
        data,
    )

    assert result["status"] == "no_solution"
    assert result["routines"] == []


def test_service_result_is_deterministic():
    request = {
        "selected_courses": ["AI", "OS"],
    }

    data = {
        "course_sections": create_course_sections(),
    }

    first_result = generate_student_routines(
        request,
        data,
        limit=3,
    )

    second_result = generate_student_routines(
        request,
        data,
        limit=3,
    )

    first_order = [
        schedule_signature(result["schedule"])
        for result in first_result["routines"]
    ]

    second_order = [
        schedule_signature(result["schedule"])
        for result in second_result["routines"]
    ]

    assert first_order == second_order