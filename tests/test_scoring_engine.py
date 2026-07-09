from shared_schema import Finding, Priority
from tools.scoring_engine import run_scoring

findings = [
    Finding("DOC-01", "Documentation", "Docker mismatch", "Add docs", Priority.HIGH, 15),
    Finding("DOC-08", "Documentation", "No overview", "Add overview", Priority.HIGH, 10),
    Finding("TEST-01", "Testing", "No tests", "Add tests", Priority.HIGH, 120),
    Finding("SEC-REGEX-01", "Security", "Hardcoded AWS key", "Remove it", Priority.CRITICAL, 10),
    Finding("CODE-COMPLEX-01", "Code Quality", "High complexity", "Refactor", Priority.MEDIUM, 30),
]

result = run_scoring(findings)
print("Overall score:", result["overall_score"])
print("\nCategory breakdown:")
for category, score in result["category_scores"].items():
    print(f"  {category}: {score}")