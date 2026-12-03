import pytest

from hookutil import git


@pytest.fixture
def repo(tmp_path):
    """A git repo with a clean first commit and a private-style identity."""
    path = tmp_path / "repo"
    path.mkdir()
    git(path, "init", "-q", "-b", "main")
    git(path, "config", "user.name", "Dev")
    git(path, "config", "user.email", "1+dev@users.noreply.github.com")
    (path / "README.md").write_text("hello\n")
    git(path, "add", "-A")
    git(path, "commit", "-q", "-m", "first")
    return path
