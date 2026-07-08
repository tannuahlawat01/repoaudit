
import json

from tools.repo_fetcher import build_repo_snapshot
from tools.structure_analyzer import build_factsheet


def test_sample_repository_factsheet():

    with open("tests/sample_repos.json") as file:
        repos = json.load(file)

    for repo in repos:
        print("\nTesting:", repo["repo_url"])

        snapshot = build_repo_snapshot(
            repo["repo_url"]
        )

        factsheet = build_factsheet(
            repo["repo_url"],
            snapshot["files"]
        )

        expected = repo["expected"]

        assert factsheet.language == expected["language"]

        assert factsheet.has_ci == expected["has_ci"]

        assert factsheet.has_tests == expected["has_tests"]

        assert factsheet.has_dockerfile == expected["has_dockerfile"]

        assert factsheet.frameworks == expected["frameworks"]  