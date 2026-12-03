"""Command-line adapter: read a message, print the score and reasons."""
import argparse
import sys
from typing import List, Optional

from banshee.adapters.check import check_message
from banshee.adapters.validate import MAX_MESSAGE_CHARS, InputError
from banshee.scoring import ScoreResult


def format_result(result: ScoreResult) -> str:
    lines = [f"Risk score: {result.score}/10 (estimate)"]
    if result.signals:
        lines.append("Signals:")
        lines.extend(
            f'  - {s.stage.value}: "{s.matched_text}" (+{s.weight})'
            for s in result.signals
        )
    else:
        lines.append("Signals: none")
    lines.append(f"Reason: {result.reason}")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="banshee", description="Estimate how scam-like a message looks."
    )
    parser.add_argument(
        "message", nargs="?", help="Message text. If omitted, read from stdin."
    )
    parser.add_argument(
        "--sender", help="Sender's phone number, checked against reported scams."
    )
    args = parser.parse_args(argv)

    # Read at most one char over the limit so oversize stdin is rejected cheaply.
    raw = args.message if args.message is not None else sys.stdin.read(MAX_MESSAGE_CHARS + 1)
    try:
        result = check_message(raw, args.sender)
    except InputError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print(format_result(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
