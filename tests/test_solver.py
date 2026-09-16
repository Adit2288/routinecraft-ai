from pathlib import Path

from src.constraints import sections_conflict
from src.solver import (
    generate_schedules,
    is_consistent,
    load_course_sections,
)


SECTIONS_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "sections.csv"
)


def make_section(
    section_id,
    class_days,
    class_start,
    class_end,
    exam_date,
    exam_start="09:00",
    exam_end="11:00",
):
    """Create section data for solver testing."""

    return {
        "section_id": section_id,
        "class_days": class_days,
        "class_start": class_start,
        "class_end": class_end,
        "exam_date": exam_date,
        "exam_start": exam_start,
        "exam_end": exam_end,
    }


def create_sample_course_sections():
    """Create two courses containing valid and conflicting sections."""

    return {
        "CSE101": [
            make_section(
                "CSE101-A",
                "Sun",
                "10:00",
                "11:00",
                "2026-12-01",
            ),
            make_section(
                "CSE101-B",
                "Mon",
                "10:00",
                "11:00",
                "2026-12-02",
            ),
        ],
        "MAT101": [
            make_section(
                "MAT101-A",
                "Sun",
                "10:30",
                "11:30",
                "2026-12-03",
            ),
            make_section(
                "MAT101-B",
                "Tue",
                "10:00",
                "11:00",
                "2026-12-04",
            ),
        ],
    }


def find_section(course_sections, course_code, section_id):
    """Find one section by its section ID."""

    return next(
        section
        for section in course_sections[course_code]
        if section["section_id"] == section_id
    )


def test_is_consistent_rejects_class_conflict():
    course_sections = create_sample_course_sections()
    current_schedule = {
        "CSE101": course_sections["CSE101"][0]
    }
    conflicting_section = course_sections["MAT101"][0]

    assert not is_consistent(
        conflicting_section,
        current_schedule,
    )


def test_generate_schedules_returns_valid_solutions():
    course_sections = create_sample_course_sections()
    solutions = generate_schedules(course_sections)

    # Four combinations are possible, but one has a conflict.
    assert len(solutions) == 3

    for schedule in solutions:
        assert set(schedule) == {"CSE101", "MAT101"}

        selected_sections = list(schedule.values())

        assert not sections_conflict(
            selected_sections[0],
            selected_sections[1],
        )


def test_course_without_sections_has_no_solution():
    course_sections = {
        "CSE101": [],
        "MAT101": [
            make_section(
                "MAT101-A",
                "Tue",
                "10:00",
                "11:00",
                "2026-12-04",
            )
        ],
    }

    assert generate_schedules(course_sections) == []


def test_empty_course_selection_has_no_solution():
    assert generate_schedules({}) == []


def test_max_solutions_limits_the_result():
    course_sections = create_sample_course_sections()

    solutions = generate_schedules(
        course_sections,
        max_solutions=2,
    )

    assert len(solutions) == 2


def test_load_course_sections_groups_csv_data():
    course_sections = load_course_sections(SECTIONS_FILE)

    assert set(course_sections) == {"AI", "OS", "DB"}
    assert len(course_sections["AI"]) == 2
    assert len(course_sections["OS"]) == 2
    assert len(course_sections["DB"]) == 2
    assert course_sections["AI"][0]["class_days"] == [
        "Sun",
        "Wed",
    ]


def test_csv_data_rejects_ai_a_and_os_a():
    course_sections = load_course_sections(SECTIONS_FILE)

    ai_a = find_section(course_sections, "AI", "AI-A")
    os_a = find_section(course_sections, "OS", "OS-A")

    selected_sections = {
        "AI": [ai_a],
        "OS": [os_a],
    }

    assert generate_schedules(selected_sections) == []


def test_csv_data_generates_valid_three_course_schedule():
    course_sections = load_course_sections(SECTIONS_FILE)

    ai_b = find_section(course_sections, "AI", "AI-B")
    os_b = find_section(course_sections, "OS", "OS-B")
    db_b = find_section(course_sections, "DB", "DB-B")

    selected_sections = {
        "AI": [ai_b],
        "OS": [os_b],
        "DB": [db_b],
    }

    solutions = generate_schedules(selected_sections)

    assert len(solutions) == 1

    section_ids = {
        section["section_id"]
        for section in solutions[0].values()
    }

    assert section_ids == {"AI-B", "OS-B", "DB-B"}