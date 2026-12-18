# GitHub Progress

A read-only integration with GitHub's REST API for checking development progress:
merged pull requests, the highest-starred original public repository, and
community-reported next Pull Shark and Starstruck thresholds. It does not create
pull requests, add stars, or award achievements.

## Usage

Requires Python 3.10+ and network access to api.github.com. No dependencies.

```sh
python3 tools/github_progress.py clankclankclankclank
python3 tools/github_progress.py octocat --json
```

Public data works without authentication. Optionally supply an existing
least-privilege read-only GitHub token through the GH_TOKEN or GITHUB_TOKEN
environment variable; never commit the token. Search counts are limited to
repositories visible to that credential; the repository ranking is public-only.
GitHub search can lag behind recent merges, and achievement eligibility is
determined by GitHub, not this estimate.

## Tests

```sh
python3 -m unittest discover -s tools -p 'test_*.py' -v
```

## Support

Use the Issues tab in this repository.

API reference: [List repositories for a user](https://docs.github.com/en/rest/repos/repos#list-repositories-for-a-user)
and [Search issues and pull requests](https://docs.github.com/en/rest/search/search#search-issues-and-pull-requests).
