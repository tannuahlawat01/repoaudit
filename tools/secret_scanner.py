"""
tools/secret_scanner.py

Detects likely hardcoded secrets in source code using two techniques:
1. Regex patterns for known secret formats (AWS, GitHub tokens, generic keys)
2. Shannon entropy scoring for unlabeled high-randomness strings

Failure case to be aware of: entropy-based detection has a known false-positive
rate on things like hashes, UUIDs, and base64-encoded non-secret data. This is
flagged in the design doc and in the report we generate — we don't overclaim
precision here.
"""

import re
import math
from shared_schema import Finding, Priority

# Known secret format patterns
SECRET_PATTERNS = {
    "AWS Access Key": r"AKIA[0-9A-Z]{16}",
    "GitHub Token": r"gh[pousr]_[A-Za-z0-9]{36,}",
    "Generic API Key Assignment": r"(?i)(api_key|apikey|secret_key|access_token)\s*=\s*['\"][A-Za-z0-9_\-]{16,}['\"]",
}

ENTROPY_THRESHOLD = 4.0  # empirically, random secrets tend to score above this
MIN_STRING_LENGTH = 16   # ignore short strings — too many false positives below this


def shannon_entropy(s: str) -> float:
    """Calculates Shannon entropy of a string. Higher = more random-looking.
    Formula: -sum(p(x) * log2(p(x))) for each unique character x."""
    if not s:
        return 0.0
    entropy = 0.0
    length = len(s)
    for char in set(s):
        p_x = s.count(char) / length
        entropy -= p_x * math.log2(p_x)
    return entropy


def scan_regex_patterns(file_path: str, source_code: str) -> list[Finding]:
    """Checks source code against known secret format patterns."""
    findings = []
    for secret_type, pattern in SECRET_PATTERNS.items():
        matches = re.findall(pattern, source_code)
        for match in matches:
            findings.append(Finding(
                rule_id="SEC-REGEX-01",
                category="Security",
                message=f"Possible {secret_type} found in {file_path}.",
                suggestion=f"Remove the hardcoded {secret_type} and use an environment variable instead.",
                priority=Priority.CRITICAL,
                estimated_fix_minutes=10,
            ))
    return findings


def scan_entropy(file_path: str, source_code: str) -> list[Finding]:
    """Checks string literals in source code for high-entropy (likely secret)
    values that don't match a known format pattern. Extracts quoted string
    literals via regex rather than full AST parsing, to keep this simple
    and language-agnostic-ish (works even on partially-invalid syntax)."""
    findings = []
    string_literals = re.findall(r"""['"]([A-Za-z0-9_\-\/+=]{16,})['"]""", source_code)

    for literal in string_literals:
        if len(literal) < MIN_STRING_LENGTH:
            continue
        entropy = shannon_entropy(literal)
        if entropy > ENTROPY_THRESHOLD:
            findings.append(Finding(
                rule_id="SEC-ENTROPY-01",
                category="Security",
                message=f"High-entropy string found in {file_path} (entropy: {entropy:.2f}) — possible unlabeled secret.",
                suggestion="Verify this isn't a hardcoded secret. If it is, move it to an environment variable.",
                priority=Priority.HIGH,
                estimated_fix_minutes=10,
            ))
    return findings


def run_secret_scan(file_path: str, source_code: str) -> list[Finding]:
    """Runs both detection methods and combines results. Note: this can
    produce duplicate-feeling findings if a known-pattern secret is ALSO
    high entropy (likely) — acceptable for MVP, could de-duplicate later
    by tracking matched spans if it becomes noisy in practice."""
    findings = scan_regex_patterns(file_path, source_code)
    findings.extend(scan_entropy(file_path, source_code))
    return findings