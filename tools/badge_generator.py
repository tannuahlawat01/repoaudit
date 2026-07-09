from tools.structure_analyzer import build_factsheet
from tools.repo_fetcher import build_repo_snapshot
from shared_schema import FactSheet
from urllib.parse import quote

def create_shield(label, value, color):
    """
    Create a shields.io badge URL.
    URL-encodes labels and values so spaces and special characters work.
    """
    label = quote(str(label))
    value = quote(str(value))

    return f"![{label}](https://img.shields.io/badge/{label}-{value}-{color})"


def generate_badges(factsheet: FactSheet) -> list[str]:
    """
    Convert FactSheet into simple markdown badges.
    """

    badges = []

    # Language badge
    if factsheet.language != "unknown":
        badges.append(f"🐍 Language: {factsheet.language}")

    # CI badge
    badges.append(
        "⚙️ CI: Enabled" if factsheet.has_ci else "⚙️ CI: Not Found"
    )

    # Tests badge
    badges.append(
        "🧪 Tests: Present" if factsheet.has_tests else "🧪 Tests: Not Found"
    )

    # Docker badge
    badges.append(
        "🐳 Docker: Yes" if factsheet.has_dockerfile else "🐳 Docker: No"
    )

    # Frameworks
    if factsheet.frameworks:
        badges.append(f"⚡ Frameworks: {', '.join(factsheet.frameworks)}")
    else:
        badges.append("⚡ Frameworks: None detected")

    # Dependencies count
    dep_count = len(factsheet.dependencies)
    badges.append(f"📦 Dependencies: {dep_count}")

    return badges

def generate_markdown_badges(factsheet: FactSheet) -> str:
    """
    Generate GitHub README markdown badges.
    """

    badges = []

    # Language
    badges.append(
        create_shield(
            "Language",
            factsheet.language,
            "blue"
        )
    )

    # CI
    badges.append(
        create_shield(
            "CI",
            "Enabled" if factsheet.has_ci else "Not Found",
            "brightgreen" if factsheet.has_ci else "red"
        )
    )

    # Tests
    badges.append(
        create_shield(
            "Tests",
            "Present" if factsheet.has_tests else "Missing",
            "brightgreen" if factsheet.has_tests else "red"
        )
    )

    # Docker
    badges.append(
        create_shield(
            "Docker",
            "Yes" if factsheet.has_dockerfile else "No",
            "blue" if factsheet.has_dockerfile else "lightgrey"
        )
    )

    # Dependency count
    badges.append(
        create_shield(
            "Dependencies",
            str(len(factsheet.dependencies)),
            "orange"
        )
    )

    return "\n".join(badges)


def print_badges(factsheet: FactSheet):
    """
    Pretty print badges in terminal.
    """

    badges = generate_badges(factsheet)

    print("\n===== PROJECT BADGES =====\n")
    for b in badges:
        print(b)


if __name__ == "__main__":

    repo_url = "https://github.com/psf/requests"

    snapshot = build_repo_snapshot(repo_url)
    fs = build_factsheet(repo_url, snapshot["files"])

    print_badges(fs)
    print("\n===== README BADGES =====\n")
    print(generate_markdown_badges(fs))