from src.auth import (
    email_domain,
    is_email_allowed,
    normalize_domains,
)


def test_normalize_domains_removes_case_spaces_and_at_sign():
    result = normalize_domains(
        [
            "@BSCSE.UIU.AC.BD",
            " bscse.uiu.ac.bd ",
        ]
    )

    assert result == ("bscse.uiu.ac.bd",)


def test_email_domain_is_normalized():
    result = email_domain(" Student@BSCSE.UIU.AC.BD ")

    assert result == "bscse.uiu.ac.bd"


def test_approved_uiu_email_is_allowed():
    assert is_email_allowed(
        "student@bscse.uiu.ac.bd",
        ["bscse.uiu.ac.bd"],
    )


def test_personal_gmail_is_denied():
    assert not is_email_allowed(
        "student@gmail.com",
        ["bscse.uiu.ac.bd"],
    )


def test_lookalike_and_invalid_email_are_denied():
    allowed_domains = ["bscse.uiu.ac.bd"]

    assert not is_email_allowed(
        "student@fakebscse.uiu.ac.bd",
        allowed_domains,
    )

    assert not is_email_allowed(
        "not-an-email",
        allowed_domains,
    )