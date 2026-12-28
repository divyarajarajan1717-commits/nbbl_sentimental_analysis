"""Pattern-based masking of personal and payment identifiers.

This catches common formats only. It does NOT detect names or addresses.
"""

import re

# Order matters: the more specific patterns run first.
PATTERNS = [
    ("EMAIL", r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"),
    ("UPI_ID", r"\b[\w.-]{2,}@[A-Za-z]{2,}\b"),
    ("PAN", r"\b[A-Za-z]{5}\d{4}[A-Za-z]\b"),
    ("PHONE", r"(?<![\d])(?:\+91[\s-]?|91[\s-]|0)?[6-9]\d{4}[\s-]?\d{5}(?!\d)"),
    ("CARD", r"(?<!\d)(?:\d[ -]?){13,19}(?<![ -])(?!\d)"),
    ("AADHAAR", r"(?<!\d)\d{4}[ -]?\d{4}[ -]?\d{4}(?!\d)"),
    ("NUMBER", r"(?<!\d)\d{9,}(?!\d)"),
]


def mask_pii(text: str) -> str:
    for label, pattern in PATTERNS:
        text = re.sub(pattern, f"[{label}]", text)
    return text
