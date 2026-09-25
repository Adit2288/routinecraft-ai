from src.scoring import (
    calculate_latest_finish_minutes,
    calculate_total_gap_minutes,
    count_class_days,
    rank_schedules,
    schedule_signature,
    score_schedule,
)


def make_section(
    section_id,
    class_days,
    class_start,
    class_end,
):
    """Create simple section data for scoring tests."""

    return {
        "section_id": section_id,
        "class_days": class_days,
        "class_start": class_start,
        "class_end": class_end,
    }


def create_compact_schedule():
    """Two classes on the same day with a 30-minute gap."""

    return {
        "AI": make_section(
            "AI-A",
            ["Mon"],
            "09:00",
            "10:00",
        ),
        "OS": make_section(
            "OS-A",
            ["Mon"],
            "10:30",
            "11:30",
        ),
    }


def create_spread_schedule():
    """Two classes placed on two different days."""

    return {
        "AI": make_section(
            "AI-B",
            ["Mon"],
            "09:00",
            "10:00",
        ),
        "OS": make_section(
            "OS-B",
            ["Tue"],
            "09:00",
            "10:00",
        ),
    }


def test_count_class_days():
    schedule = create_compact_schedule()

    assert count_class_days(schedule) == 1


def test_calculate_total_gap_minutes():
    schedule = create_compact_schedule()

    assert calculate_total_gap_minutes(schedule) == 30


def test_calculate_latest_finish_minutes():
    schedule = create_compact_schedule()

    assert calculate_latest_finish_minutes(schedule) == 690


def test_fewer_class_days_gets_better_score():
    compact_schedule = create_compact_schedule()
    spread_schedule = create_spread_schedule()

    compact_score = score_schedule(compact_schedule)
    spread_score = score_schedule(spread_schedule)

    assert (
        compact_score["score_total"]
        < spread_score["score_total"]
    )


def test_rank_schedules_removes_duplicates():
    compact_schedule = create_compact_schedule()
    spread_schedule = create_spread_schedule()

    results = rank_schedules(
        [
            spread_schedule,
            compact_schedule,
            compact_schedule.copy(),
        ],
        limit=3,
    )

    assert len(results) == 2

    assert schedule_signature(
        results[0]["schedule"]
    ) == schedule_signature(compact_schedule)


def test_ranking_is_deterministic_for_equal_scores():
    schedule_a = {
        "AI": make_section(
            "AI-A",
            ["Mon"],
            "09:00",
            "10:00",
        )
    }

    schedule_b = {
        "AI": make_section(
            "AI-B",
            ["Mon"],
            "09:00",
            "10:00",
        )
    }

    first_result = rank_schedules(
        [schedule_b, schedule_a],
        limit=2,
    )

    second_result = rank_schedules(
        [schedule_a, schedule_b],
        limit=2,
    )

    first_order = [
        schedule_signature(result["schedule"])
        for result in first_result
    ]

    second_order = [
        schedule_signature(result["schedule"])
        for result in second_result
    ]

    assert first_order == second_order


def test_zero_limit_returns_empty_result():
    schedule = create_compact_schedule()

    assert rank_schedules([schedule], limit=0) == []