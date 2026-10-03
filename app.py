from html import escape

import pandas as pd
import streamlit as st

from src.auth import require_authorized_user, user_is_logged_in
from src.constraints import exam_value_is_missing
from src.solver import generate_schedules, load_course_sections
from src.validators import (
    find_ineligible_courses,
    find_missing_prerequisites,
    load_eligibility_rules,
    load_prerequisite_map,
    max_credits_for_cgpa,
    validate_credit_request,
)
from views.landing import apply_styles, render_dashboard, render_landing


COURSES_FILE = "data/courses.csv"
PREREQUISITES_FILE = "data/prerequisites.csv"
SECTIONS_FILE = "data/sections.csv"
ELIGIBILITY_FILE = "data/eligibility_rules.csv"

EXAM_SLOT_MAP = {
    ("09:00", "11:00"): "T1",
    ("12:00", "14:00"): "T2",
    ("15:00", "17:00"): "T3",
}


st.set_page_config(
    page_title="RoutineCraft AI",
    page_icon="📅",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data
def load_academic_data():
    """Load and prepare the academic dataset."""
    course_data = pd.read_csv(COURSES_FILE)

    course_codes = course_data["course_code"].tolist()

    course_name_map = dict(
        zip(
            course_data["course_code"],
            course_data["course_name"],
        )
    )

    course_credit_map = dict(
        zip(
            course_data["course_code"],
            course_data["credits"],
        )
    )

    prerequisite_map = load_prerequisite_map(
        PREREQUISITES_FILE
    )

    eligibility_rules = load_eligibility_rules(
        ELIGIBILITY_FILE
    )

    all_course_sections = load_course_sections(
        SECTIONS_FILE
    )

    prerequisite_options = sorted(
        {
            prerequisite
            for requirements in prerequisite_map.values()
            for prerequisite in requirements
        }
    )

    return {
        "course_codes": course_codes,
        "course_name_map": course_name_map,
        "course_credit_map": course_credit_map,
        "prerequisite_map": prerequisite_map,
        "prerequisite_options": prerequisite_options,
        "eligibility_rules": eligibility_rules,
        "course_sections": all_course_sections,
    }


def render_sidebar(current_user: dict) -> str:
    """Render protected navigation."""

    with st.sidebar:
        st.html(
            '<div class="rcs-brand"><span>Routine</span>Craft AI</div>'
            '<div class="rcs-user">'
            '<span class="rcs-label">Signed in</span>'
            f"<b>{escape(current_user['name'])}</b>"
            f"<small>{escape(current_user['email'])}</small>"
            "</div>"
        )

        selected_page = st.radio(
            "Navigation",
            options=[
                "Dashboard",
                "Routine Generator",
            ],
            key="main_navigation",
        )

        st.divider()

        if st.button(
            "Log out",
            use_container_width=True,
            key="sidebar_logout",
        ):
            st.logout()

        st.divider()

        st.html(
            '<div class="rcs-about">'
            '<span class="rcs-label">About</span>'
            "<p>RoutineCraft AI uses CSP backtracking "
            "to generate valid, conflict-free "
            "course routines.</p>"
            '<div class="rcs-team">Adit &middot; Efty &middot; Siyam</div>'
            "</div>"
        )

    return selected_page


def get_exam_display(
    section: dict,
) -> tuple[str, str, str]:
    """Return readable exam day, slot, and time."""

    exam_date = section.get("exam_date", "")
    exam_start = section.get("exam_start", "")
    exam_end = section.get("exam_end", "")

    if exam_value_is_missing(exam_date):
        return (
            "No central exam",
            "N/A",
            "N/A",
        )

    exam_day = str(exam_date).strip()
    exam_start = str(exam_start).strip()
    exam_end = str(exam_end).strip()

    exam_slot = EXAM_SLOT_MAP.get(
        (
            exam_start,
            exam_end,
        ),
        "Custom",
    )

    exam_time = (
        f"{exam_start} - {exam_end}"
    )

    return (
        exam_day,
        exam_slot,
        exam_time,
    )


def build_routine_rows(
    schedule: dict,
    course_name_map: dict,
) -> list[dict]:
    """Convert one schedule into display rows."""

    routine_rows = []

    for course, section in schedule.items():
        class_days = section["class_days"]

        if isinstance(class_days, list):
            class_days = ", ".join(
                class_days
            )

        (
            exam_day,
            exam_slot,
            exam_time,
        ) = get_exam_display(section)

        routine_rows.append(
            {
                "Course": course,
                "Course Name": (
                    course_name_map[course]
                ),
                "Section": (
                    section["section_id"]
                ),
                "Class Days": class_days,
                "Class Time": (
                    f"{section['class_start']} - "
                    f"{section['class_end']}"
                ),
                "Exam Day": exam_day,
                "Exam Slot": exam_slot,
                "Exam Time": exam_time,
            }
        )

    return routine_rows


def render_results(
    schedules: list,
    name: str,
    cgpa: float,
    completed_credits: int,
    selected_credit_total,
    selected_courses: list,
    preference: str,
    course_name_map: dict,
) -> None:
    """Render generated routines and summary."""

    maximum_credits = max_credits_for_cgpa(
        cgpa
    )

    st.success(
        f"{len(schedules)} conflict-free "
        f"routine option(s) found."
    )

    (
        summary_col1,
        summary_col2,
        summary_col3,
    ) = st.columns(3)

    with summary_col1:
        st.write(
            f"**Student:** {name}"
        )

        st.write(
            f"**CGPA:** {cgpa:.2f}"
        )

    with summary_col2:
        st.write(
            f"**Completed credits:** "
            f"{completed_credits}"
        )

        st.write(
            f"**Selected credits:** "
            f"{selected_credit_total}"
        )

    with summary_col3:
        st.write(
            f"**Maximum allowed credits:** "
            f"{maximum_credits}"
        )

        st.write(
            f"**Preference:** {preference}"
        )

    st.write(
        f"**Courses:** "
        f"{', '.join(selected_courses)}"
    )

    st.info(
        "These routines satisfy the current "
        "academic and scheduling constraints."
    )

    for index, schedule in enumerate(
        schedules,
        start=1,
    ):
        st.subheader(
            f"Routine Option {index}"
        )

        routine_rows = build_routine_rows(
            schedule,
            course_name_map,
        )

        st.dataframe(
            pd.DataFrame(routine_rows),
            use_container_width=True,
            hide_index=True,
        )


def render_routine_generator(
    current_user: dict,
) -> None:
    """Render and process the routine generator."""

    academic_data = load_academic_data()

    course_codes = (
        academic_data["course_codes"]
    )

    course_name_map = (
        academic_data["course_name_map"]
    )

    course_credit_map = (
        academic_data["course_credit_map"]
    )

    prerequisite_map = (
        academic_data["prerequisite_map"]
    )

    prerequisite_options = (
        academic_data["prerequisite_options"]
    )

    eligibility_rules = (
        academic_data["eligibility_rules"]
    )

    all_course_sections = (
        academic_data["course_sections"]
    )

    st.title("📅 Routine Generator")

    st.subheader(
        "Create a conflict-free course routine"
    )

    st.write(
        "Enter your academic information, "
        "select courses, and generate suitable "
        "routine combinations."
    )

    st.info(
        "RoutineCraft validates your CGPA "
        "credit limit, completed credits, "
        "prerequisites, class times, and "
        "examination times."
    )

    st.markdown("---")
    st.header("Student Information")

    user_name = current_user.get(
        "name",
        "UIU Student",
    )

    default_name = (
        ""
        if user_name == "UIU Student"
        else user_name
    )

    with st.form(
        "student_information_form"
    ):
        name = st.text_input(
            "Student Name",
            value=default_name,
            placeholder="Enter your full name",
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            cgpa = st.number_input(
                "Current CGPA",
                min_value=0.00,
                max_value=4.00,
                value=3.00,
                step=0.01,
            )

        with col2:
            completed_credits = (
                st.number_input(
                    "Completed Credits",
                    min_value=0,
                    max_value=200,
                    value=60,
                    step=1,
                    help=(
                        "Used for courses that "
                        "require a minimum number "
                        "of completed credits."
                    ),
                )
            )

        with col3:
            requested_credits = (
                st.number_input(
                    "Requested Credits",
                    min_value=1,
                    max_value=16,
                    value=9,
                    step=1,
                )
            )

        selected_courses = st.multiselect(
            "Select Courses",
            options=course_codes,
            format_func=lambda code: (
                f"{code} - "
                f"{course_name_map[code]}"
            ),
        )

        completed_courses = st.multiselect(
            "Completed Prerequisite Courses",
            options=prerequisite_options,
        )

        preference = st.selectbox(
            "Routine Preference",
            options=[
                "No preference",
                "Morning classes",
                "Fewer class days",
            ],
        )

        submitted = st.form_submit_button(
            "Generate Routine",
            type="primary",
            use_container_width=True,
        )

    if not submitted:
        return

    if not name.strip():
        st.error(
            "Please enter the student name."
        )
        return

    if not selected_courses:
        st.error(
            "Please select at least one course."
        )
        return

    if not validate_credit_request(
        cgpa,
        requested_credits,
    ):
        maximum_credits = (
            max_credits_for_cgpa(cgpa)
        )

        st.error(
            f"Your CGPA allows a maximum of "
            f"{maximum_credits} credits."
        )
        return

    selected_credit_total = sum(
        course_credit_map[course]
        for course in selected_courses
    )

    if (
        selected_credit_total
        != requested_credits
    ):
        st.error(
            f"Your selected courses contain "
            f"{selected_credit_total} credits, "
            f"but you requested "
            f"{requested_credits} credits."
        )
        return

    ineligible_courses = (
        find_ineligible_courses(
            selected_courses=selected_courses,
            completed_credits=(
                completed_credits
            ),
            eligibility_rules=(
                eligibility_rules
            ),
        )
    )

    if ineligible_courses:
        eligibility_message = "; ".join(
            (
                f"{course} requires at least "
                f"{minimum} completed credits"
            )
            for course, minimum
            in ineligible_courses.items()
        )

        st.error(
            "Completed-credit requirement "
            "not met - "
            f"{eligibility_message}"
        )
        return

    missing_prerequisites = (
        find_missing_prerequisites(
            selected_courses=selected_courses,
            completed_courses=(
                completed_courses
            ),
            prerequisite_map=prerequisite_map,
        )
    )

    if missing_prerequisites:
        missing_message = "; ".join(
            (
                f"{course}: "
                f"{', '.join(requirements)}"
            )
            for course, requirements
            in missing_prerequisites.items()
        )

        st.error(
            f"Missing prerequisites - "
            f"{missing_message}"
        )
        return

    selected_course_sections = {
        course: all_course_sections.get(
            course,
            [],
        )
        for course in selected_courses
    }

    schedules = generate_schedules(
        selected_course_sections,
        max_solutions=3,
    )

    if not schedules:
        st.error(
            "No conflict-free routine was found."
        )
        return

    render_results(
        schedules=schedules,
        name=name,
        cgpa=cgpa,
        completed_credits=completed_credits,
        selected_credit_total=(
            selected_credit_total
        ),
        selected_courses=selected_courses,
        preference=preference,
        course_name_map=course_name_map,
    )


def main() -> None:
    """Run the RoutineCraft application."""

    if not user_is_logged_in():
        render_landing()
        st.stop()

    apply_styles()

    current_user = require_authorized_user()

    selected_page = render_sidebar(
        current_user
    )

    if selected_page == "Dashboard":
        render_dashboard(current_user)
        return

    render_routine_generator(
        current_user
    )


main()