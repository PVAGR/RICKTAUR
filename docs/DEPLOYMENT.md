# Deployment

## Option A: Docker host (VPS / dedicated machine)

1. Clone repo.
2. Copy `.env.example` to `.env`.
3. Fill:
   - `ADMIN_API_KEY`
   - `OPENAI_API_KEY` (or OpenAI-compatible key)
   - `GITHUB_TOKEN`
4. Run:

```bash
docker compose up -d --build
```

5. Add reverse proxy (Caddy/Nginx) + TLS.

## Option B: Render

1. Connect repo to Render.
2. Use blueprint: `infra/render/render.yaml`.
3. Set secrets in dashboard.
4. Deploy web + worker services.

## Keep-alive / uptime

For free-tier providers that sleep, use an uptime ping on `/health` every 15 minutes.

## Minimum production env vars

- `ADMIN_API_KEY`
- `CORS_ORIGINS`
- `OPENAI_API_KEY`
- `OPENAI_BASE_URL`
- `OPENAI_MODEL`
- `GITHUB_TOKEN`
- `GITHUB_REPOS`
- `WORKER_INTERVAL_SECONDS`

