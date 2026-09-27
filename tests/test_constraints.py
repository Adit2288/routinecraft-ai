from src.constraints import (
    has_class_conflict,
    has_exam_conflict,
    sections_conflict,
    time_to_minutes,
    times_overlap,
)


def make_section(
    section_id,
    class_days,
    class_start,
    class_end,
    exam_date="2026-11-10",
    exam_start="09:00",
    exam_end="11:00",
):
    """Create section data for testing."""
    return {
        "section_id": section_id,
        "class_days": class_days,
        "class_start": class_start,
        "class_end": class_end,
        "exam_date": exam_date,
        "exam_start": exam_start,
        "exam_end": exam_end,
    }


def test_time_to_minutes():
    assert time_to_minutes("10:30") == 630


def test_time_ranges_overlap():
    assert times_overlap(
        "10:00",
        "11:20",
        "11:00",
        "12:20",
    )


def test_adjacent_times_do_not_overlap():
    assert not times_overlap(
        "10:00",
        "11:00",
        "11:00",
        "12:00",
    )


def test_class_conflict_on_same_day():
    section_a = make_section(
        "CSE381-A",
        "Sun,Tue",
        "10:00",
        "11:20",
    )

    section_b = make_section(
        "CSE382-B",
        "Sun,Wed",
        "11:00",
        "12:20",
    )

    assert has_class_conflict(section_a, section_b)


def test_no_class_conflict_on_different_days():
    section_a = make_section(
        "CSE381-A",
        "Sun,Tue",
        "10:00",
        "11:20",
    )

    section_b = make_section(
        "CSE382-B",
        "Mon,Wed",
        "10:00",
        "11:20",
    )

    assert not has_class_conflict(section_a, section_b)


def test_exam_conflict_on_same_date():
    section_a = make_section(
        "CSE381-A",
        "Sun",
        "10:00",
        "11:20",
        exam_date="2026-11-10",
        exam_start="09:00",
        exam_end="11:00",
    )

    section_b = make_section(
        "CSE382-B",
        "Tue",
        "12:00",
        "13:20",
        exam_date="2026-11-10",
        exam_start="10:30",
        exam_end="12:30",
    )

    assert has_exam_conflict(section_a, section_b)
    assert sections_conflict(section_a, section_b)


def test_no_exam_conflict_on_different_dates():
    section_a = make_section(
        "CSE381-A",
        "Sun",
        "10:00",
        "11:20",
        exam_date="2026-11-10",
    )

    section_b = make_section(
        "CSE382-B",
        "Tue",
        "12:00",
        "13:20",
        exam_date="2026-11-11",
    )

    assert not has_exam_conflict(section_a, section_b)


def test_sections_without_central_exams_do_not_conflict():
    section_a = make_section(
        "CSE3812-A",
        "Sun",
        "08:30",
        "10:00",
        exam_date="N/A",
        exam_start="N/A",
        exam_end="N/A",
    )

    section_b = make_section(
        "CSE4510-A",
        "Tue",
        "10:10",
        "11:40",
        exam_date="N/A",
        exam_start="N/A",
        exam_end="N/A",
    )

    assert not has_exam_conflict(section_a, section_b)


def test_pandas_nan_exam_values_do_not_create_conflict():
    section_without_exam = make_section(
        "CSE3812-A",
        "Sun",
        "08:30",
        "10:00",
        exam_date="nan",
        exam_start="nan",
        exam_end="nan",
    )

    section_with_exam = make_section(
        "CSE3811-A",
        "Tue",
        "10:10",
        "11:40",
        exam_date="Day 1",
        exam_start="09:00",
        exam_end="11:00",
    )

    assert not has_exam_conflict(
        section_without_exam,
        section_with_exam,
    )