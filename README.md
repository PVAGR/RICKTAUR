# Rick Taur OS

Always-on digital twin platform with persistent memory, GitHub awareness, and a lightweight voice-enabled web interface.

## Why this exists

`rick-taur-os` is a dedicated repo for a long-lived personal AI companion that can:

- stay online 24/7 on a cloud host
- remember history across sessions
- monitor and summarize GitHub repos
- run from phone and laptop through one web UI

## Stack

- `services/orchestrator`: FastAPI backend (agent brain + memory + integrations)
- `services/worker`: background worker for GitHub sync + memory ingestion
- `apps/web`: Vite React frontend with chat + speech-to-text
- `docker-compose.yml`: local full stack
- Render-ready deployment spec

## Quick start (local)

1. Copy env:

```bash
cp .env.example .env
```

2. Launch:

```bash
docker compose up --build
```

3. Open:

- Web UI: `http://localhost:5173`
- Backend health: `http://localhost:8000/health`

## Create GitHub repo from this project

If your machine has no `gh` CLI auth, use the included script:

```bash
export GITHUB_TOKEN=your_token_here
./scripts/create_github_repo.sh rick-taur-os true
git remote add origin https://github.com/<your-username>/rick-taur-os.git
git push -u origin main
```

## GitHub integration

Set these env vars in `.env`:

- `GITHUB_TOKEN`
- `GITHUB_REPOS` (comma-separated, example: `PVAGR/HeelKawn1,PVAGR/pva-bazaar-app`)

The worker periodically snapshots repo state into memory so your twin can reference current project context.

## Memory modes

- `MEMORY_BACKEND=sqlite` (default): local persistent memory
- `MEMORY_BACKEND=gateway`: connect to external memory service (Mem0/Zep-style adapter)
  - set `MEMORY_GATEWAY_URL`
  - set `MEMORY_GATEWAY_API_KEY` (if required)

## Model providers

The orchestrator supports OpenAI-compatible endpoints:

- OpenAI
- OpenRouter
- GitHub Models (OpenAI-compatible endpoint)
- local gateways

Configure:

- `OPENAI_API_KEY`
- `OPENAI_BASE_URL`
- `OPENAI_MODEL`

If no key is configured, development mode uses a local fallback responder.

## Production deployment

Use `infra/render/render.yaml` and set env vars in Render dashboard.

Recommended runtime split:

- Web service: orchestrator API
- Worker service: periodic sync + automation
- Static site: web UI

## Security baseline

- admin endpoints protected by `X-Admin-Key`
- CORS allowlist configurable via `CORS_ORIGINS`
- no secrets committed; use env only
