from dotenv import load_dotenv
import os
import requests

load_dotenv()  # loads .env file

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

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

    return requests.get(url, headers=headers).json()

def fetch_file_content(download_url):
    res = requests.get(download_url)
    return res.text  

def build_repo_snapshot(url):
    owner, repo = parse_github_url(url)

    snapshot = {
    "repo": f"{owner}/{repo}",
    "structure": [],
    "files": {}
}

    

    def walk(path=""):
        items = fetch_repo_contents(owner, repo, path)

        if isinstance(items, dict) and items.get("message"):
            return

        for item in items:
            snapshot["structure"].append({
                "path": item["path"],
                "type": item["type"]
            })
            if item["type"] == "file":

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

    