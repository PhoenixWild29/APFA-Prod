"""Startup checks on JWT_SECRET and the first admin's password."""

import re
from pathlib import Path

import pytest

from app.startup_checks import (
    first_admin_problem,
    signing_key_problem,
    looks_like_sample,
)

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = "0f" * 32  # same shape as: openssl rand -hex 32


@pytest.mark.parametrize(
    "value",
    [
        "",
        "   ",
        "change-me-super-secret-jwt-key",
        "'change-me-super-secret-jwt-key'",
        "CHANGE_ME_TO_RANDOM_STRING_32_CHARS",
        "changeme",
        "your-jwt-secret-here",
        "your-secret-key-change-in-production",
        "<your-admin-password>",
    ],
)
def test_samples_are_refused(value):
    assert looks_like_sample(value)
    assert signing_key_problem(value)
    assert first_admin_problem(value)


def test_private_values_are_accepted():
    assert signing_key_problem(PRIVATE) is None
    assert first_admin_problem(PRIVATE) is None


def test_short_private_jwt_secret_does_not_stop_the_start():
    assert signing_key_problem("k3Jx9-private") is None


def test_admin_password_length_limits():
    assert "shorter" in first_admin_problem("admin" + "123")
    assert first_admin_problem("a" * 12) is None
    assert first_admin_problem("a" * 72) is None
    assert "longer" in first_admin_problem("a" * 73)
    assert "longer" in first_admin_problem("é" * 40)


def test_messages_never_contain_the_value():
    for value in ("change-me-super-secret-jwt-key", "hunter2", "z" * 80):
        for problem in (signing_key_problem(value), first_admin_problem(value)):
            assert problem is None or value not in problem


def test_env_example_holds_no_usable_secret():
    text = (ROOT / ".env.example").read_text(encoding="utf-8")
    for name in ("JWT_SECRET", "ADMIN_INITIAL_PASSWORD"):
        value = re.search(rf"^{name}=(.*)$", text, re.MULTILINE).group(1)
        assert looks_like_sample(value), name


def test_config_default_jwt_secret_is_refused():
    text = (ROOT / "app" / "config.py").read_text(encoding="utf-8")
    default = re.search(r'jwt_secret: str = "(.*)"', text).group(1)
    assert signing_key_problem(default)


def test_no_fixed_password_in_startup_code():
    text = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
    assert not re.search(r"hash_password\(\s*[\"']", text)
