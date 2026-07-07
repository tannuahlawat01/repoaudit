from dataclasses import dataclass
from collections import Counter
from datetime import datetime
import os


@dataclass
class Finding:
    """
    Represents a single issue found during repository analysis.
    """
    title: str
    severity: str          # High, Medium, Low
    category: str           # Security, Documentation, Quality, Deployment
    description: str
    recommendation: str


def get_severity_icon(severity: str) -> str:
    """
    Return emoji based on severity level.
    """

    severity = severity.lower()

    if severity == "high":
        return "🔴"

    elif severity == "medium":
        return "🟡"

    elif severity == "low":
        return "🟢"

    return "⚪"


def generate_report(
        repo_url: str,
        score: int,
        findings: list[Finding]
) -> str:
    """
    Generate RepoAudit Markdown report.
    """

    severity_counts = Counter(
        finding.severity.capitalize()
        for finding in findings
    )

    report = []


    # -----------------------------
    # Header
    # -----------------------------

    report.append("# RepoAudit Report\n")

    report.append(
        f"**Repository:** {repo_url}\n"
    )

    report.append(
        f"**Generated:** "
        f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    )

    report.append("---\n")


    # -----------------------------
    # Executive Summary
    # -----------------------------

    report.append("## Executive Summary\n")

    report.append(
        f"This repository received an overall score of "
        f"**{score}/100**.\n"
    )

    report.append(
        f"A total of **{len(findings)}** findings were detected.\n"
    )

    report.append("---\n")


    # -----------------------------
    # Score
    # -----------------------------

    report.append("## Overall Score\n")

    report.append(
        f"**Score:** {score}/100\n"
    )

    report.append("---\n")


    # -----------------------------
    # Findings
    # -----------------------------

    report.append("## Findings\n")


    if not findings:

        report.append(
            "✅ No findings detected.\n"
        )

    else:

        for finding in findings:

            icon = get_severity_icon(
                finding.severity
            )

            report.append(
                f"### {icon} "
                f"{finding.severity.upper()} — "
                f"{finding.title}\n"
            )

            report.append(
                f"**Category:** {finding.category}\n"
            )

            report.append(
                f"**Description:** {finding.description}\n"
            )

            report.append(
                f"**Recommendation:** "
                f"{finding.recommendation}\n"
            )

            report.append("---\n")



    # -----------------------------
    # Suggested Fixes
    # -----------------------------

    report.append(
        "## Suggested Fixes\n"
    )


    if findings:

        for finding in findings:

            report.append(
                f"- {finding.recommendation}"
            )

    else:

        report.append(
            "No fixes required."
        )


    report.append("\n---\n")



    # -----------------------------
    # Priority Levels
    # -----------------------------

    report.append(
        "## Priority Levels\n"
    )


    report.append(
        "| Severity | Count |"
    )

    report.append(
        "|----------|------:|"
    )


    for level in ["High", "Medium", "Low"]:

        report.append(
            f"| {level} | "
            f"{severity_counts.get(level, 0)} |"
        )


    return "\n".join(report)



def save_report(
        report: str,
        filename: str = "reports/RepoAudit_Report.md"
):
    """
    Save generated markdown report.
    """

    folder = os.path.dirname(filename)

    if folder:
        os.makedirs(
            folder,
            exist_ok=True
        )


    with open(
        filename,
        "w",
        encoding="utf-8"
    ) as file:

        file.write(report)


    print(
        f"✅ Report saved as {filename}"
    )



# -----------------------------
# Local Testing
# -----------------------------

if __name__ == "__main__":


    demo_findings = [

        Finding(
            title="Missing Dockerfile",
            severity="High",
            category="Deployment",
            description="Repository has no Dockerfile.",
            recommendation="Create a Dockerfile."
        ),


        Finding(
            title="No README badges",
            severity="Low",
            category="Documentation",
            description="README lacks status badges.",
            recommendation="Add shields.io badges."
        ),


        Finding(
            title="No CI Pipeline",
            severity="Medium",
            category="DevOps",
            description="GitHub Actions workflow not found.",
            recommendation="Configure GitHub Actions."
        )

    ]


    report = generate_report(
        repo_url="https://github.com/psf/requests",
        score=82,
        findings=demo_findings
    )


    print(report)


    save_report(report)