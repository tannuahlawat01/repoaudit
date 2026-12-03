import os
import requests


def get_token():
    """
    Reads the GitHub token lazily (at call time, not import time) from
    Streamlit secrets first, then the environment / .env file. Returns ""
    if none is configured, so callers can skip the Authorization header
    instead of sending the literal string "token None" (which GitHub
    rejects with 401, even for public repos).
    """
    token = None
    try:
        import streamlit as st
        token = st.secrets.get("GITHUB_TOKEN")
    except Exception:
        pass
    if not token:
        try:
            from dotenv import load_dotenv
            load_dotenv()
        except Exception:
            pass
        token = os.getenv("GITHUB_TOKEN")
    return (token or "").strip().strip("\"'")


def gh_get(url, accept="application/vnd.github+json"):
    """
    GET with optional auth. If the token is rejected (401: expired,
    revoked, or mistyped), retry once without it -- public repos work
    unauthenticated, just with a lower rate limit (60 requests/hour).
    """
    headers = {"Accept": accept}
    token = get_token()
    if token:
        headers["Authorization"] = f"token {token}"

    response = requests.get(url, headers=headers, timeout=10)

    if response.status_code == 401 and token:
        headers.pop("Authorization")
        response = requests.get(url, headers=headers, timeout=10)

    return response


IGNORE_DIRS = {
    ".git",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    "dist",
    "build"
}
IMPORTANT_FILES = {
    "README.md",
    "requirements.txt",
    "package.json",
    "pyproject.toml",
    "Dockerfile",
    "docker-compose.yml"
}
IMPORTANT_EXTENSIONS = {
    ".py",
    ".js",
    ".ts",
    ".java",
    ".cpp",
    ".c",
    ".go",
    ".rs",
    ".yml",
    ".yaml"
}

def parse_github_url(url):
    url = url.replace("https://github.com/", "").strip("/")
    owner, repo = url.split("/")
    return owner, repo

def fetch_repo_contents(owner, repo, path=""):

    url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"

    response = gh_get(url)

    if response.status_code == 403 and "rate limit" in response.text.lower():
        raise RuntimeError(
            "GitHub API rate limit reached. Add a valid GITHUB_TOKEN "
            "(app secrets) or try again later."
        )

    response.raise_for_status()

    return response.json()


def fetch_file_content(download_url):
    res = gh_get(download_url, accept="*/*")
    res.raise_for_status()
    return res.text


def should_download_file(path):

    filename = path.split("/")[-1]

    if filename in IMPORTANT_FILES:
        return True

    for ext in IMPORTANT_EXTENSIONS:
        if path.endswith(ext):
            return True

    return False

def build_repo_snapshot(url):
    owner, repo = parse_github_url(url)

    snapshot = {
    "repo": f"{owner}/{repo}",
    "structure": [],
    "files": {}
}

    

    def walk(path=""):
        print("Scanning:", path)
        items = fetch_repo_contents(owner, repo, path)

        if isinstance(items, dict) and items.get("message"):
            return

        for item in items:
            if item["type"] == "dir" and item["name"] in IGNORE_DIRS:
                continue
            snapshot["structure"].append({
                "path": item["path"],
                "type": item["type"]
            })
            if item["type"] == "file":

                if should_download_file(item["path"]):
                  
                   if item.get("download_url"):
                    snapshot["files"][item["path"]] = fetch_file_content(
                    item["download_url"]
                     )
            

            if item["type"] == "dir":
                walk(item["path"])

    walk()

    return snapshot

if __name__ == "__main__":
    url = "https://github.com/psf/requests"
   

    data = build_repo_snapshot(url)

    print("\n=== REPO STRUCTURE ===")
    print("Repo:", data["repo"])
    print("Total items:", len(data["structure"]))

    print("\nDownloaded files:", len(data["files"]))

    print("\nFirst 5 downloaded files:")

    for path in list(data["files"].keys())[:5]:
      print(path)

def fetch_repo_metadata(url):
    """
    Fetches repository metadata (stars, forks, license, description) via
    a single GitHub API call — separate from build_repo_snapshot, which
    handles file tree/contents. Lightweight: one request, no recursion,
    since this comes directly off GitHub's repo object.
    """
    owner, repo = parse_github_url(url)

    api_url = f"https://api.github.com/repos/{owner}/{repo}"

    response = gh_get(api_url)

    if response.status_code != 200:
        # Failure case: repo not found, rate limited, or private without
        # access. Return safe defaults rather than crashing the whole
        # audit over metadata that isn't essential to core analysis.
        return {
            "stars": 0,
            "forks": 0,
            "license": "Unknown",
            "description": "",
            "default_branch": "main",
        }

    data = response.json()

    return {
        "stars": data.get("stargazers_count", 0),
        "forks": data.get("forks_count", 0),
        "license": (data.get("license") or {}).get("name", "No license"),
        "description": data.get("description") or "",
        "default_branch": data.get("default_branch", "main"),
    }