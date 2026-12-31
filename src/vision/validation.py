"""Business rules for the fictional Day 02 product line."""
import re

ALLOWED = frozenset({"A01", "A02", "A03"})


def validate(payload: str) -> tuple[str, str]:
    match = re.fullmatch(r"PROD:([A-Z][0-9]{2}):[0-9]{4}", payload)
    if not match:
        return "FAIL", "invalid_format"
    if match[1] not in ALLOWED:
        return "FAIL", "unknown_sku"
    return "PASS", ""
