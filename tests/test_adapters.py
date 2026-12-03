import io

import pytest

from banshee.adapters.cli import main
from banshee.adapters.validate import MAX_MESSAGE_CHARS, InputError, sanitize_message


@pytest.mark.parametrize("bad", [None, 123, b"bytes", ["x"]])
def test_non_string_rejected(bad):
    with pytest.raises(InputError):
        sanitize_message(bad)


def test_oversize_rejected_and_limit_accepted():
    with pytest.raises(InputError):
        sanitize_message("a" * (MAX_MESSAGE_CHARS + 1))
    assert len(sanitize_message("a" * MAX_MESSAGE_CHARS)) == MAX_MESSAGE_CHARS


def test_control_characters_stripped_but_newline_and_tab_kept():
    assert sanitize_message("a\x00b\x07c\x1bd\re\nf\tg") == "abcde\nf\tg"


def test_cli_argument(capsys):
    assert main(["Send a gift card"]) == 0
    out = capsys.readouterr().out
    assert "Risk score: 4/10" in out
    assert "payment" in out and "can be wrong" in out


def test_cli_stdin(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", io.StringIO("Hello there"))
    assert main([]) == 0
    assert "Risk score: 0/10" in capsys.readouterr().out


def test_cli_oversize_stdin_rejected(monkeypatch, capsys):
    monkeypatch.setattr("sys.stdin", io.StringIO("a" * (MAX_MESSAGE_CHARS + 50)))
    assert main([]) == 2
    assert "too long" in capsys.readouterr().err


def test_cli_sender_flag(demo_db, capsys):
    assert main(["--sender", "+1 202 555 0143", "Please call me back"]) == 0
    out = capsys.readouterr().out
    assert "Risk score: 4/10" in out and "reputation" in out


def test_cli_bad_sender(capsys):
    assert main(["--sender", "abc", "hello"]) == 2
    assert "Phone number" in capsys.readouterr().err
