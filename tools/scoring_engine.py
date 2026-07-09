"""
tools/scoring_engine.py

Converts a flat list of Finding objects into a weighted score out of 100
across 7 categories. Deterministic — no LLM involved, fully explainable.

Formula:
    For each category, start at 100 and subtract a penalty per finding
    based on its priority. Findings in categories not covered by our
    7 scored categories fall into a fallback "Code Quality" bucket
    rather than being silently dropped.

    overall_score = sum(category_score * category_weight) / 100
"""

from collections import defaultdict
from shared_schema import Finding, Priority

# Category weights — must sum to 100 (matches the design doc's formula)
CATEGORY_WEIGHTS = {
    "Documentation": 20,
    "Portfolio Readiness": 15,
    "Code Quality": 15,
    "Recruiter Impression": 15,
    "Architecture": 15,
    "Security": 10,
    "Testing": 10,
}

# How many points a single finding costs its category, by priority
PRIORITY_PENALTY = {
    Priority.CRITICAL: 40,
    Priority.HIGH: 20,
    Priority.MEDIUM: 10,
    Priority.LOW: 5,
}

# Security findings are capped at this max score if ANY critical issue
# exists — a single leaked secret shouldn't be diluted into a mediocre
# average by other passing checks (see design doc, Section 6)
SECURITY_CRITICAL_CAP = 30


def compute_category_scores(findings: list[Finding]) -> dict[str, float]:
    """Groups findings by category and computes each category's score.
    Categories with zero findings default to a perfect 100 — a category
    is only penalized for problems actually detected in it."""

    findings_by_category: dict[str, list[Finding]] = defaultdict(list)
    for finding in findings:
        # Fallback: any category name not in our 7 scored buckets gets
        # folded into Code Quality rather than silently ignored
        category = finding.category if finding.category in CATEGORY_WEIGHTS else "Code Quality"
        findings_by_category[category].append(finding)

    category_scores = {}
    for category in CATEGORY_WEIGHTS:
        category_findings = findings_by_category.get(category, [])
        score = 100.0
        for finding in category_findings:
            score -= PRIORITY_PENALTY.get(finding.priority, 5)
        score = max(0.0, score)  # never go below 0

        # Critical-flag override for Security (design doc Section 6)
        if category == "Security" and any(
            f.priority == Priority.CRITICAL for f in category_findings
        ):
            score = min(score, SECURITY_CRITICAL_CAP)

        category_scores[category] = round(score, 1)

    return category_scores


def compute_overall_score(category_scores: dict[str, float]) -> float:
    """Weighted sum across all categories, using CATEGORY_WEIGHTS."""
    total = sum(
        category_scores[category] * (weight / 100)
        for category, weight in CATEGORY_WEIGHTS.items()
    )
    return round(total, 1)


def run_scoring(findings: list[Finding]) -> dict:
    """Main entry point. Returns both the overall score and the per-category
    breakdown, so the report can show both (design doc Section 8)."""
    category_scores = compute_category_scores(findings)
    overall = compute_overall_score(category_scores)
    return {
        "overall_score": overall,
        "category_scores": category_scores,
    }