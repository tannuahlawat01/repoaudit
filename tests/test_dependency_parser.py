from tools.dependency_parser import (
    parse_requirements,
    parse_package_json,
    extract_dependencies_from_files
)


def test_parse_requirements():

    content = """
    fastapi==0.100.0
    uvicorn>=0.20
    requests
    # comment line
    """

    result = parse_requirements(content)

    assert result == [
        "fastapi",
        "uvicorn",
        "requests"
    ]


def test_extract_dependencies_from_requirements():

    file_tree = {
        "requirements.txt": """
        flask
        pytest
        requests
        """
    }

    result = extract_dependencies_from_files(file_tree)

    assert result == [
        "flask",
        "pytest",
        "requests"
    ]


def test_extract_dependencies_from_package_json():

    file_tree = {
        "package.json": """
        {
            "dependencies": {
                "react": "^18.0.0",
                "axios": "^1.0.0"
            }
        }
        """
    }

    result = extract_dependencies_from_files(file_tree)

    assert "react" in result
    assert "axios" in result