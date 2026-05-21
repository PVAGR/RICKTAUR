#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <repo-name> [private=true|false]"
  exit 1
fi

if [[ -z "${GITHUB_TOKEN:-}" ]]; then
  echo "GITHUB_TOKEN is required"
  exit 1
fi

REPO_NAME="$1"
PRIVATE="${2:-true}"

curl -sS -X POST "https://api.github.com/user/repos" \
  -H "Accept: application/vnd.github+json" \
  -H "Authorization: Bearer ${GITHUB_TOKEN}" \
  -H "X-GitHub-Api-Version: 2022-11-28" \
  -d "{\"name\":\"${REPO_NAME}\",\"private\":${PRIVATE},\"auto_init\":false}" \
  | python3 -c 'import json,sys;d=json.load(sys.stdin);print(d.get("html_url") or d)'

