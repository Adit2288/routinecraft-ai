import streamlit as st

from src.auth import auth_is_configured


def apply_styles() -> None:
    """Apply the shared RoutineCraft visual style."""

    st.markdown(
        """
        <style>
        .block-container {
            max-width: 1180px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        .rc-hero {
            padding: 3rem;
            border-radius: 24px;
            color: white;
            background:
                linear-gradient(
                    135deg,
                    #101b4a 0%,
                    #3a2a83 50%,
                    #6d3df5 100%
                );
            margin-bottom: 1.5rem;
            box-shadow: 0 18px 45px rgba(16, 27, 74, 0.20);
        }

        .rc-hero-badge {
            display: inline-block;
            padding: 0.35rem 0.75rem;
            border: 1px solid rgba(255, 255, 255, 0.35);
            border-radius: 999px;
            color: #ffffff;
            font-size: 0.85rem;
            margin-bottom: 1rem;
        }

        .rc-hero h1 {
            max-width: 780px;
            margin: 0 0 0.75rem 0;
            font-size: 3rem;
            line-height: 1.08;
        }

        .rc-hero p {
            max-width: 760px;
            margin: 0;
            color: #e7e9ff;
            font-size: 1.05rem;
            line-height: 1.7;
        }

        .rc-card {
            min-height: 165px;
            padding: 1.35rem;
            border: 1px solid #dde2ec;
            border-radius: 18px;
            background: #ffffff;
            box-shadow: 0 8px 25px rgba(23, 33, 62, 0.06);
        }

        .rc-card-number {
            color: #6d3df5;
            font-weight: 700;
            font-size: 0.85rem;
        }

        .rc-card h3 {
            margin: 0.4rem 0 0.5rem 0;
            color: #101b4a;
        }

        .rc-card p {
            margin: 0;
            color: #5c647a;
            line-height: 1.55;
        }

        .rc-footer {
            margin-top: 2rem;
            padding-top: 1rem;
            border-top: 1px solid #dde2ec;
            color: #697086;
            text-align: center;
            font-size: 0.85rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_landing() -> None:
    """Render the public page shown before authentication."""

    hero_html = (
        '<section class="rc-hero">'
        '<div class="rc-hero-badge">'
        'UIU Smart Course Planning'
        '</div>'
        '<h1>'
        'Build a conflict-free routine with confidence.'
        '</h1>'
        '<p>'
        'RoutineCraft AI validates academic requirements, '
        'rejects class and examination clashes, and generates '
        'suitable course routines using CSP.'
        '</p>'
        '</section>'
    )

    st.markdown(
        hero_html,
        unsafe_allow_html=True,
    )

    first, second, third = st.columns(3)

    with first:
        st.markdown(
            (
                '<div class="rc-card">'
                '<div class="rc-card-number">STEP 01</div>'
                '<h3>Validate</h3>'
                '<p>'
                'Check CGPA credit limits, selected credits, '
                'completed courses, and prerequisites.'
                '</p>'
                '</div>'
            ),
            unsafe_allow_html=True,
        )

    with second:
        st.markdown(
            (
                '<div class="rc-card">'
                '<div class="rc-card-number">STEP 02</div>'
                '<h3>Solve</h3>'
                '<p>'
                'Use CSP backtracking to reject class-time and '
                'examination conflicts.'
                '</p>'
                '</div>'
            ),
            unsafe_allow_html=True,
        )

    with third:
        st.markdown(
            (
                '<div class="rc-card">'
                '<div class="rc-card-number">STEP 03</div>'
                '<h3>Compare</h3>'
                '<p>'
                'Review up to three valid routine combinations '
                'before planning registration.'
                '</p>'
                '</div>'
            ),
            unsafe_allow_html=True,
        )

    st.write("")

    login_column, information_column = st.columns([1, 2])

    with login_column:
        if auth_is_configured():
            if st.button(
                "Continue with UIU Google account",
                type="primary",
                use_container_width=True,
                key="landing_google_login",
            ):
                st.login("google")
        else:
            st.warning(
                "Google login is not configured yet. "
                "The project administrator must add local secrets."
            )

    with information_column:
        st.info(
            "RoutineCraft uses Google only to verify identity. "
            "It never asks for a UIU or UCAM password."
        )

    st.markdown(
        (
            '<div class="rc-footer">'
            'RoutineCraft AI &middot; '
            'Developed by Adit, Efty, and Siyam'
            '</div>'
        ),
        unsafe_allow_html=True,
    )


def render_dashboard(user: dict) -> None:
    """Render the protected student dashboard."""

    st.title(f"Welcome, {user['name']}")
    st.caption(user["email"])

    st.write(
        "Your account is authorized. Continue to the routine "
        "generator from the sidebar."
    )

    first, second, third = st.columns(3)

    first.metric(
        "Routine options",
        "Up to 3",
        help="The solver can return up to three valid combinations.",
    )

    second.metric(
        "Academic checks",
        "CGPA + Prerequisite",
    )

    third.metric(
        "Conflict checks",
        "Class + Exam",
    )

    st.subheader("How RoutineCraft works")

    st.markdown(
        "1. Open **Routine Generator** from the sidebar.\n"
        "2. Enter your academic information.\n"
        "3. Select courses and completed prerequisites.\n"
        "4. Generate and compare valid routines."
    )

    st.info(
        "RoutineCraft provides recommendations only. "
        "It does not register courses or access UCAM."
    )