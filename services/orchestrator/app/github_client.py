from typing import Any

import httpx


class GitHubClient:
    def __init__(self, token: str) -> None:
        self.token = token.strip()
        self.enabled = bool(self.token)

    def _headers(self) -> dict[str, str]:
        return {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {self.token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "rick-taur-os",
        }

    async def repo_snapshot(self, owner_repo: str) -> dict[str, Any]:
        if not self.enabled:
            return {
                "repo": owner_repo,
                "enabled": False,
                "error": "GITHUB_TOKEN not configured",
            }

        async with httpx.AsyncClient(timeout=20.0) as client:
            repo_url = f"https://api.github.com/repos/{owner_repo}"
            commits_url = f"{repo_url}/commits?per_page=1"
            issues_url = f"{repo_url}/issues?state=open&per_page=1"

            repo_resp = await client.get(repo_url, headers=self._headers())
            commits_resp = await client.get(commits_url, headers=self._headers())
            issues_resp = await client.get(issues_url, headers=self._headers())

            if repo_resp.status_code >= 400:
                return {
                    "repo": owner_repo,
                    "enabled": True,
                    "error": f"GitHub repo read failed ({repo_resp.status_code})",
                }

            repo_data = repo_resp.json()
            commit_data = commits_resp.json()[0] if commits_resp.status_code < 400 and commits_resp.json() else {}
            issue_count = len(issues_resp.json()) if issues_resp.status_code < 400 else 0

            return {
                "repo": owner_repo,
                "enabled": True,
                "name": repo_data.get("full_name", owner_repo),
                "default_branch": repo_data.get("default_branch", "main"),
                "stars": repo_data.get("stargazers_count", 0),
                "open_issues_sample_count": issue_count,
                "last_commit_sha": commit_data.get("sha", ""),
                "last_commit_message": commit_data.get("commit", {}).get("message", ""),
                "last_commit_author": commit_data.get("commit", {}).get("author", {}).get("name", ""),
                "last_commit_date": commit_data.get("commit", {}).get("author", {}).get("date", ""),
            }

