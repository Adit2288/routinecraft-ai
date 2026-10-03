from html import escape
from pathlib import Path

import streamlit as st

from src.auth import auth_is_configured


LANDING_HTML_FILE = Path(__file__).with_name("landing.html")
APP_CSS_FILE = Path(__file__).with_name("app.css")


def apply_styles() -> None:
    """Apply the shared RoutineCraft style to the signed-in pages."""

    st.html(APP_CSS_FILE)


def render_landing() -> None:
    """Render the public page shown before authentication."""

    # Every "Open the planner" link on the page points to ?login=1.
    if st.query_params.get("login") == "1":
        del st.query_params["login"]

        if auth_is_configured():
            st.login("google")
            st.stop()

    notice = ""

    if not auth_is_configured():
        notice = (
            '<div class="notice"><div class="wrap">'
            "Google login is not configured yet. "
            "The project administrator must add local secrets."
            "</div></div>"
        )

    page_html = LANDING_HTML_FILE.read_text(encoding="utf-8")

    st.html(
        page_html.replace("<!--NOTICE-->", notice),
        unsafe_allow_javascript=True,
    )


def open_routine_generator() -> None:
    """Switch the sidebar navigation (key set in app.py) to the generator."""

    st.session_state["main_navigation"] = "Routine Generator"


def render_dashboard(user: dict) -> None:
    """Render the protected student dashboard."""

    first_name = user["name"].split()[0]

    if first_name.islower():
        first_name = first_name.capitalize()

    st.html(
        '<div class="rcd"><div class="rcd-hero">'
        '<span class="rcd-label"><span class="dot"></span>'
        "Signed in &middot; UIU account verified</span>"
        f"<h1>Welcome back, <mark>{escape(first_name)}</mark>.</h1>"
        '<p class="rcd-lede">Pick your courses and RoutineCraft hands back '
        "routines where no two classes and no two exams overlap.</p>"
        "</div></div>"
    )

    st.button(
        "Open the Routine Generator",
        type="primary",
        on_click=open_routine_generator,
        key="dashboard_open_generator",
    )

    st.html(
        '<div class="rcd">'
        '<div class="rcd-stats">'
        '<div><span class="rcd-label">Routine options</span>'
        "<b>Up to 3</b>"
        "<p>Valid section combinations returned for each request.</p></div>"
        '<div><span class="rcd-label">Academic checks</span>'
        "<b>4 rules</b>"
        "<p>CGPA credit limit, credit total, completed credits "
        "and prerequisites.</p></div>"
        '<div><span class="rcd-label">Conflict checks</span>'
        "<b>0 clashes</b>"
        "<p>Class times and final exam slots are both checked.</p></div>"
        "</div>"
        '<div class="rcd-split">'
        '<div><span class="rcd-label">How it works</span>'
        "<h2>Four steps to your routine.</h2></div>"
        '<ol class="rcd-steps">'
        "<li><div><h3>Open the generator</h3>"
        "<p>Use the button above or Routine Generator in the sidebar.</p>"
        "</div></li>"
        "<li><div><h3>Enter your academic information</h3>"
        "<p>Your CGPA, completed credits and the credits you want "
        "this trimester.</p></div></li>"
        "<li><div><h3>Choose courses</h3>"
        "<p>Select courses and the prerequisites you have "
        "already completed.</p></div></li>"
        "<li><div><h3>Compare routines</h3>"
        "<p>Each option lists class days, times, section and "
        "exam slot for every course.</p></div></li>"
        "</ol></div>"
        '<div class="rcd-note"><span class="rcd-label">Note</span>'
        "<span>RoutineCraft provides recommendations only. "
        "It does not register courses or access UCAM.</span></div>"
        "</div>"
    )
