import re


EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_REGEX = re.compile(r"^[6-9]\d{9}$")


def is_valid_email(email):
    return bool(email and EMAIL_REGEX.match(email.strip()))


def is_valid_phone(phone):
    cleaned = re.sub(r"[\s\-+]", "", str(phone or ""))
    if cleaned.startswith("91") and len(cleaned) == 12:
        cleaned = cleaned[2:]
    return bool(PHONE_REGEX.match(cleaned))
