"""
shared_schema.py

The single data contract for RepoAudit.

Any tool that inspects a repository (repo_fetcher, structure_analyzer,
dependency_parser) must produce a FactSheet. Any tool that reasons about
a repository (consistency_checker, scoring_engine, the ReAct agent) must
consume one. Do not change this file without agreement from both
teammates — every downstream tool depends on these exact field names.
"""

from dataclasses import dataclass, field


@dataclass
class FactSheet:
    """A structured, factual summary of a single GitHub repository."""

    repo_url: str
    language: str = "unknown"
    frameworks: list[str] = field(default_factory=list)
    has_dockerfile: bool = False
    has_ci: bool = False
    has_tests: bool = False
    readme_sections: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
    file_tree: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Convert to a plain dict — useful for passing into the LLM prompt
        or serializing to JSON for the sample_repos.json test file."""
        return {
            "repo_url": self.repo_url,
            "language": self.language,
            "frameworks": self.frameworks,
            "has_dockerfile": self.has_dockerfile,
            "has_ci": self.has_ci,
            "has_tests": self.has_tests,
            "readme_sections": self.readme_sections,
            "dependencies": self.dependencies,
            "file_tree": self.file_tree,
        }


def make_empty_fact_sheet(repo_url: str) -> FactSheet:
    """Convenience factory — used for testing tools in isolation before
    the full pipeline (RepoFetcher -> StructureAnalyzer -> DependencyParser)
    is wired together."""
    return FactSheet(repo_url=repo_url)


from enum import Enum


class Priority(Enum):
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


@dataclass
class Finding:
    """A single issue detected by any checker (consistency, code quality,
    security, etc.). This is the common unit that flows into ScoringEngine
    and ReportGenerator."""

    rule_id: str          # e.g. "DOC-01"
    category: str         # e.g. "Documentation"
    message: str          # human-readable description of the issue
    suggestion: str       # actionable fix
    priority: Priority
    estimated_fix_minutes: int