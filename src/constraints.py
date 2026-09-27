MISSING_EXAM_VALUES = {
    "",
    "N/A",
    "NA",
    "NONE",
    "NAN",
}


def time_to_minutes(time_text: str) -> int:
    """Convert a time such as 10:30 into total minutes."""
    hours, minutes = map(int, time_text.split(":"))
    return hours * 60 + minutes


def times_overlap(
    start_a: str,
    end_a: str,
    start_b: str,
    end_b: str,
) -> bool:
    """Check whether two time ranges overlap."""
    return (
        time_to_minutes(start_a) < time_to_minutes(end_b)
        and time_to_minutes(start_b) < time_to_minutes(end_a)
    )


def normalize_days(days) -> set:
    """Convert comma-separated days or a list of days into a set."""
    if isinstance(days, str):
        return {
            day.strip()
            for day in days.split(",")
            if day.strip()
        }

    return {
        str(day).strip()
        for day in days
        if str(day).strip()
    }


def exam_value_is_missing(value) -> bool:
    """Check whether an examination value is missing."""
    return str(value).strip().upper() in MISSING_EXAM_VALUES


def has_class_conflict(section_a: dict, section_b: dict) -> bool:
    """Check whether two sections have a class-time conflict."""
    days_a = normalize_days(section_a["class_days"])
    days_b = normalize_days(section_b["class_days"])

    common_days = days_a.intersection(days_b)

    if not common_days:
        return False

    return times_overlap(
        section_a["class_start"],
        section_a["class_end"],
        section_b["class_start"],
        section_b["class_end"],
    )


def has_exam_conflict(section_a: dict, section_b: dict) -> bool:
    """Check whether two sections have an examination conflict."""
    exam_date_a = section_a.get("exam_date", "")
    exam_date_b = section_b.get("exam_date", "")
    exam_start_a = section_a.get("exam_start", "")
    exam_start_b = section_b.get("exam_start", "")
    exam_end_a = section_a.get("exam_end", "")
    exam_end_b = section_b.get("exam_end", "")

    exam_values = (
        exam_date_a,
        exam_date_b,
        exam_start_a,
        exam_start_b,
        exam_end_a,
        exam_end_b,
    )

    # Labs/projects without central exams cannot create exam conflicts.
    if any(exam_value_is_missing(value) for value in exam_values):
        return False

    if str(exam_date_a).strip() != str(exam_date_b).strip():
        return False

    return times_overlap(
        str(exam_start_a).strip(),
        str(exam_end_a).strip(),
        str(exam_start_b).strip(),
        str(exam_end_b).strip(),
    )


def sections_conflict(section_a: dict, section_b: dict) -> bool:
    """Check for either a class conflict or an exam conflict."""
    return (
        has_class_conflict(section_a, section_b)
        or has_exam_conflict(section_a, section_b)
    )