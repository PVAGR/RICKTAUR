# Architecture

## Runtime services

1. **Web UI (`apps/web`)**
- chat + voice input UI
- runs on phone or laptop browser
- talks to orchestrator over REST

2. **Orchestrator (`services/orchestrator`)**
- main API server
- memory write/read
- LLM prompting
- GitHub snapshot utility commands

3. **Worker (`services/worker`)**
- periodic GitHub repository polling
- feeds snapshots into orchestrator memory

## Data flow

1. User sends message from web UI.
2. Orchestrator stores message in memory.
3. Orchestrator builds context from recent memory.
4. Orchestrator calls model provider.
5. Orchestrator stores response.
6. Worker continuously adds repo-state memory events.

## Auth and trust boundaries

- Public endpoints:
  - `POST /api/chat`
  - `POST /api/memory/search`
  - `GET /health`
- Protected endpoint:
  - `POST /api/memory/events` (`X-Admin-Key`)

## Extensibility points

- Replace SQLite memory with Zep/Mem0 adapter.
- Add scheduled pipelines for:
  - calendar sync
  - reminders
  - issue triage
  - local device integration gateway

