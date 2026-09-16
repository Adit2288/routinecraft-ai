from src.constraints import sections_conflict


def is_consistent(
    candidate_section: dict,
    current_schedule: dict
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
    max_solutions: int | None = None
) -> list:
    """
    Generate valid conflict-free schedules using CSP backtracking.

    course_sections example:
    {
        "CSE381": [section_1, section_2],
        "CSE382": [section_1, section_2]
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
        key=lambda course_code: len(course_sections[course_code])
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