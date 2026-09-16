def time_to_minutes(time_text: str) -> int:
    """Convert a time such as 10:30 into total minutes."""
    hours, minutes = map(int, time_text.split(":"))
    return hours * 60 + minutes


def times_overlap(
    start_a: str,
    end_a: str,
    start_b: str,
    end_b: str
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
    exam_date_a = str(section_a.get("exam_date", "")).strip()
    exam_date_b = str(section_b.get("exam_date", "")).strip()

    if not exam_date_a or not exam_date_b:
        return False

    if exam_date_a != exam_date_b:
        return False

    return times_overlap(
        section_a["exam_start"],
        section_a["exam_end"],
        section_b["exam_start"],
        section_b["exam_end"],
    )


def sections_conflict(section_a: dict, section_b: dict) -> bool:
    """Check for either a class conflict or an exam conflict."""
    return (
        has_class_conflict(section_a, section_b)
        or has_exam_conflict(section_a, section_b)
    )