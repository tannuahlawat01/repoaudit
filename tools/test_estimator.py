"""
tools/test_estimator.py

Estimates test coverage WITHOUT executing any code (a static auditor should
never run arbitrary code from a repo it didn't write — that's a security
risk). This is explicitly a proxy metric, not real coverage:

- Ratio of test files to source files
- Presence of test framework config (pytest.ini, pyproject.toml [tool.pytest])
- Whether any assertions actually exist in the test files found (a test file
  with zero assertions tests nothing meaningful — rule TEST-06 from the
  design doc)
"""

import re
from shared_schema import Finding, Priority

TEST_FILE_PATTERNS = (r"^test_.*\.py$", r".*_test\.py$")
CONFIG_FILE_NAMES = ("pytest.ini", "setup.cfg", "pyproject.toml", "tox.ini")


def is_test_file(filename: str) -> bool:
    """Checks if a filename matches common test file naming conventions.
    Expects a BASENAME (e.g. 'test_foo.py'), not a full path — the regex
    is anchored to the start of the string, so a path like
    'tests/test_foo.py' would never match without stripping the folder
    first (see estimate_test_ratio, which does this correctly)."""
    return any(re.match(pattern, filename) for pattern in TEST_FILE_PATTERNS)


def estimate_test_ratio(all_filenames: list[str]) -> dict:
    """Computes the test-file-to-source-file ratio from a flat list of
    filenames (expected to come from FactSheet.file_tree, flattened).
    Only counts .py files as 'source' to keep this simple for the MVP —
    a repo with only frontend JS won't be penalized unfairly by this
    specific function (though other rules may still flag it elsewhere)."""
    py_files = [f for f in all_filenames if f.endswith(".py")]
    # Match against the basename, not the full path — "tests/test_x.py"
    # must match the same as "test_x.py" would.
    test_files = [f for f in py_files if is_test_file(f.split("/")[-1])]
    source_files = [f for f in py_files if not is_test_file(f.split("/")[-1])]

    ratio = len(test_files) / len(source_files) if source_files else 0.0

    return {
        "test_file_count": len(test_files),
        "source_file_count": len(source_files),
        "ratio": ratio,
    }


def check_test_config_present(all_filenames: list[str]) -> bool:
    """Checks whether any recognized test-framework config file exists."""
    return any(config in all_filenames for config in CONFIG_FILE_NAMES)


def check_assertions_exist(test_file_contents: dict[str, str]) -> bool:
    """Given {filename: source_code} for test files, checks if ANY of them
    contain at least one assert statement or pytest.raises/assertRaises call.
    Catches the case of test files that exist but test nothing meaningful."""
    for content in test_file_contents.values():
        if re.search(r"\bassert\b", content) or "assertRaises" in content or "pytest.raises" in content:
            return True
    return False


def run_test_estimation(all_filenames: list[str], test_file_contents: dict[str, str] = None) -> list[Finding]:
    """Main entry point. test_file_contents is optional — if not provided
    (e.g. we only have the file tree, not file contents yet), we skip the
    assertion-quality check rather than fail."""
    findings = []
    stats = estimate_test_ratio(all_filenames)

    if stats["source_file_count"] > 0 and stats["test_file_count"] == 0:
        findings.append(Finding(
            rule_id="TEST-03",
            category="Testing",
            message=f"Found {stats['source_file_count']} source files but 0 test files.",
            suggestion="Add at least basic unit tests covering core functionality.",
            priority=Priority.HIGH,
            estimated_fix_minutes=120,
        ))
    elif stats["ratio"] < 0.3 and stats["source_file_count"] > 0:
        findings.append(Finding(
            rule_id="TEST-04",
            category="Testing",
            message=f"Low test-to-source file ratio ({stats['test_file_count']} test files for {stats['source_file_count']} source files).",
            suggestion="Consider adding more test coverage for untested modules.",
            priority=Priority.MEDIUM,
            estimated_fix_minutes=60,
        ))

    if stats["test_file_count"] > 0 and not check_test_config_present(all_filenames):
        findings.append(Finding(
            rule_id="TEST-05",
            category="Testing",
            message="Test files exist but no pytest/test framework config file was found.",
            suggestion="Add a pytest.ini or configure [tool.pytest] in pyproject.toml.",
            priority=Priority.LOW,
            estimated_fix_minutes=10,
        ))

    if test_file_contents and not check_assertions_exist(test_file_contents):
        findings.append(Finding(
            rule_id="TEST-06",
            category="Testing",
            message="Test files exist but contain no assertions — they may not be testing anything meaningful.",
            suggestion="Ensure test functions include assert statements or exception checks.",
            priority=Priority.HIGH,
            estimated_fix_minutes=30,
        ))

    return findings