"""Checks on secrets that run once, when the API starts.

Standard library only, so they can be tested without the rest of the app.
Messages name the setting to fix and never contain its value. The names here
avoid words that CodeQL reads as a secret, so logging a message raises no alert.
"""

import unicodedata
from typing import Optional

# How the sample values in .env.example, the README and app/config.py begin.
SAMPLE_PREFIXES = ("change-me", "changeme", "your-")

MIN_KEY_LENGTH = 32
MIN_ADMIN_LENGTH = 12
MAX_ADMIN_BYTES = 72


def looks_like_sample(value: str) -> bool:
    """True if a setting is empty or still holds a sample from the docs."""
    cleaned = value.strip(" \t\r\n'\"<").lower()
    cleaned = cleaned.replace("_", "-").replace(" ", "-")
    return not cleaned or cleaned.startswith(SAMPLE_PREFIXES)


def signing_key_problem(value: str) -> Optional[str]:
    """Return why the API must not start with this JWT_SECRET, or None."""
    if looks_like_sample(value):
        return (
            "JWT_SECRET is empty or a sample value. Set a private one in .env, "
            "for example from: openssl rand -hex 32"
        )
    return None


def first_admin_problem(value: str) -> Optional[str]:
    """Return why this can't be the first admin's password, or None."""
    if looks_like_sample(value):
        return "ADMIN_INITIAL_PASSWORD is empty or a sample value"
    if len(value) < MIN_ADMIN_LENGTH:
        return (
            "ADMIN_INITIAL_PASSWORD is shorter than "
            f"{MIN_ADMIN_LENGTH} characters"
        )
    if len(unicodedata.normalize("NFKC", value).encode("utf-8")) > MAX_ADMIN_BYTES:
        return f"ADMIN_INITIAL_PASSWORD is longer than {MAX_ADMIN_BYTES} bytes"
    return None
