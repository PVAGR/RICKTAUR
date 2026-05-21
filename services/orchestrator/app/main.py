from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .agent import TwinAgent
from .auth import require_admin_key
from .config import settings
from .github_client import GitHubClient
from .llm_client import LLMClient
from .memory_store import MemoryGatewayStore, MemoryStore, SQLiteMemoryStore
from .models import ChatRequest, ChatResponse, MemoryEventInput, MemorySearchRequest

app = FastAPI(title="Rick Taur OS Orchestrator", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def build_memory_store() -> MemoryStore:
    if settings.memory_backend.lower() == "gateway":
        if not settings.memory_gateway_url:
            raise RuntimeError("MEMORY_BACKEND=gateway requires MEMORY_GATEWAY_URL")
        return MemoryGatewayStore(
            base_url=settings.memory_gateway_url,
            api_key=settings.memory_gateway_api_key,
        )
    return SQLiteMemoryStore(sqlite_path=settings.memory_sqlite_path)


memory_store = build_memory_store()
llm_client = LLMClient(
    api_key=settings.openai_api_key,
    base_url=settings.openai_base_url,
    model=settings.openai_model,
)
github_client = GitHubClient(token=settings.github_token)
agent = TwinAgent(memory=memory_store, llm=llm_client, github=github_client)


@app.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
        "env": settings.app_env,
        "memory_backend": settings.memory_backend,
        "llm_enabled": llm_client.enabled,
        "github_enabled": github_client.enabled,
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    if req.message.strip().startswith("/repo "):
        repo = req.message.replace("/repo ", "", 1).strip()
        reply = await agent.summarize_repo(req.user_id, req.session_id or "default", repo)
        return ChatResponse(reply=reply, memory_events_used=0)

    reply, used = await agent.handle_chat(
        user_id=req.user_id,
        session_id=req.session_id or "default",
        message=req.message,
    )
    return ChatResponse(reply=reply, memory_events_used=used)


@app.post("/api/memory/events", dependencies=[Depends(require_admin_key)])
async def ingest_memory_event(evt: MemoryEventInput) -> dict:
    event_id = memory_store.add_event(
        user_id=evt.user_id,
        session_id=evt.session_id or "system",
        kind=evt.kind,
        content=evt.content,
    )
    return {"ok": True, "event_id": event_id}


@app.post("/api/memory/search")
async def memory_search(req: MemorySearchRequest) -> dict:
    events = memory_store.search(
        user_id=req.user_id,
        query=req.query,
        limit=req.limit,
    )
    return {
        "items": [
            {
                "id": event.id,
                "kind": event.kind,
                "content": event.content,
                "created_at": event.created_at,
            }
            for event in events
        ]
    }
