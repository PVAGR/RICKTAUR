from .github_client import GitHubClient
from .llm_client import LLMClient
from .memory_store import SQLiteMemoryStore


class TwinAgent:
    def __init__(self, memory: SQLiteMemoryStore, llm: LLMClient, github: GitHubClient) -> None:
        self.memory = memory
        self.llm = llm
        self.github = github

    async def handle_chat(self, user_id: str, session_id: str, message: str) -> tuple[str, int]:
        self.memory.add_event(user_id, session_id, "user_message", message)

        context_events = self.memory.recent(user_id=user_id, limit=8)
        context_block = "\n".join(
            f"- [{evt.kind}] {evt.content[:300]}"
            for evt in reversed(context_events)
        )

        system_prompt = (
            "You are Rick Taur OS, an always-on, execution-first digital twin assistant. "
            "Be concise, practical, and action-oriented. Prioritize coding, operations, "
            "and project continuity."
        )
        user_prompt = (
            f"User: {message}\n\n"
            f"Recent memory context:\n{context_block}\n\n"
            "Respond with concrete next actions."
        )

        reply = await self.llm.complete(system_prompt=system_prompt, user_prompt=user_prompt)
        self.memory.add_event(user_id, session_id, "assistant_message", reply)
        return reply, len(context_events)

    async def summarize_repo(self, user_id: str, session_id: str, owner_repo: str) -> str:
        snapshot = await self.github.repo_snapshot(owner_repo)
        summary = (
            f"Repo {snapshot.get('name', owner_repo)} | branch={snapshot.get('default_branch', 'main')} | "
            f"stars={snapshot.get('stars', 0)} | last_commit={snapshot.get('last_commit_sha', '')[:8]} "
            f"{snapshot.get('last_commit_message', '')}"
        )
        self.memory.add_event(user_id, session_id, "github_snapshot", str(snapshot))
        return summary

