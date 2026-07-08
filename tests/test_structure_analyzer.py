from tools.structure_analyzer import (
    detect_primary_language,
    detect_frameworks,
    detect_docker,
    detect_ci,
    detect_tests,
    parse_readme_sections
)


def test_detect_primary_language():

    file_tree = {
        "main.py": "print('hello')",
        "app.py": "print('app')",
        "index.js": "console.log('hi')"
    }

    assert detect_primary_language(file_tree) == "Python"


def test_detect_frameworks():

    file_tree = {
        "requirements.txt": """
        fastapi
        uvicorn
        requests
        """
    }

    assert detect_frameworks(file_tree) == ["FastAPI"]


def test_detect_docker():

    file_tree = {
        "Dockerfile": "FROM python"
    }

    assert detect_docker(file_tree) is True


def test_detect_ci():

    file_tree = {
        ".github/workflows/test.yml": "pytest"
    }

    assert detect_ci(file_tree) is True


def test_detect_tests():

    file_tree = {
        "tests/test_app.py": "def test_app(): pass"
    }

    assert detect_tests(file_tree) is True


def test_parse_readme_sections():

    file_tree = {
        "README.md": """
        # Project

        ## Installation

        ## Usage
        """
    }

    assert parse_readme_sections(file_tree) == [
        "Installation",
        "Usage"
    ]