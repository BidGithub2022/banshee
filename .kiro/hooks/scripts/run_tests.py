"""Kiro Stop hook: run the test suite when the agent finishes a turn.

Prints a one-line summary when tests pass (exit 0). On failure it prints the
end of the pytest output on stdout and stderr and exits 1, so the failure
reaches both the agent and the user.
"""
import subprocess
import sys

TAIL_LINES = 40


def main() -> int:
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider"],
        capture_output=True,
        text=True,
        errors="replace",
    )
    lines = (result.stdout + result.stderr).strip().splitlines()
    if result.returncode == 0:
        print(f"Tests passed: {lines[-1] if lines else 'no output'}")
        return 0
    report = "Tests failed after this turn:\n" + "\n".join(lines[-TAIL_LINES:])
    print(report)
    print(report, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
