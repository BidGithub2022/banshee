"""Input boundary: validate untrusted text before it reaches scoring."""
import unicodedata

MAX_MESSAGE_CHARS = 10_000
_ALLOWED_CONTROL = {"\n", "\t"}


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
