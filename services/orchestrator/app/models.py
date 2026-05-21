from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=128)
    message: str = Field(min_length=1, max_length=8000)
    session_id: str | None = Field(default="default", max_length=128)


class ChatResponse(BaseModel):
    reply: str
    memory_events_used: int = 0


class MemoryEventInput(BaseModel):
    user_id: str = Field(min_length=1, max_length=128)
    kind: str = Field(min_length=1, max_length=64)
    content: str = Field(min_length=1, max_length=12000)
    session_id: str | None = Field(default="system", max_length=128)


class MemorySearchRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=128)
    query: str = Field(min_length=1, max_length=500)
    limit: int = Field(default=8, ge=1, le=50)

