"""
tools/scoring_engine.py

Converts a flat list of Finding objects into a weighted score out of 100
across 7 categories. Deterministic — no LLM involved, fully explainable.

Formula:
    For each category, start at 100 and subtract a penalty per finding
    based on its priority, worst findings first, capped at
    MAX_PENALIZED_FINDINGS_PER_CATEGORY so the score reflects severity
    mix rather than raw finding count.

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

# Only the worst N findings per category count toward the score penalty.
# Without this, a mature codebase with many MINOR issues bottoms out at
# 0 identically to one with a few SEVERE issues — that's not an honest
# signal. Findings beyond this cap still appear in the report, they just
# stop dragging the score down further.
MAX_PENALIZED_FINDINGS_PER_CATEGORY = 6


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

        # Sort worst-first so the cap keeps the most severe findings
        # and only "forgives" the long tail of minor ones
        sorted_findings = sorted(
            category_findings,
            key=lambda f: PRIORITY_PENALTY.get(f.priority, 5),
            reverse=True,
        )
        penalized_findings = sorted_findings[:MAX_PENALIZED_FINDINGS_PER_CATEGORY]

        score = 100.0
        for finding in penalized_findings:
            score -= PRIORITY_PENALTY.get(finding.priority, 5)
        score = max(0.0, score)  # never go below 0

        # Critical-flag override for Security (design doc Section 6) —
        # checked against ALL findings, not just the penalized subset,
        # since even one critical issue anywhere should trigger the cap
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