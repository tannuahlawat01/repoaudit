"""
tools/report_generator.py

Generates a structured Markdown report from a list of shared_schema.Finding
objects and an overall score. Consumes the SAME Finding shape produced by
consistency_checker, code_analyzer, secret_scanner, and test_estimator —
no separate/invented Finding format.
"""

from collections import Counter
from datetime import datetime
import os

from shared_schema import Finding, Priority


def get_priority_icon(priority: Priority) -> str:
    """Return an emoji based on Priority enum value."""
    return {
        Priority.CRITICAL: "🔴",
        Priority.HIGH: "🟠",
        Priority.MEDIUM: "🟡",
        Priority.LOW: "🟢",
    }.get(priority, "⚪")


def generate_report(repo_url: str, score: float, findings: list[Finding]) -> str:
    """Generate the RepoAudit Markdown report from real Finding objects."""

    priority_counts = Counter(f.priority.value for f in findings)

    report = []

    # Header
    report.append("# RepoAudit Report\n")
    report.append(f"**Repository:** {repo_url}\n")
    report.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    report.append("---\n")

    # Executive Summary
    report.append("## Executive Summary\n")
    report.append(f"This repository received an overall score of **{score}/100**.\n")
    report.append(f"A total of **{len(findings)}** findings were detected.\n")
    report.append("---\n")

    # Score
    report.append("## Overall Score\n")
    report.append(f"**Score:** {score}/100\n")
    report.append("---\n")

    # Findings
    report.append("## Findings\n")
    if not findings:
        report.append("✅ No findings detected.\n")
    else:
        for finding in findings:
            icon = get_priority_icon(finding.priority)
            report.append(f"### {icon} {finding.priority.value.upper()} — [{finding.rule_id}] {finding.category}\n")
            report.append(f"**Issue:** {finding.message}\n")
            report.append(f"**Suggestion:** {finding.suggestion}\n")
            report.append(f"**Estimated fix time:** {finding.estimated_fix_minutes} min\n")
            report.append("---\n")

    # Suggested Fixes
    report.append("## Suggested Fixes\n")
    if findings:
        for finding in findings:
            report.append(f"- [{finding.rule_id}] {finding.suggestion}")
    else:
        report.append("No fixes required.")
    report.append("\n---\n")

    # Priority Levels
    report.append("## Priority Levels\n")
    report.append("| Priority | Count |")
    report.append("|----------|------:|")
    for level in [Priority.CRITICAL, Priority.HIGH, Priority.MEDIUM, Priority.LOW]:
        report.append(f"| {level.value} | {priority_counts.get(level.value, 0)} |")

    return "\n".join(report)


def save_report(report: str, filename: str = "reports/RepoAudit_Report.md"):
    """Save generated markdown report."""
    folder = os.path.dirname(filename)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(filename, "w", encoding="utf-8") as file:
        file.write(report)
    print(f"✅ Report saved as {filename}")


if __name__ == "__main__":
    demo_findings = [
        Finding(
            rule_id="DOC-01",
            category="Documentation",
            message="Dockerfile exists but README has no Docker section.",
            suggestion="Add a Docker section documenting build/run commands.",
            priority=Priority.HIGH,
            estimated_fix_minutes=15,
        ),
        Finding(
            rule_id="DOC-04",
            category="Documentation",
            message="CI workflow exists but no status badge in README.",
            suggestion="Add a CI status badge using shields.io.",
            priority=Priority.LOW,
            estimated_fix_minutes=5,
        ),
        Finding(
            rule_id="TEST-01",
            category="Testing",
            message="No test files detected.",
            suggestion="Add a basic test suite.",
            priority=Priority.HIGH,
            estimated_fix_minutes=120,
        ),
    ]

    report = generate_report(
        repo_url="https://github.com/psf/requests",
        score=72,
        findings=demo_findings,
    )

    print(report)
    save_report(report)