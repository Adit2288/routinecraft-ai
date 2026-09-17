import pandas as pd
import streamlit as st

from src.solver import (
    generate_schedules,
    load_course_sections,
)
from src.validators import (
    find_missing_prerequisites,
    load_prerequisite_map,
    max_credits_for_cgpa,
    validate_credit_request,
)


COURSES_FILE = "data/courses.csv"
SECTIONS_FILE = "data/sections.csv"


st.set_page_config(
    page_title="RoutineCraft AI",
    page_icon="📅",
    layout="wide",
)


# Load course and prerequisite information.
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

prerequisite_map = load_prerequisite_map()

prerequisite_options = sorted(
    {
        prerequisite
        for requirements in prerequisite_map.values()
        for prerequisite in requirements
    }
)


st.title("📅 RoutineCraft AI")
st.subheader("Smart Course Routine Generator")

st.write(
    "Create a conflict-free course routine based on your "
    "CGPA, completed prerequisites, and preferences."
)

st.info(
    "Enter your academic information to begin generating "
    "a suitable routine."
)


with st.sidebar:
    st.header("About")

    st.write(
        "RoutineCraft AI uses CSP backtracking to generate "
        "valid course routines."
    )

    st.markdown("---")
    st.caption("Developed by Adit, Efty, and Siyam")


st.markdown("---")
st.header("Student Information")

with st.form("student_information_form"):
    name = st.text_input(
        "Student Name",
        placeholder="Enter your full name",
    )

    col1, col2 = st.columns(2)

    with col1:
        cgpa = st.number_input(
            "Current CGPA",
            min_value=0.00,
            max_value=4.00,
            value=3.00,
            step=0.01,
        )

    with col2:
        requested_credits = st.number_input(
            "Requested Credits",
            min_value=1,
            max_value=16,
            value=9,
            step=1,
        )

    selected_courses = st.multiselect(
        "Select Courses",
        options=course_codes,
        format_func=lambda code: (
            f"{code} — {course_name_map[code]}"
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
        use_container_width=True,
    )


if submitted:
    if not name.strip():
        st.error("Please enter the student name.")

    elif not selected_courses:
        st.error("Please select at least one course.")

    elif not validate_credit_request(cgpa, requested_credits):
        maximum_credits = max_credits_for_cgpa(cgpa)

        st.error(
            f"Your CGPA allows a maximum of "
            f"{maximum_credits} credits."
        )

    else:
        selected_credit_total = sum(
            course_credit_map[course]
            for course in selected_courses
        )

        if selected_credit_total != requested_credits:
            st.error(
                f"Your selected courses contain "
                f"{selected_credit_total} credits, but you "
                f"requested {requested_credits} credits."
            )

        else:
            missing = find_missing_prerequisites(
                selected_courses=selected_courses,
                completed_courses=completed_courses,
                prerequisite_map=prerequisite_map,
            )

            if missing:
                missing_message = "; ".join(
                    f"{course}: {', '.join(requirements)}"
                    for course, requirements in missing.items()
                )

                st.error(
                    "Missing prerequisites — "
                    f"{missing_message}"
                )

            else:
                all_course_sections = load_course_sections(
                    SECTIONS_FILE
                )

                selected_course_sections = {
                    course: all_course_sections.get(course, [])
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

                else:
                    maximum_credits = max_credits_for_cgpa(
                        cgpa
                    )

                    st.success(
                        f"{len(schedules)} conflict-free "
                        f"routine option(s) found."
                    )

                    summary_col1, summary_col2 = st.columns(2)

                    with summary_col1:
                        st.write(f"**Student:** {name}")
                        st.write(f"**CGPA:** {cgpa:.2f}")
                        st.write(
                            f"**Selected credits:** "
                            f"{selected_credit_total}"
                        )

                    with summary_col2:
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
                        "These are valid routine options. "
                        "Preference-based ranking will be "
                        "added in the next phase."
                    )

                    for index, schedule in enumerate(
                        schedules,
                        start=1,
                    ):
                        st.subheader(
                            f"Routine Option {index}"
                        )

                        routine_rows = []

                        for course, section in schedule.items():
                            class_days = section["class_days"]

                            if isinstance(class_days, list):
                                class_days = ", ".join(
                                    class_days
                                )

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
                                        f"{section['class_start']}–"
                                        f"{section['class_end']}"
                                    ),
                                    "Exam Date": (
                                        section["exam_date"]
                                    ),
                                    "Exam Time": (
                                        f"{section['exam_start']}–"
                                        f"{section['exam_end']}"
                                    ),
                                }
                            )

                        st.dataframe(
                            pd.DataFrame(routine_rows),
                            use_container_width=True,
                            hide_index=True,
                        )