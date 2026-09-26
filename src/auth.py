import streamlit as st


DEFAULT_ALLOWED_DOMAINS = ("bscse.uiu.ac.bd",)


def normalize_domains(values) -> tuple[str, ...]:
    """Normalize domains into lowercase values without @ signs."""

    if values is None:
        return ()

    if isinstance(values, str):
        values = [values]

    return tuple(
        sorted(
            {
                str(value).strip().lower().lstrip("@")
                for value in values
                if str(value).strip()
            }
        )
    )


def email_domain(email: str) -> str:
    """Extract the exact lowercase domain from an email address."""

    clean_email = str(email or "").strip().lower()

    if clean_email.count("@") != 1:
        return ""

    local_part, domain = clean_email.rsplit("@", 1)

    if not local_part or not domain:
        return ""

    return domain


def get_allowed_domains() -> tuple[str, ...]:
    """Read allowed domains without displaying secret information."""

    try:
        configured_domains = st.secrets["app"]["allowed_domains"]
    except (FileNotFoundError, KeyError, TypeError):
        return DEFAULT_ALLOWED_DOMAINS

    normalized = normalize_domains(configured_domains)

    return normalized or DEFAULT_ALLOWED_DOMAINS


def is_email_allowed(
    email: str,
    allowed_domains=None,
) -> bool:
    """Allow an email only when its exact domain is approved."""

    domains = (
        get_allowed_domains()
        if allowed_domains is None
        else normalize_domains(allowed_domains)
    )

    domain = email_domain(email)

    return bool(domain) and domain in domains


def auth_is_configured() -> bool:
    """Check required authentication settings without printing them."""

    try:
        auth_settings = st.secrets["auth"]
        google_settings = auth_settings["google"]

        required_values = (
            auth_settings["redirect_uri"],
            auth_settings["cookie_secret"],
            google_settings["client_id"],
            google_settings["client_secret"],
            google_settings["server_metadata_url"],
        )
    except (FileNotFoundError, KeyError, TypeError):
        return False

    return all(str(value).strip() for value in required_values)


def user_is_logged_in() -> bool:
    """Safely check login state when authentication is not configured."""

    return bool(getattr(st.user, "is_logged_in", False))


def get_current_user() -> dict:
    """Return only the identity information needed by the UI."""

    name = str(getattr(st.user, "name", "") or "").strip()
    email = str(getattr(st.user, "email", "") or "").strip().lower()

    return {
        "name": name or "UIU Student",
        "email": email,
    }


def current_user_is_authorized() -> bool:
    """Check Google authentication and UIU domain authorization."""

    if not user_is_logged_in():
        return False

    email_verified = getattr(st.user, "email_verified", True)

    if email_verified is False:
        return False

    return is_email_allowed(get_current_user()["email"])


def require_authorized_user() -> dict:
    """Stop protected content unless the user is authorized."""

    if not auth_is_configured():
        st.error(
            "Google authentication is not configured. "
            "Please contact the project administrator."
        )
        st.stop()

    if not user_is_logged_in():
        st.warning("Please sign in with an approved UIU Google account.")

        if st.button(
            "Continue with Google",
            type="primary",
            use_container_width=True,
        ):
            st.login("google")

        st.stop()

    if not current_user_is_authorized():
        current_email = get_current_user()["email"] or "Unknown account"

        st.error("Access denied")
        st.write(
            "This Google account does not belong to an approved UIU domain."
        )
        st.caption(f"Signed in as: {current_email}")

        if st.button("Log out", use_container_width=True):
            st.logout()

        st.stop()

    return get_current_user()