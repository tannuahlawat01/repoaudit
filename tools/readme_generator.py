"""
tools/readme_generator.py

Generates a fact-grounded README rewrite. Deliberately splits extraction
from generation:

- Everything EXCEPT the project summary paragraph is built deterministically
  from FactSheet/Finding data — zero hallucination risk, since there's no
  LLM involved in these sections at all.
- The project summary is the ONLY LLM call, and it's constrained to
  summarize facts already extracted — never asked to invent features,
  tech stack details, or functionality not present in the FactSheet.
"""

import os
from groq import Groq
from dotenv import load_dotenv

from shared_schema import FactSheet, Finding, Priority
from tools.badge_generator import generate_markdown_badges

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


def generate_project_summary(fs: FactSheet) -> str:
    """The ONLY LLM call in this file. Strictly constrained to summarize
    facts already extracted — the prompt explicitly forbids inventing
    anything not present in the fact sheet."""

    prompt = f"""Write a 2-3 sentence project overview for a README, based
ONLY on these extracted facts. Do NOT invent features, functionality, or
technical details not listed here. If information is limited, keep the
summary brief and general rather than filling gaps with assumptions.

Facts:
- Primary language: {fs.language}
- Frameworks/technologies detected: {', '.join(fs.frameworks) or 'none detected'}
- Uses Docker: {fs.has_dockerfile}
- Has CI/CD: {fs.has_ci}
- Has tests: {fs.has_tests}
- Dependency count: {len(fs.dependencies)}

Write only the summary paragraph, no preamble, no headers."""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,  # low temperature — favor factual consistency over creativity
    )
    return response.choices[0].message.content.strip()


def generate_installation_section(fs: FactSheet) -> str:
    """Fully deterministic — built directly from detected dependencies
    and Docker presence, so instructions are guaranteed runnable rather
    than guessed by an LLM."""

    lines = ["## Installation\n"]

    if fs.has_dockerfile:
        lines.append("### Using Docker\n")
        lines.append("```bash\ndocker build -t app .\ndocker run app\n```\n")

    lines.append("### Manual Setup\n")
    if "package.json" in str(fs.file_tree.keys()) or any(
        d for d in fs.dependencies if not d[0].isupper()
    ) and fs.language == "JavaScript":
        lines.append("```bash\nnpm install\n```\n")
    else:
        lines.append("```bash\npip install -r requirements.txt\n```\n")

    return "\n".join(lines)


def generate_architecture_section(fs: FactSheet) -> str:
    """Deterministic — describes only what's actually detected, not a
    generic 'MVC architecture' boilerplate unless the structure reflects it."""

    lines = ["## Architecture\n"]
    lines.append(f"**Primary language:** {fs.language}\n")

    if fs.frameworks:
        lines.append(f"**Technologies:** {', '.join(fs.frameworks)}\n")

    if fs.has_dockerfile:
        lines.append("This project is containerized with Docker.\n")

    if fs.has_ci:
        lines.append("Continuous integration is configured via GitHub Actions.\n")

    return "\n".join(lines)


def generate_future_work_section(findings: list[Finding]) -> str:
    """Derived from the audit's OWN findings — but only categories that
    regenerating the README does NOT already resolve. Documentation
    findings are excluded here since the generated README itself
    addresses them; surfacing them as "future work" would be self-
    contradictory (telling the user to add a section that's right
    above this one)."""

    lines = ["## Future Work\n"]

    # Only Code Quality, Security, Testing, Architecture — NOT Documentation,
    # since this README generation already resolves documentation gaps
    actionable_categories = {"Code Quality", "Security", "Testing", "Architecture"}
    relevant = [
        f for f in findings
        if f.priority in (Priority.HIGH, Priority.CRITICAL)
        and f.category in actionable_categories
    ]

    if not relevant:
        lines.append("No major outstanding issues identified by the last audit.\n")
    else:
        seen_rule_ids = set()
        for finding in relevant:
            if finding.rule_id in seen_rule_ids:
                continue  # avoid repeating the same rule type multiple times
            seen_rule_ids.add(finding.rule_id)
            lines.append(f"- {finding.suggestion}")
            if len(seen_rule_ids) >= 5:
                break

    return "\n".join(lines)

def generate_contribution_section() -> str:
    """Templated, not LLM-generated — low risk, no value added by generation here."""
    return (
        "## Contributing\n\n"
        "Contributions are welcome. Please open an issue to discuss "
        "significant changes before submitting a pull request.\n"
    )


def generate_screenshots_section(fs: FactSheet) -> str:
    """If no screenshots directory is detected, insert a clearly marked
    TODO placeholder rather than fabricating an image reference."""
    has_screenshots = any(
        "screenshot" in path.lower() or "assets/images" in path.lower()
        for path in fs.file_tree.keys()
    )
    if has_screenshots:
        return "## Screenshots\n\n_See /screenshots directory._\n"
    return "## Screenshots\n\n<!-- TODO: add screenshot -->\n"


def generate_full_readme(repo_url: str, fs: FactSheet, findings: list[Finding], overall_score: float) -> str:
    """Assembles the complete README from all sections."""

    sections = []

    # Title (derived from repo URL, not invented)
    repo_name = repo_url.rstrip("/").split("/")[-1]
    sections.append(f"# {repo_name}\n")

    # Badges (fully deterministic, from badge_generator.py)
    sections.append(generate_markdown_badges(fs))
    sections.append("")

    # Summary (the one LLM call, constrained to facts)
    sections.append("## Overview\n")
    sections.append(generate_project_summary(fs))
    sections.append("")

    sections.append(generate_installation_section(fs))
    sections.append(generate_architecture_section(fs))
    sections.append(generate_screenshots_section(fs))
    sections.append(generate_future_work_section(findings))
    sections.append(generate_contribution_section())

    sections.append(f"\n---\n_This README was generated by RepoAudit. Last audit score: {overall_score}/100._")

    return "\n".join(sections)


if __name__ == "__main__":
    from tools.audit_pipeline import run_full_audit

    result = run_full_audit("https://github.com/psf/requests")

    readme = generate_full_readme(
        repo_url="https://github.com/psf/requests",
        fs=result["factsheet"],
        findings=result["findings"],
        overall_score=result["score"]["overall_score"],
    )

    print(readme)

    with open("reports/Generated_README.md", "w", encoding="utf-8") as f:
        f.write(readme)
    print("\n✅ Saved to reports/Generated_README.md")