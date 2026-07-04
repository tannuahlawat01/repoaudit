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

def rule_env_example_missing(fs: FactSheet) -> Finding | None:
    """DOC-05: .env usage implied by dependencies but no .env.example mentioned."""
    if "python-dotenv" in fs.dependencies and not any(
        "env" in section.lower() for section in fs.readme_sections
    ):
        return Finding(
            rule_id="DOC-05",
            category="Documentation",
            message="Environment variable usage detected but README doesn't explain .env setup.",
            suggestion="Add a section explaining required environment variables and reference a .env.example file.",
            priority=Priority.MEDIUM,
            estimated_fix_minutes=10,
        )
    return None


def rule_streamlit_no_run_instructions(fs: FactSheet) -> Finding | None:
    """DOC-06: Streamlit app detected but no run instructions in README."""
    if "Streamlit" in fs.frameworks and not any(
        "run" in section.lower() or "usage" in section.lower() for section in fs.readme_sections
    ):
        return Finding(
            rule_id="DOC-06",
            category="Documentation",
            message="Streamlit app detected but README has no 'Run' or 'Usage' section.",
            suggestion="Add a command like `streamlit run app.py` under a Usage section.",
            priority=Priority.HIGH,
            estimated_fix_minutes=5,
        )
    return None


def rule_license_not_mentioned(fs: FactSheet) -> Finding | None:
    """DOC-07: License-related dependency/file implied but not referenced."""
    if not any("license" in section.lower() for section in fs.readme_sections):
        return Finding(
            rule_id="DOC-07",
            category="Documentation",
            message="README doesn't mention a license.",
            suggestion="Add a License section, even if just 'MIT License, see LICENSE file'.",
            priority=Priority.LOW,
            estimated_fix_minutes=5,
        )
    return None


def rule_no_overview_section(fs: FactSheet) -> Finding | None:
    """DOC-08: README has no Overview/Introduction section at all."""
    if not any(
        s.lower() in ("overview", "introduction", "about") for s in fs.readme_sections
    ):
        return Finding(
            rule_id="DOC-08",
            category="Documentation",
            message="README has no Overview/Introduction section explaining what the project does.",
            suggestion="Add a 2-3 sentence Overview section at the top of the README.",
            priority=Priority.HIGH,
            estimated_fix_minutes=10,
        )
    return None


def rule_no_demo_or_screenshots(fs: FactSheet) -> Finding | None:
    """PORT-01: No demo link or screenshots section — hurts recruiter impression."""
    if not any(
        s.lower() in ("demo", "screenshots", "live demo") for s in fs.readme_sections
    ):
        return Finding(
            rule_id="PORT-01",
            category="Portfolio Readiness",
            message="No demo link or screenshots section found.",
            suggestion="Add a 'Demo' section with a live link or screenshots if available.",
            priority=Priority.MEDIUM,
            estimated_fix_minutes=15,
        )
    return None


def rule_ci_exists_no_tests(fs: FactSheet) -> Finding | None:
    """TEST-02: CI is configured but there are no tests for it to run."""
    if fs.has_ci and not fs.has_tests:
        return Finding(
            rule_id="TEST-02",
            category="Testing",
            message="CI workflow exists but no test files were found for it to execute.",
            suggestion="Add tests so the CI pipeline is actually validating something.",
            priority=Priority.MEDIUM,
            estimated_fix_minutes=60,
        )
    return None


def rule_no_gitignore_implied(fs: FactSheet) -> Finding | None:
    """SEC-01: No dependency management hygiene section (proxy check)."""
    if fs.dependencies and "gitignore" not in [s.lower() for s in fs.readme_sections]:
        # Note: this is a soft/informational check since .gitignore presence
        # itself should ideally come from FactSheet.file_tree, not README sections.
        # Keeping this simple for MVP scope.
        return None  # placeholder — see note below
    return None


def rule_multiple_frameworks_no_architecture(fs: FactSheet) -> Finding | None:
    """ARCH-01: Multiple frameworks/technologies used but no Architecture section."""
    if len(fs.frameworks) >= 2 and not any(
        "architecture" in s.lower() for s in fs.readme_sections
    ):
        return Finding(
            rule_id="ARCH-01",
            category="Architecture",
            message=f"Multiple technologies detected ({', '.join(fs.frameworks)}) but no Architecture section explains how they fit together.",
            suggestion="Add an Architecture section briefly describing how the components interact.",
            priority=Priority.MEDIUM,
            estimated_fix_minutes=20,
        )
    return None


def rule_dependencies_but_no_python_version(fs: FactSheet) -> Finding | None:
    """SETUP-01: Dependencies declared but no Python/language version specified."""
    if fs.dependencies and not any(
        "python" in s.lower() or "version" in s.lower() or "requirement" in s.lower()
        for s in fs.readme_sections
    ):
        return Finding(
            rule_id="SETUP-01",
            category="Documentation",
            message="Dependencies are listed but no required Python/runtime version is specified.",
            suggestion="Specify the required Python version (e.g. 'Requires Python 3.10+') in the Installation section.",
            priority=Priority.LOW,
            estimated_fix_minutes=5,
        )
    return None


def rule_no_contribution_guide(fs: FactSheet) -> Finding | None:
    """DOC-09: No contribution guidelines section."""
    if not any(
        "contribut" in s.lower() for s in fs.readme_sections
    ):
        return Finding(
            rule_id="DOC-09",
            category="Documentation",
            message="No Contributing section found.",
            suggestion="Add a short Contributing section, even if just 'PRs welcome, see issues tab'.",
            priority=Priority.LOW,
            estimated_fix_minutes=5,
        )
    return None

# Registry of all active rules — add new rule functions here as you write them
ALL_RULES = [
    rule_docker_no_section,
    rule_fastapi_no_swagger_mention,
    rule_dependencies_no_install_section,
    rule_ci_no_badge,
    rule_no_tests_at_all,
    rule_env_example_missing,
    rule_streamlit_no_run_instructions,
    rule_license_not_mentioned,
    rule_no_overview_section,
    rule_no_demo_or_screenshots,
    rule_ci_exists_no_tests,
    rule_multiple_frameworks_no_architecture,
    rule_dependencies_but_no_python_version,
    rule_no_contribution_guide,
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