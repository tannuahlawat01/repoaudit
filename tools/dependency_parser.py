import json

def parse_requirements(content):
    """
    Parse requirements.txt and return clean dependency names only.
    """

    dependencies = []

    for line in content.splitlines():
        line = line.strip()

        # skip empty lines and comments
        if not line or line.startswith("#"):
            continue

        # skip editable installs and git installs
        if line.startswith("-e") or line.startswith("git+"):
            continue

        # remove extras like package[extra]
        if "[" in line:
            line = line.split("[")[0]

        # remove version specifiers
        for sep in ["==", ">=", "<=", "~=", ">", "<"]:
            if sep in line:
                line = line.split(sep)[0]
                break

        line = line.strip()

        if line:
            dependencies.append(line)

    return dependencies

def parse_package_json(content):
    """
    Parse package.json and return dependency names.
    """

    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        return []

    dependencies = []

    for section in ["dependencies", "devDependencies"]:

        if section in data:
            dependencies.extend(data[section].keys())

    return sorted(dependencies)


def parse_requirements_file(file_path):
    """
    Read requirements.txt file and return clean dependencies.
    """

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    return parse_requirements(content)

def extract_dependencies_from_files(files: dict) -> list[str]:
    """
    Extract dependencies from all possible requirement files.
    """

    all_deps = []

    for path, content in files.items():

        clean_path = path.lower().replace("\\", "/")

        if "requirements" in clean_path and clean_path.endswith(".txt"):
            all_deps.extend(parse_requirements(content))

        elif clean_path.endswith("package.json"):
             all_deps.extend(parse_package_json(content))

    # remove duplicates
    return sorted(set(all_deps))

if __name__ == "__main__":

    sample = """
fastapi==0.116.0
uvicorn>=0.30
pydantic
# comment
requests~=2.32
"""

    print("From string:", parse_requirements(sample))
    print("From file:", parse_requirements_file("requirements.txt"))

