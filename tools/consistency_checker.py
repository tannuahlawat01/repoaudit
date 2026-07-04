"""
tools/consistency_checker.py

The core differentiator of RepoAudit: checks whether a repository's
documentation (README) accurately reflects what's actually in the repo
(code, config, CI, containerization).

Each rule is an independent function: (FactSheet) -> Finding | None.
This keeps rules testable in isolation and safe to add to without
breaking existing ones.
"""

from shared_schema import FactSheet, Finding, Priority


def rule_docker_no_section(fs: FactSheet) -> Finding | None:
    """DOC-01: Dockerfile exists but README has no Docker section."""
    if fs.has_dockerfile and not any(
        "docker" in section.lower() for section in fs.readme_sections
    ):
        return Finding(
            rule_id="DOC-01",
            category="Documentation",
            message="Dockerfile exists but README has no Docker/Containerization section.",
            suggestion="Add a 'Docker' section documenting `docker build` and `docker run` commands.",
            priority=Priority.HIGH,
            estimated_fix_minutes=15,
        )
    return None


def rule_fastapi_no_swagger_mention(fs: FactSheet) -> Finding | None:
    """DOC-02: FastAPI detected but README never mentions API docs/Swagger."""
    if "FastAPI" in fs.frameworks and not any(
        "api" in section.lower() or "docs" in section.lower() or "swagger" in section.lower()
        for section in fs.readme_sections
    ):
        return Finding(
            rule_id="DOC-02",
            category="Documentation",
            message="FastAPI detected but README doesn't mention the auto-generated /docs endpoint.",
            suggestion="Add a note that Swagger UI is available at /docs once the server is running.",
            priority=Priority.MEDIUM,
            estimated_fix_minutes=5,
        )
    return None


def rule_dependencies_no_install_section(fs: FactSheet) -> Finding | None:
    """DOC-03: Dependencies exist but README has no Installation section."""
    if fs.dependencies and not any(
        "install" in section.lower() for section in fs.readme_sections
    ):
        return Finding(
            rule_id="DOC-03",
            category="Documentation",
            message="Dependencies are declared but README has no Installation section.",
            suggestion="Add an 'Installation' section with the exact pip/npm install command.",
            priority=Priority.HIGH,
            estimated_fix_minutes=10,
        )
    return None


def rule_ci_no_badge(fs: FactSheet) -> Finding | None:
    """DOC-04: CI workflow exists but no badge referenced in README sections."""
    if fs.has_ci and not any(
        "badge" in section.lower() or "build" in section.lower() or "status" in section.lower()
        for section in fs.readme_sections
    ):
        return Finding(
            rule_id="DOC-04",
            category="Documentation",
            message="CI workflow exists but no status badge appears in the README.",
            suggestion="Add a CI status badge at the top of the README using shields.io.",
            priority=Priority.LOW,
            estimated_fix_minutes=5,
        )
    return None


def rule_no_tests_at_all(fs: FactSheet) -> Finding | None:
    """TEST-01: No tests detected anywhere in the repo."""
    if not fs.has_tests:
        return Finding(
            rule_id="TEST-01",
            category="Testing",
            message="No test files detected in the repository.",
            suggestion="Add at least a basic test suite covering core functionality.",
            priority=Priority.HIGH,
            estimated_fix_minutes=120,
        )
    return None


# Registry of all active rules — add new rule functions here as you write them
ALL_RULES = [
    rule_docker_no_section,
    rule_fastapi_no_swagger_mention,
    rule_dependencies_no_install_section,
    rule_ci_no_badge,
    rule_no_tests_at_all,
]


def run_consistency_checks(fs: FactSheet) -> list[Finding]:
    """Runs every registered rule against a FactSheet, returns all findings
    (rules that returned None are simply omitted — no finding = repo passed)."""
    findings = []
    for rule in ALL_RULES:
        result = rule(fs)
        if result is not None:
            findings.append(result)
    return findings