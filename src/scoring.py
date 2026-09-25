from src.constraints import time_to_minutes


def normalize_class_days(days) -> list[str]:
    """Convert class days into a clean list."""

    if isinstance(days, str):
        return [
            day.strip()
            for day in days.split(",")
            if day.strip()
        ]

    return [
        str(day).strip()
        for day in days
        if str(day).strip()
    ]


def schedule_signature(schedule: dict) -> tuple:
    """
    Create a unique and deterministic identity for a schedule.

    Two schedules containing the same sections will have
    the same signature, even if dictionary order differs.
    """

    return tuple(
        sorted(
            (
                str(course_code),
                str(section["section_id"]),
            )
            for course_code, section in schedule.items()
        )
    )


def count_class_days(schedule: dict) -> int:
    """Count the number of unique class days."""

    class_days = set()

    for section in schedule.values():
        class_days.update(
            normalize_class_days(section["class_days"])
        )

    return len(class_days)


def calculate_total_gap_minutes(schedule: dict) -> int:
    """Calculate total waiting time between classes."""

    daily_classes = {}

    for section in schedule.values():
        start_time = time_to_minutes(section["class_start"])
        end_time = time_to_minutes(section["class_end"])

        for day in normalize_class_days(section["class_days"]):
            daily_classes.setdefault(day, []).append(
                (start_time, end_time)
            )

    total_gap = 0

    for intervals in daily_classes.values():
        intervals.sort()

        if not intervals:
            continue

        previous_end = intervals[0][1]

        for start_time, end_time in intervals[1:]:
            if start_time > previous_end:
                total_gap += start_time - previous_end

            previous_end = max(previous_end, end_time)

    return total_gap


def calculate_latest_finish_minutes(schedule: dict) -> int:
    """Return the latest class finishing time."""

    if not schedule:
        return 0

    return max(
        time_to_minutes(section["class_end"])
        for section in schedule.values()
    )


def score_schedule(schedule: dict) -> dict:
    """
    Calculate objective routine-quality information.

    Lower values represent a better routine.

    Priority:
    1. Fewer class days
    2. Less waiting time
    3. Earlier finishing time
    """

    class_day_count = count_class_days(schedule)
    total_gap_minutes = calculate_total_gap_minutes(schedule)
    latest_finish_minutes = calculate_latest_finish_minutes(
        schedule
    )

    # A large day weight ensures that fewer class days
    # remain the highest scoring priority.
    score_total = (
        class_day_count * 1_000_000
        + total_gap_minutes * 10
        + latest_finish_minutes
    )

    return {
        "class_day_count": class_day_count,
        "total_gap_minutes": total_gap_minutes,
        "latest_finish_minutes": latest_finish_minutes,
        "score_total": score_total,
    }


def schedule_ranking_key(schedule: dict) -> tuple:
    """Create a deterministic sorting key for a schedule."""

    score = score_schedule(schedule)

    return (
        score["class_day_count"],
        score["total_gap_minutes"],
        score["latest_finish_minutes"],
        schedule_signature(schedule),
    )


def rank_schedules(
    schedules: list,
    limit: int = 3,
) -> list:
    """
    Remove duplicate schedules, rank them and return
    structured information for the best routines.
    """

    if limit <= 0:
        return []

    unique_schedules = {}

    for schedule in schedules:
        signature = schedule_signature(schedule)

        if signature not in unique_schedules:
            unique_schedules[signature] = schedule

    ordered_schedules = sorted(
        unique_schedules.values(),
        key=schedule_ranking_key,
    )

    ranked_results = []

    for schedule in ordered_schedules[:limit]:
        score = score_schedule(schedule)

        ranked_results.append(
            {
                "schedule": schedule,
                "score_total": score["score_total"],
                "score_breakdown": {
                    "class_day_count": score[
                        "class_day_count"
                    ],
                    "total_gap_minutes": score[
                        "total_gap_minutes"
                    ],
                    "latest_finish_minutes": score[
                        "latest_finish_minutes"
                    ],
                },
            }
        )

    return ranked_results