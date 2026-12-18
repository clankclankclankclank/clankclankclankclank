import unittest

from github_progress import GitHubError, collect, progress


def repo(name, stars, fork=False):
    return {"full_name": name, "stargazers_count": stars, "fork": fork}


class ProgressTests(unittest.TestCase):
    def test_thresholds(self):
        self.assertEqual(progress(16, (2, 16, 128, 1024)), {
            "count": 16, "estimated_tier": "bronze", "next_target": 128, "remaining": 112,
        })
        self.assertIsNone(progress(1024, (2, 16, 128, 1024))["next_target"])
        self.assertEqual(progress(0, (2, 16, 128, 1024))["remaining"], 2)

    def test_pagination_forks_and_rank(self):
        calls = []
        def get(path, params):
            calls.append((path, params))
            if path == "/search/issues":
                return {"total_count": 43, "incomplete_results": False}
            if params["page"] == 1:
                return [repo(f"user/r{i:03}", 1) for i in range(99)] + [repo("user/fork", 900, True)]
            return [repo("user/best", 17)]
        result = collect("user", get)
        self.assertEqual(result["public_original_repositories"], 100)
        self.assertEqual(result["pull_shark"]["remaining"], 85)
        self.assertEqual(result["starstruck"]["count"], 17)
        self.assertEqual(result["top_repositories"][0]["name"], "user/best")
        self.assertEqual(calls[-1][1]["page"], 2)
        self.assertEqual(calls[0][1]["q"], "author:user is:pr is:merged")

    def test_empty_repos(self):
        result = collect("user", lambda path, _: {
            "total_count": 0, "incomplete_results": False,
        } if path == "/search/issues" else [])
        self.assertEqual(result["top_repositories"], [])
        self.assertEqual(result["starstruck"]["count"], 0)

    def test_refuses_incomplete_results(self):
        with self.assertRaisesRegex(GitHubError, "incomplete"):
            collect("user", lambda *_: {"incomplete_results": True})

    def test_refuses_invalid_username(self):
        with self.assertRaisesRegex(GitHubError, "username"):
            collect("../user", lambda *_: self.fail("must not make a request"))


if __name__ == "__main__":
    unittest.main()
