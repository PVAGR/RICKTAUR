import json
import os
import time
from datetime import datetime, timezone

import httpx


ORCHESTRATOR_BASE_URL = os.getenv("ORCHESTRATOR_BASE_URL", "http://localhost:8000").rstrip("/")
ADMIN_API_KEY = os.getenv("ADMIN_API_KEY", "")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
GITHUB_REPOS = [repo.strip() for repo in os.getenv("GITHUB_REPOS", "").split(",") if repo.strip()]
WORKER_INTERVAL_SECONDS = int(os.getenv("WORKER_INTERVAL_SECONDS", "600"))


def _headers() -> dict[str, str]:
    return {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "rick-taur-os-worker",
    }


def fetch_snapshot(owner_repo: str) -> dict:
    if not GITHUB_TOKEN:
        return {
            "repo": owner_repo,
            "enabled": False,
            "error": "No GITHUB_TOKEN configured",
        }

    with httpx.Client(timeout=20.0) as client:
        repo_resp = client.get(f"https://api.github.com/repos/{owner_repo}", headers=_headers())
        commits_resp = client.get(f"https://api.github.com/repos/{owner_repo}/commits?per_page=1", headers=_headers())

    if repo_resp.status_code >= 400:
        return {
            "repo": owner_repo,
            "enabled": True,
            "error": f"repo read failed ({repo_resp.status_code})",
        }

    repo_data = repo_resp.json()
    latest = commits_resp.json()[0] if commits_resp.status_code < 400 and commits_resp.json() else {}
    return {
        "repo": owner_repo,
        "name": repo_data.get("full_name", owner_repo),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "last_commit_sha": latest.get("sha", ""),
        "last_commit_message": latest.get("commit", {}).get("message", ""),
        "last_commit_author": latest.get("commit", {}).get("author", {}).get("name", ""),
        "last_commit_date": latest.get("commit", {}).get("author", {}).get("date", ""),
    }


def publish_snapshot(snapshot: dict) -> None:
    if not ADMIN_API_KEY:
        print("[worker] ADMIN_API_KEY missing, skip publish")
        return
    payload = {
        "user_id": "system",
        "session_id": "github-sync",
        "kind": "github_snapshot",
        "content": json.dumps(snapshot, ensure_ascii=True),
    }
    with httpx.Client(timeout=15.0) as client:
        resp = client.post(
            f"{ORCHESTRATOR_BASE_URL}/api/memory/events",
            headers={"X-Admin-Key": ADMIN_API_KEY},
            json=payload,
        )
    if resp.status_code >= 400:
        print(f"[worker] publish failed ({resp.status_code}): {resp.text[:200]}")
    else:
        print(f"[worker] snapshot published for {snapshot.get('repo', '?')}")


def main() -> None:
    print("[worker] starting")
    while True:
        if not GITHUB_REPOS:
            print("[worker] no GITHUB_REPOS configured")
        for repo in GITHUB_REPOS:
            snapshot = fetch_snapshot(repo)
            publish_snapshot(snapshot)
        time.sleep(WORKER_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()

