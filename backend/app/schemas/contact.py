"""Shared contact-field rules (feedback form, orders)."""

import re

# E.164: "+" and 8-15 digits. Spaces, dashes and brackets are stripped first.
_E164 = re.compile(r"^\+[1-9]\d{7,14}$")


def normalize_phone(v: str | None) -> str | None:
    if not v:
        return None
    v = re.sub(r"[\s\-()]", "", v)
    if not _E164.match(v):
        raise ValueError("phone must be in international format, e.g. +420123456789")
    return v
