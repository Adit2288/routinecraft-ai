from src.constraints import sections_conflict
from src.solver import (
    apply_forward_checking,
    generate_schedules,
    is_consistent,
    select_unassigned_course,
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
    """Create valid and conflicting section combinations."""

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

    # Four combinations are possible,
    # but one combination contains a class conflict.
    assert len(solutions) == 3

    for schedule in solutions:
        assert set(schedule) == {
            "CSE101",
            "MAT101",
        }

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


def test_dynamic_mrv_selects_smallest_domain():
    domains = {
        "AI": [{}, {}],
        "OS": [{}],
        "DB": [{}, {}, {}],
    }

    selected_course = select_unassigned_course(
        domains,
        current_schedule={},
    )

    assert selected_course == "OS"


def test_dynamic_mrv_ignores_assigned_course():
    domains = {
        "AI": [{}, {}],
        "OS": [{}],
        "DB": [{}, {}, {}],
    }

    current_schedule = {
        "OS": {},
    }

    selected_course = select_unassigned_course(
        domains,
        current_schedule,
    )

    assert selected_course == "AI"


def test_forward_checking_removes_conflicting_sections():
    candidate = make_section(
        "AI-A",
        "Sun",
        "09:00",
        "10:00",
        "2026-12-01",
    )

    conflicting_section = make_section(
        "OS-A",
        "Sun",
        "09:30",
        "10:30",
        "2026-12-02",
    )

    compatible_section = make_section(
        "OS-B",
        "Tue",
        "09:00",
        "10:00",
        "2026-12-02",
    )

    domains = {
        "AI": [candidate],
        "OS": [
            conflicting_section,
            compatible_section,
        ],
    }

    current_schedule = {
        "AI": candidate,
    }

    reduced_domains = apply_forward_checking(
        candidate_section=candidate,
        current_course="AI",
        domains=domains,
        current_schedule=current_schedule,
    )

    assert reduced_domains is not None

    assert reduced_domains["OS"] == [
        compatible_section
    ]

    # Forward Checking must not modify
    # the original domain.
    assert domains["OS"] == [
        conflicting_section,
        compatible_section,
    ]


def test_forward_checking_detects_empty_domain():
    candidate = make_section(
        "AI-A",
        "Sun",
        "09:00",
        "10:00",
        "2026-12-01",
    )

    conflicting_section = make_section(
        "OS-A",
        "Sun",
        "09:30",
        "10:30",
        "2026-12-02",
    )

    domains = {
        "AI": [candidate],
        "OS": [conflicting_section],
    }

    current_schedule = {
        "AI": candidate,
    }

    reduced_domains = apply_forward_checking(
        candidate_section=candidate,
        current_course="AI",
        domains=domains,
        current_schedule=current_schedule,
    )

    assert reduced_domains is None