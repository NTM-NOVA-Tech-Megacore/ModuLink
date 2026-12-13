"""Validation helpers for public component and endpoint identifiers."""

import re

from .errors import ProjectConfigurationError

_NAME_PATTERN = re.compile(r"^[a-z][a-z0-9_-]*$")


def validate_name(value: str, kind: str) -> str:
    if not isinstance(value, str) or not _NAME_PATTERN.fullmatch(value):
        raise ProjectConfigurationError(
            f"Invalid {kind} name {value!r}; use lowercase letters, digits, "
            "hyphens, or underscores, starting with a letter."
        )
    return value
