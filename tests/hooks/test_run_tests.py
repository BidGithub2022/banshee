from hookutil import run_script


def test_passing_suite_reports_summary(tmp_path):
    (tmp_path / "test_ok.py").write_text("def test_ok():\n    assert True\n")
    result = run_script("run_tests.py", "{}", tmp_path)
    assert result.returncode == 0
    assert result.stdout.startswith("Tests passed:") and "1 passed" in result.stdout


def test_failing_suite_reports_failure(tmp_path):
    (tmp_path / "test_bad.py").write_text("def test_bad():\n    assert 1 == 2\n")
    result = run_script("run_tests.py", "{}", tmp_path)
    assert result.returncode == 1
    assert "Tests failed" in result.stdout and "Tests failed" in result.stderr
    assert "test_bad" in result.stdout
