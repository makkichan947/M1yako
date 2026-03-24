"""LLM 推理引擎：支持 OpenAI 兼容接口，并提供离线 mock 回退。"""

import json
import os
import urllib.request
import urllib.error
from typing import Dict, Any, List


class LLMEngine:
    def __init__(self, config: Dict[str, Any]):
        self.config = config or {}
        llm_conf = self.config.get("llm", {})

        self.provider = llm_conf.get("provider", "openai_compatible")
        self.model = llm_conf.get("model", "gpt-4o-mini")
        self.base_url = llm_conf.get("base_url", "https://api.openai.com/v1")
        self.timeout = llm_conf.get("timeout", 60)
        self.temperature = llm_conf.get("temperature", 0.7)
        self.max_tokens = llm_conf.get("max_tokens", 256)

        api_key_env = llm_conf.get("api_key_env", "OPENAI_API_KEY")
        self.api_key = llm_conf.get("api_key") or os.getenv(api_key_env)

        self.system_prompt = llm_conf.get(
            "system_prompt",
            "你是 M1yako，一个友好、安全、简洁且有帮助的中文聊天助手。"
        )

    def generate(self, user_input: str, context_text: str = "") -> str:
        if self.provider == "mock":
            return self._mock_generate(user_input, context_text)

        if self.provider == "openai_compatible":
            if not self.api_key:
                # 无 API Key 时降级，保证系统可用
                return self._mock_generate(user_input, context_text, fallback_reason="missing_api_key")
            return self._generate_openai_compatible(user_input, context_text)

        return self._mock_generate(user_input, context_text, fallback_reason="unsupported_provider")

    def _build_messages(self, user_input: str, context_text: str) -> List[Dict[str, str]]:
        messages = [{"role": "system", "content": self.system_prompt}]
        if context_text:
            messages.append({"role": "system", "content": f"上下文信息：{context_text}"})
        messages.append({"role": "user", "content": user_input})
        return messages

    def _generate_openai_compatible(self, user_input: str, context_text: str) -> str:
        payload = {
            "model": self.model,
            "messages": self._build_messages(user_input, context_text),
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }

        req = urllib.request.Request(
            url=f"{self.base_url.rstrip('/')}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"].strip()
        except (urllib.error.URLError, urllib.error.HTTPError, KeyError, IndexError, ValueError):
            return self._mock_generate(user_input, context_text, fallback_reason="api_error")

    def _mock_generate(self, user_input: str, context_text: str, fallback_reason: str = "") -> str:
        prefix = "[MockLLM] "
        if fallback_reason:
            prefix = f"[MockLLM/{fallback_reason}] "

        if any(k in user_input.lower() for k in ["你好", "hello", "hi"]):
            return prefix + "你好！我是 M1yako。很高兴和你聊天，你想聊什么？"
        if "帮" in user_input or "help" in user_input.lower():
            return prefix + "当然可以，我可以帮你梳理思路、解释概念、写代码或润色文本。"

        if context_text:
            return prefix + f"我结合上下文理解到你的问题是：{user_input}。你可以再补充一点细节，我会给你更具体的回答。"

        return prefix + f"收到：{user_input}。我可以继续深入回答这个话题。"
