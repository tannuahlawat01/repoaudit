from dotenv import load_dotenv
import os
import requests

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")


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

    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json"
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=10
    )

    response.raise_for_status()

    return response.json()

def fetch_file_content(download_url):
    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}"
    }

    res = requests.get(download_url, headers=headers, timeout=10)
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

    