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
            f"Sections CSV is missing columns: "
            f"{sorted(missing_columns)}"
        )

    course_sections = {}

    for _, row in data.iterrows():
        course_code = str(
            row["course_code"]
        ).strip().upper()

        section = {
            "section_id": str(row["section_id"]).strip(),
            "course_code": course_code,
            "class_days": [
                day.strip()
                for day in str(
                    row["class_days"]
                ).split(",")
                if day.strip()
            ],
            "class_start": str(
                row["class_start"]
            ).strip(),
            "class_end": str(row["class_end"]).strip(),
            "exam_date": str(row["exam_date"]).strip(),
            "exam_start": str(
                row["exam_start"]
            ).strip(),
            "exam_end": str(row["exam_end"]).strip(),
        }

        course_sections.setdefault(
            course_code,
            [],
        ).append(section)

    return course_sections


def is_consistent(
    candidate_section: dict,
    current_schedule: dict,
) -> bool:
    """
    Check whether a candidate section can be added
    without conflicting with selected sections.
    """

    for selected_section in current_schedule.values():
        if sections_conflict(
            candidate_section,
            selected_section,
        ):
            return False

    return True


def select_unassigned_course(
    domains: dict,
    current_schedule: dict,
) -> str | None:
    """
    Select the next course using Dynamic MRV.

    The course with the fewest currently available
    sections is selected first.
    """

    unassigned_courses = [
        course_code
        for course_code in domains
        if course_code not in current_schedule
    ]

    if not unassigned_courses:
        return None

    return min(
        unassigned_courses,
        key=lambda course_code: (
            len(domains[course_code]),
            course_code,
        ),
    )


def apply_forward_checking(
    candidate_section: dict,
    current_course: str,
    domains: dict,
    current_schedule: dict,
) -> dict | None:
    """
    Remove sections conflicting with the current choice.

    A new domain dictionary is returned for each branch,
    so sections removed in one branch cannot disappear
    from another branch.
    """

    reduced_domains = {
        course_code: list(sections)
        for course_code, sections in domains.items()
    }

    for course_code, sections in domains.items():
        if (
            course_code == current_course
            or course_code in current_schedule
        ):
            continue

        compatible_sections = [
            section
            for section in sections
            if not sections_conflict(
                candidate_section,
                section,
            )
        ]

        # Empty domain means the current choice
        # cannot produce a complete routine.
        if not compatible_sections:
            return None

        reduced_domains[course_code] = (
            compatible_sections
        )

    return reduced_domains


def generate_schedules(
    course_sections: dict,
    max_solutions: int | None = None,
) -> list:
    """
    Generate conflict-free schedules using:

    - CSP Backtracking
    - Dynamic MRV
    - Forward Checking
    """

    if not course_sections:
        return []

    if (
        max_solutions is not None
        and max_solutions <= 0
    ):
        return []

    for sections in course_sections.values():
        if not sections:
            return []

    # Copy domains so the input data is never modified.
    initial_domains = {
        course_code: list(sections)
        for course_code, sections
        in course_sections.items()
    }

    solutions = []
    current_schedule = {}

    def backtrack(active_domains: dict) -> None:
        if (
            max_solutions is not None
            and len(solutions) >= max_solutions
        ):
            return

        # Every course has received one section.
        if len(current_schedule) == len(course_sections):
            solutions.append(current_schedule.copy())
            return

        # Dynamic MRV is calculated again after
        # every Forward Checking operation.
        current_course = select_unassigned_course(
            active_domains,
            current_schedule,
        )

        if current_course is None:
            return

        for section in active_domains[current_course]:
            if not is_consistent(
                section,
                current_schedule,
            ):
                continue

            # Choose
            current_schedule[current_course] = section

            # Forward Checking
            reduced_domains = apply_forward_checking(
                candidate_section=section,
                current_course=current_course,
                domains=active_domains,
                current_schedule=current_schedule,
            )

            # Explore only if no remaining domain
            # became empty.
            if reduced_domains is not None:
                backtrack(reduced_domains)

            # Undo the choice
            current_schedule.pop(current_course)

    backtrack(initial_domains)

    return solutions