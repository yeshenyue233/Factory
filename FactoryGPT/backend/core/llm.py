from __future__ import annotations

from typing import Dict, List
import httpx

from backend.core.config import get_settings


class LLMClient:
    """OpenAI-compatible LLM client.

    默认 provider=mock，不依赖外部 API，保证项目开箱即跑。
    设置 LLM_PROVIDER=openai_compatible、LLM_BASE_URL、LLM_API_KEY 后可连接 DeepSeek/OpenAI/本地模型网关。
    """

    def __init__(self):
        self.settings = get_settings()

    async def chat(self, messages: List[Dict[str, str]], temperature: float = 0.2) -> str:
        if self.settings.llm_provider == "mock" or not self.settings.llm_api_key:
            return self._mock_chat(messages)

        base_url = self.settings.llm_base_url.rstrip("/")
        url = f"{base_url}/chat/completions"
        headers = {"Authorization": f"Bearer {self.settings.llm_api_key}"}
        payload = {
            "model": self.settings.llm_model,
            "messages": messages,
            "temperature": temperature,
        }

        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]

    def _mock_chat(self, messages: List[Dict[str, str]]) -> str:
        user_text = ""
        for m in reversed(messages):
            if m.get("role") == "user":
                user_text = m.get("content", "")
                break
        return (
            "【FactoryGPT本地推理】已接收任务："
            + user_text[:180]
            + "。当前为 mock LLM 模式，可在 .env 中接入 DeepSeek/OpenAI-compatible 模型。"
        )
