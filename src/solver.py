import pandas as pd

from src.constraints import sections_conflict


def load_course_sections(file_path="data/sections.csv"):
    """Load section data from CSV and group sections by course."""

    data = pd.read_csv(file_path)

    required_columns = {
        "section_id",
        "course_code",
        "class_days",
        "class_start",
        "class_end",
        "exam_date",
        "exam_start",
        "exam_end",
    }

    missing_columns = required_columns - set(data.columns)

    if missing_columns:
        raise ValueError(
            f"Sections CSV is missing columns: {sorted(missing_columns)}"
        )

    course_sections = {}

    for _, row in data.iterrows():
        course_code = str(row["course_code"]).strip().upper()

        section = {
            "section_id": str(row["section_id"]).strip(),
            "course_code": course_code,
            "class_days": [
                day.strip()
                for day in str(row["class_days"]).split(",")
                if day.strip()
            ],
            "class_start": str(row["class_start"]).strip(),
            "class_end": str(row["class_end"]).strip(),
            "exam_date": str(row["exam_date"]).strip(),
            "exam_start": str(row["exam_start"]).strip(),
            "exam_end": str(row["exam_end"]).strip(),
        }

        course_sections.setdefault(course_code, []).append(section)

    return course_sections


def is_consistent(
    candidate_section: dict,
    current_schedule: dict,
) -> bool:
    """
    Check whether a candidate section can be added
    to the current schedule without any conflict.
    """

    for selected_section in current_schedule.values():
        if sections_conflict(candidate_section, selected_section):
            return False

    return True


def generate_schedules(
    course_sections: dict,
    max_solutions: int | None = None,
) -> list:
    """
    Generate valid conflict-free schedules using CSP backtracking.

    course_sections example:

    {
        "CSE381": [section_1, section_2],
        "CSE382": [section_1, section_2],
    }
    """

    if not course_sections:
        return []

    if max_solutions is not None and max_solutions <= 0:
        return []

    # If any selected course has no available section,
    # a complete schedule cannot be created.
    for sections in course_sections.values():
        if not sections:
            return []

    # MRV heuristic:
    # Start with the course having the fewest sections.
    course_codes = sorted(
        course_sections,
        key=lambda course_code: len(course_sections[course_code]),
    )

    solutions = []
    current_schedule = {}

    def backtrack(course_index: int) -> None:
        # Stop after collecting the requested number of solutions.
        if (
            max_solutions is not None
            and len(solutions) >= max_solutions
        ):
            return

        # All courses have received one section.
        if course_index == len(course_codes):
            solutions.append(current_schedule.copy())
            return

        current_course = course_codes[course_index]

        for section in course_sections[current_course]:
            if is_consistent(section, current_schedule):
                # Choose
                current_schedule[current_course] = section

                # Explore the next course
                backtrack(course_index + 1)

                # Undo the choice
                current_schedule.pop(current_course)

    backtrack(0)

    return solutions