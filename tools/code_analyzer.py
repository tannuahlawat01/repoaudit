"""
tools/code_analyzer.py

Wraps radon (complexity, maintainability) and vulture (dead code) to
produce structured Findings about code quality — feeds into ScoringEngine
alongside consistency_checker's documentation findings.
"""

import subprocess
import json
from radon.complexity import cc_visit
from radon.metrics import mi_visit
from shared_schema import Finding, Priority


def analyze_complexity(file_path: str, source_code: str) -> list[Finding]:
    """Runs radon's cyclomatic complexity check on a single file's source.
    Flags any function with complexity above 10 (a common industry threshold
    for 'this function is doing too much and should be split up')."""
    findings = []
    try:
        blocks = cc_visit(source_code)
    except SyntaxError:
        # Failure case: file has invalid Python syntax, can't be analyzed
        return [Finding(
            rule_id="CODE-SYNTAX-ERR",
            category="Code Quality",
            message=f"{file_path} could not be parsed (syntax error).",
            suggestion="Fix syntax errors before code quality can be assessed.",
            priority=Priority.HIGH,
            estimated_fix_minutes=15,
        )]

    for block in blocks:
        if block.complexity > 10:
            findings.append(Finding(
                rule_id="CODE-COMPLEX-01",
                category="Code Quality",
                message=f"Function '{block.name}' in {file_path} has cyclomatic complexity {block.complexity} (threshold: 10).",
                suggestion=f"Consider breaking '{block.name}' into smaller functions.",
                priority=Priority.MEDIUM,
                estimated_fix_minutes=30,
            ))
    return findings


def analyze_maintainability(file_path: str, source_code: str) -> Finding | None:
    """Runs radon's Maintainability Index. Scores below 65 are considered
    'difficult to maintain' by radon's own convention (A/B/C rank system)."""
    try:
        mi_score = mi_visit(source_code, multi=True)
    except SyntaxError:
        return None  # already caught by analyze_complexity, avoid duplicate finding

    if mi_score < 65:
        return Finding(
            rule_id="CODE-MAINT-01",
            category="Code Quality",
            message=f"{file_path} has a low Maintainability Index ({mi_score:.1f}/100).",
            suggestion="Reduce complexity and increase documentation to improve maintainability.",
            priority=Priority.MEDIUM,
            estimated_fix_minutes=45,
        )
    return None


def analyze_dead_code(repo_path: str) -> list[Finding]:
    """Runs vulture as a subprocess against the whole repo directory.
    Failure case: vulture requires actual files on disk, not just strings
    in memory — so this function expects repo_path to be a real local path
    (e.g. after RepoFetcher clones/downloads the repo locally)."""
    findings = []
    try:
        result = subprocess.run(
            ["vulture", repo_path, "--min-confidence", "80"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        lines = result.stdout.strip().split("\n")
        for line in lines:
            if line.strip():
                findings.append(Finding(
                    rule_id="CODE-DEAD-01",
                    category="Code Quality",
                    message=f"Possible dead code: {line.strip()}",
                    suggestion="Remove unused code or confirm it's actually needed (e.g. for a public API).",
                    priority=Priority.LOW,
                    estimated_fix_minutes=5,
                ))
    except FileNotFoundError:
        # Failure case: vulture not installed or not on PATH
        print("Warning: vulture not found — skipping dead code analysis.")
    except subprocess.TimeoutExpired:
        # Failure case: repo too large, analysis took too long
        print("Warning: vulture timed out — repo may be too large for this check.")

    return findings


def run_code_quality_checks(file_path: str, source_code: str) -> list[Finding]:
    """Convenience function: runs complexity + maintainability checks on a
    single file's source code (dead code check runs separately on a repo
    path, not per-file, since vulture needs the whole directory context)."""
    findings = analyze_complexity(file_path, source_code)
    mi_finding = analyze_maintainability(file_path, source_code)
    if mi_finding:
        findings.append(mi_finding)
    return findings