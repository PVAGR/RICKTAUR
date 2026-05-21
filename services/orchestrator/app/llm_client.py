from openai import AsyncOpenAI


class LLMClient:
    def __init__(self, api_key: str, base_url: str, model: str) -> None:
        self.api_key = api_key.strip()
        self.base_url = base_url.strip()
        self.model = model.strip()
        self.enabled = bool(self.api_key)
        self._client = None
        if self.enabled:
            self._client = AsyncOpenAI(api_key=self.api_key, base_url=self.base_url)

    async def complete(self, system_prompt: str, user_prompt: str) -> str:
        if not self.enabled or self._client is None:
            return (
                "Local fallback mode: I received your request and stored it in memory. "
                "Configure OPENAI_API_KEY to enable full model responses."
            )
        resp = await self._client.chat.completions.create(
            model=self.model,
            temperature=0.35,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return resp.choices[0].message.content or ""

