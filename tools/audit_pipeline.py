"""
tools/audit_pipeline.py

The real end-to-end orchestrator. Ties together every tool built so far:
RepoFetcher -> StructureAnalyzer -> DependencyParser -> FactSheet
                                                            |
        ConsistencyChecker + CodeAnalyzer + SecretScanner + TestEstimator
                                                            |
                                                     ScoringEngine
                                                            |
                                          BadgeGenerator + ReportGenerator

This is the single function the ReAct agent (and later the Streamlit UI)
calls to run a complete audit.
"""

from tools.repo_fetcher import build_repo_snapshot, fetch_repo_metadata
from tools.structure_analyzer import build_factsheet
from tools.dependency_parser import extract_dependencies_from_files
from tools.consistency_checker import run_consistency_checks
from tools.code_analyzer import run_code_quality_checks
from tools.secret_scanner import run_secret_scan
from tools.test_estimator import run_test_estimation, is_test_file
from tools.scoring_engine import run_scoring
from tools.badge_generator import generate_markdown_badges
from tools.report_generator import generate_report, save_report


def run_full_audit(repo_url: str) -> dict:
    """Runs the complete RepoAudit pipeline against a real GitHub repo URL.
    Returns a dict with the factsheet, all findings, the score breakdown,
    badges, and the final markdown report."""

    # 1. Fetch + structure
    snapshot = build_repo_snapshot(repo_url)
    metadata = fetch_repo_metadata(repo_url)
    factsheet = build_factsheet(repo_url, snapshot["files"])

    all_findings = []

    # 2. Consistency checks (operate on the whole FactSheet)
    all_findings.extend(run_consistency_checks(factsheet))

    # 3. Code quality + secret scanning (operate per-file, Python files only
    #    for code_analyzer since radon/vulture are Python-specific tools)
    test_file_contents = {}
    for path, content in factsheet.file_tree.items():
        if path.endswith(".py"):
            all_findings.extend(run_code_quality_checks(path, content))
        # Secret scanning applies to any text file, not just Python
        all_findings.extend(run_secret_scan(path, content))

        if is_test_file(path.split("/")[-1]):
            test_file_contents[path] = content

    # 4. Test coverage estimation (needs the full filename list + test contents)
    all_filenames = list(factsheet.file_tree.keys())
    all_findings.extend(run_test_estimation(all_filenames, test_file_contents))

    # 5. Score everything
    scoring_result = run_scoring(all_findings)

    # 6. Badges + report
    badges = generate_markdown_badges(factsheet)
    report = generate_report(repo_url, scoring_result["overall_score"], all_findings)

    return {
        "factsheet": factsheet,
        "findings": all_findings,
        "score": scoring_result,
        "badges": badges,
        "report": report,
        "metadata": metadata,
    }


if __name__ == "__main__":
    result = run_full_audit("https://github.com/psf/requests")

    print(f"\n=== AUDIT COMPLETE ===")
    print(f"Overall Score: {result['score']['overall_score']}/100")
    print(f"\nCategory Breakdown:")
    for category, score in result["score"]["category_scores"].items():
        print(f"  {category}: {score}")
    print(f"\nTotal Findings: {len(result['findings'])}")
    for f in result["findings"][:10]:
        print(f"  [{f.rule_id}] {f.priority.value} — {f.message}")

    print(f"\n=== BADGES ===")
    print(result["badges"])

    save_report(result["report"])