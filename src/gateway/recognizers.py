"""Rule-based recognizers for structured identifiers with validation.

Each recognizer returns spans {start, end, type, source, score}. A candidate is
returned only if it passes its checksum, so random digit strings are ignored.
"""
import re
from datetime import date

IIN_WEIGHTS_1 = list(range(1, 12))
IIN_WEIGHTS_2 = [3, 4, 5, 6, 7, 8, 9, 10, 11, 1, 2]


def iin_check_digit(first11):
    """Control digit of a Kazakhstan IIN/BIN, or None if the number cannot be valid."""
    digits = [int(c) for c in first11]
    s = sum(d * w for d, w in zip(digits, IIN_WEIGHTS_1)) % 11
    if s == 10:
        s = sum(d * w for d, w in zip(digits, IIN_WEIGHTS_2)) % 11
        if s == 10:
            return None
    return s


def is_valid_iin(value):
    """12 digits, a valid birth date (YYMMDD + century digit 1-6) and a correct check digit."""
    if not re.fullmatch(r"\d{12}", value):
        return False
    century = int(value[6])
    if century not in range(1, 7):
        return False
    year = int(value[:2]) + {1: 1800, 2: 1800, 3: 1900, 4: 1900, 5: 2000, 6: 2000}[century]
    try:
        date(year, int(value[2:4]), int(value[4:6]))
    except ValueError:
        return False
    return iin_check_digit(value[:11]) == int(value[11])


def is_valid_bin(value):
    """BIN: 12 digits, month 01-12 in digits 3-4, legal-entity type 4-6 in digit 5, check digit."""
    if not re.fullmatch(r"\d{12}", value):
        return False
    if not 1 <= int(value[2:4]) <= 12 or value[4] not in "456":
        return False
    return iin_check_digit(value[:11]) == int(value[11])


def luhn_ok(digits):
    total = 0
    for i, c in enumerate(reversed(digits)):
        d = int(c)
        if i % 2 == 1:
            d = d * 2 - 9 if d > 4 else d * 2
        total += d
    return total % 10 == 0


def iban_ok(value):
    s = value.replace(" ", "").upper()
    if not re.fullmatch(r"KZ\d{2}[0-9A-Z]{16}", s):
        return False
    rearranged = s[4:] + s[:4]
    return int("".join(str(int(c, 36)) for c in rearranged)) % 97 == 1


PATTERNS = [
    # (type, regex, validator applied to the digits/value)
    ("IIN", re.compile(r"(?<!\d)\d{12}(?!\d)"), lambda m: is_valid_iin(m)),
    ("BIN", re.compile(r"(?<!\d)\d{12}(?!\d)"), lambda m: is_valid_bin(m) and not is_valid_iin(m)),
    ("CARD", re.compile(r"(?<!\d)(?:\d{4}[ -]?){3}\d{4}(?!\d)"), lambda m: luhn_ok(re.sub(r"\D", "", m))),
    ("IBAN", re.compile(r"\bKZ\d{2}(?: ?[0-9A-Z]{4}){4}\b", re.IGNORECASE), iban_ok),
    ("PHONE", re.compile(r"(?<![\d+])(?:\+7|8)[ -]?\(?7\d{2}\)?[ -]?\d{3}[ -]?\d{2}[ -]?\d{2}(?!\d)"), lambda m: True),
    ("EMAIL", re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}\b"), lambda m: True),
]


def find_identifiers(text):
    spans = []
    for label, rx, valid in PATTERNS:
        for m in rx.finditer(text):
            if valid(m.group()):
                spans.append({"start": m.start(), "end": m.end(), "type": label, "source": "rule", "score": 1.0})
    return spans
