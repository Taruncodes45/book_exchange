"""Domain validators for ISBN-10 and ISBN-13 formats."""

import re
from django.core.exceptions import ValidationError


def normalize_isbn(value):
    """Strip hyphens and spaces and uppercase trailing X."""
    return re.sub(r'[\s-]+', '', (value or '').strip()).upper()


def is_valid_isbn10(code):
    """Validate 10-character ISBN-10 using modulo-11 checksum."""
    if len(code) != 10 or not re.match(r'^\d{9}[\dX]$', code):
        return False
    total = 0
    for idx, ch in enumerate(code):
        digit = 10 if ch == 'X' else int(ch)
        total += (10 - idx) * digit
    return total % 11 == 0


def is_valid_isbn13(code):
    """Validate 13-digit ISBN-13 (978/979 prefix) using modulo-10 checksum."""
    if len(code) != 13 or not code.isdigit() or not code.startswith(('978', '979')):
        return False
    total = sum(int(ch) * (1 if idx % 2 == 0 else 3) for idx, ch in enumerate(code))
    return total % 10 == 0


def validate_isbn(value):
    """Validate that value is a syntactically and mathematically valid ISBN-10 or ISBN-13."""
    normalized = normalize_isbn(value)
    if not (is_valid_isbn10(normalized) or is_valid_isbn13(normalized)):
        raise ValidationError(
            'Enter a valid ISBN-10 or ISBN-13 (e.g., 978-0-13-468599-1 or 0134685997).'
        )
