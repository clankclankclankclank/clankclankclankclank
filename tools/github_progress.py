"""Read-only GitHub repository and merged-PR progress via the REST API."""
import argparse
import json
import os
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

API = "https://api.github.com"
PULL_SHARK = (2, 16, 128, 1024)
STARSTRUCK = (16, 128, 512, 4096)


class GitHubError(Exception):
    """A request could not be completed reliably."""


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never forward an optional credential to a redirected destination.
        return None


def github_get(path, params, token=None):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "github-progress-cli",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(f"{API}{path}?{urlencode(params)}", headers=headers)
    try:
        with build_opener(NoRedirects()).open(request, timeout=20) as response:
            return json.load(response)
    except HTTPError as exc:
        message = f"GitHub API returned HTTP {exc.code}"
        if exc.code in (403, 429) and exc.headers.get("X-RateLimit-Remaining") == "0":
            message += "; rate limit exhausted (retry after reset)"
        elif exc.code in (401, 403):
            message += "; check token permissions or API access"
        elif exc.code == 404:
            message += "; verify the username or resource"
        raise GitHubError(message) from exc
    except (URLError, TimeoutError, ValueError) as exc:
        raise GitHubError("GitHub API request failed or returned invalid JSON") from exc


def progress(value, thresholds):
    achieved = sum(value >= threshold for threshold in thresholds)
    target = thresholds[achieved] if achieved < len(thresholds) else None
    return {
        "count": value,
        "estimated_tier": ("none", "base", "bronze", "silver", "gold")[achieved],
        "next_target": target,
        "remaining": None if target is None else target - value,
    }


def collect(username, get):
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?", username):
        raise GitHubError("Invalid GitHub username")
    query = get("/search/issues", {"q": f"author:{username} is:pr is:merged", "per_page": 1})
    if query.get("incomplete_results"):
        raise GitHubError("GitHub returned incomplete search results; retry later")
    merged = query["total_count"]

    repos = []
    page = 1
    while True:
        batch = get(f"/users/{username}/repos", {
            "type": "owner", "sort": "full_name", "direction": "asc",
            "per_page": 100, "page": page,
        })
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    original = [r for r in repos if not r["fork"]]
    ranked = sorted(
        ({"name": r["full_name"], "stars": r["stargazers_count"]} for r in original),
        key=lambda item: (-item["stars"], item["name"].lower()),
    )
    return {
        "username": username,
        "public_original_repositories": len(ranked),
        "pull_shark": progress(merged, PULL_SHARK),
        "starstruck": progress(ranked[0]["stars"] if ranked else 0, STARSTRUCK),
        "top_repositories": ranked[:5],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("username")
    parser.add_argument("--json", action="store_true", help="print machine-readable results")
    args = parser.parse_args(argv)
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    try:
        result = collect(args.username, lambda path, params: github_get(path, params, token))
    except (GitHubError, KeyError, TypeError) as exc:
        print(f"Unable to calculate progress: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, indent=2))
        return 0
    print(f"GitHub progress for @{result['username']}")
    for key, label in (("pull_shark", "Visible merged PRs"), ("starstruck", "Highest public repo stars")):
        item = result[key]
        print(f"{label}: {item['count']} ({item['estimated_tier']} estimated)")
        if item["next_target"] is not None:
            print(f"  Next threshold: {item['next_target']} (+{item['remaining']})")
    for repo in result["top_repositories"]:
        print(f"  {repo['name']}: {repo['stars']} stars")
    print("Estimates only; GitHub determines actual achievement awards.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
