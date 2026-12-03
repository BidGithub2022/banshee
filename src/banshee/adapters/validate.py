"""Input boundary: validate untrusted text before it reaches scoring."""
import re
import unicodedata

MAX_MESSAGE_CHARS = 10_000
_ALLOWED_CONTROL = {"\n", "\t"}
MAX_PHONE_CHARS = 32
_PHONE_CHARS = re.compile(r"\+?[\d\s().-]+")


class InputError(ValueError):
    """The input cannot be scored."""


def sanitize_message(text: object, max_chars: int = MAX_MESSAGE_CHARS) -> str:
    """Return text safe to score, or raise InputError.

    Rejects non-strings and over-long text (checked before any other work, to
    bound cost). Strips control characters except newline and tab.
    """
    if not isinstance(text, str):
        raise InputError("Message must be text.")
    if len(text) > max_chars:
        raise InputError(f"Message is too long (limit {max_chars} characters).")
    return "".join(
        ch
        for ch in text
        if ch in _ALLOWED_CONTROL or unicodedata.category(ch) != "Cc"
    )


def normalize_phone(raw: object) -> str:
    """Return a phone number as "+" and digits (E.164 style), or raise InputError.

    Ten digits, or eleven starting with 1, are read as North American (+1).
    Any other number must start with + and a country code.
    """
    if not isinstance(raw, str):
        raise InputError("Phone number must be text.")
    raw = raw.strip()
    if len(raw) > MAX_PHONE_CHARS:
        raise InputError("Phone number is too long.")
    if not _PHONE_CHARS.fullmatch(raw):
        raise InputError(
            "Phone number can only contain digits, spaces, dashes, dots, "
            "brackets and a leading +."
        )
    digits = re.sub(r"\D", "", raw)
    if not raw.startswith("+"):
        if len(digits) == 10:
            digits = "1" + digits
        elif not (len(digits) == 11 and digits.startswith("1")):
            raise InputError("Include the country code, for example +44 20 7946 0123.")
    if not 8 <= len(digits) <= 15:
        raise InputError("Phone number has the wrong number of digits.")
    return "+" + digits
