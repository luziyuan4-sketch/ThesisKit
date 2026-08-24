"""可选的大模型审阅适配器。

基础审计不依赖大模型；本模块只负责把结构化审计结果交给离线或
OpenAI-compatible 接口，并要求返回带人工复核标记的 JSON。
"""

from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass
from typing import Any, Protocol

from .auditor import AuditResult


class Reviewer(Protocol):
    """大模型审阅器的最小接口。"""

    def review(self, result: AuditResult) -> dict[str, Any]:
        """根据审计结果生成结构化审阅意见。"""


@dataclass
class MockReviewer:
    """不调用网络的演示审阅器，保证项目无 API Key 也能运行。"""

    provider: str = "mock"

    def review(self, result: AuditResult) -> dict[str, Any]:
        findings = [
            {
                "type": "human-review",
                "message": "结构审计不能替代理论解释、统计方法和最终结论的人工判断。",
                "evidence": "ThesisKit 基础审计结果",
            }
        ]
        findings.extend(
            {
                "type": issue.code,
                "message": issue.message,
                "evidence": issue.recommendation,
            }
            for issue in result.issues
        )
        return {
            "provider": self.provider,
            "project_name": result.project_name,
            "human_review_required": True,
            "findings": findings,
        }


@dataclass
class OpenAICompatibleReviewer:
    """调用 OpenAI-compatible chat completions 接口的轻量适配器。"""

    api_key: str
    base_url: str = "https://api.openai.com/v1"
    model: str = "gpt-4o-mini"
    timeout: int = 60

    def review(self, result: AuditResult) -> dict[str, Any]:
        prompt = {
            "task": "审阅论文研究链条，只指出可由输入材料支持的问题，不要虚构文献或证据。",
            "audit": result.to_dict(),
            "output_schema": {
                "human_review_required": True,
                "findings": [
                    {"type": "string", "message": "string", "evidence": "string"}
                ],
            },
        }
        request = urllib.request.Request(
            f"{self.base_url.rstrip('/')}/chat/completions",
            data=json.dumps(
                {
                    "model": self.model,
                    "temperature": 0,
                    "messages": [
                        {
                            "role": "system",
                            "content": "你是一个谨慎的论文研究审阅器，必须保留证据边界。",
                        },
                        {"role": "user", "content": json.dumps(prompt, ensure_ascii=False)},
                    ],
                }
            ).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
        content = payload["choices"][0]["message"]["content"]
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError:
            parsed = {"raw_response": content, "findings": []}
        parsed["provider"] = "openai-compatible"
        parsed["human_review_required"] = True
        return parsed


def build_reviewer(provider: str, model: str | None = None) -> Reviewer:
    """根据 provider 名称创建审阅器。"""

    if provider == "mock":
        return MockReviewer()
    if provider == "openai-compatible":
        api_key = os.environ.get("THESISKIT_LLM_API_KEY")
        if not api_key:
            raise ValueError("使用 openai-compatible 时必须设置 THESISKIT_LLM_API_KEY")
        return OpenAICompatibleReviewer(
            api_key=api_key,
            base_url=os.environ.get("THESISKIT_LLM_BASE_URL", "https://api.openai.com/v1"),
            model=model or os.environ.get("THESISKIT_LLM_MODEL", "gpt-4o-mini"),
        )
    raise ValueError(f"不支持的审阅器：{provider}")
