from dataclasses import dataclass, field
from collections import Counter
from tools.repo_fetcher import build_repo_snapshot
from tools.dependency_parser import extract_dependencies_from_files
@dataclass
class FactSheet:
    repo_url: str
    language: str = "unknown"
    frameworks: list[str] = field(default_factory=list)
    has_dockerfile: bool = False
    has_ci: bool = False
    has_tests: bool = False
    readme_sections: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
    file_tree: dict = field(default_factory=dict)

def detect_primary_language(file_tree):
    """
    Detect the primary programming language
    based on file extensions.
    """

    extension_map = {
        ".py": "Python",
        ".js": "JavaScript",
        ".ts": "TypeScript",
        ".java": "Java",
        ".cpp": "C++",
        ".c": "C",
        ".go": "Go",
        ".rs": "Rust"
    }

    counter = Counter()

    for path in file_tree.keys():

        for extension, language in extension_map.items():

            if path.endswith(extension):
                counter[language] += 1

    if not counter:
        return "unknown"

    return counter.most_common(1)[0][0]   

def detect_frameworks(file_tree):
    """
    Detect common frameworks by scanning dependency files.
    """

    frameworks = set()

    framework_keywords = {
        "fastapi": "FastAPI",
        "streamlit": "Streamlit",
        "flask": "Flask",
        "django": "Django",
        "react": "React",
        "next": "Next.js",
        "express": "Express"
    }

    for path, content in file_tree.items():

        filename = path.lower()

        if filename.endswith("requirements.txt") or filename.endswith("package.json"):

            text = content.lower()

            for keyword, framework in framework_keywords.items():

                if keyword in text:
                    frameworks.add(framework)

    return sorted(frameworks) 

def detect_docker(file_tree):
    """
    Check whether the repository contains a Dockerfile.
    """

    for path in file_tree.keys():

        if path.endswith("Dockerfile"):
            return True

    return False

def detect_ci(file_tree):
    """
    Check whether GitHub Actions CI is configured.
    """

    for path in file_tree.keys():

        if path.startswith(".github/workflows/"):
            return True

    return False

def detect_tests(file_tree):
    """
    Check whether the repository contains test files or folders.
    """

    for path in file_tree.keys():

        path = path.lower()

        if (
            path.startswith("tests/")
            or path.startswith("test/")
            or "/tests/" in path
            or path.endswith("_test.py")
            or path.startswith("test_")
            or path.endswith("pytest.ini")
        ):
            return True

    return False

def parse_readme_sections(file_tree):
    """
    Extract section headings from README.md.
    """

    for path, content in file_tree.items():

        if path.lower().endswith("readme.md"):

            sections = []

            for line in content.splitlines():

                line = line.strip()

                if line.startswith("## "):
                    sections.append(line[3:])

            return sections

    return []

def build_factsheet(repo_url, file_tree):
    """
    Build the FactSheet from the repository structure.
    """

    

    deps = extract_dependencies_from_files(file_tree)

    return FactSheet(
        repo_url=repo_url,
        language=detect_primary_language(file_tree),
        frameworks=detect_frameworks(file_tree),
        has_dockerfile=detect_docker(file_tree),
        has_ci=detect_ci(file_tree),
        has_tests=detect_tests(file_tree),
        readme_sections=parse_readme_sections(file_tree),
        dependencies=deps,
        file_tree=file_tree
    )

if __name__ == "__main__":

    repo_url = repo_url = "https://github.com/psf/requests"

    snapshot = build_repo_snapshot(repo_url)
    print("Requested repo:", repo_url)
    print("Snapshot repo:", snapshot["repo"])

    factsheet = build_factsheet(
        repo_url,
        snapshot["files"]
    )

    print("\n===== FACT SHEET =====")
    print(f"Repository: {factsheet.repo_url}")
    print(f"Language: {factsheet.language}")
    print(f"Frameworks: {factsheet.frameworks}")
    print(f"Docker: {factsheet.has_dockerfile}")
    print(f"CI: {factsheet.has_ci}")
    print(f"Tests: {factsheet.has_tests}")
    print(f"README Sections: {factsheet.readme_sections}")
    print(f"Dependencies: {factsheet.dependencies}")
 