"""ThesisKit 的文本、Markdown 和 JSON 报告渲染。"""

from __future__ import annotations

import json
from typing import Any

from .auditor import AuditResult


def render_text(result: AuditResult) -> str:
    """渲染适合命令行查看的审计摘要。"""

    lines = [
        f"ThesisKit 审计报告：{result.project_name}",
        f"研究类型：{result.project_type}",
        f"总体状态：{result.status}",
        "",
        "检查结果：",
    ]
    for check in result.checks:
        lines.append(f"- [{check.status}] {check.name}：{check.detail}")
    if result.issues:
        lines.extend(["", "需要关注的问题："])
        for issue in result.issues:
            lines.append(f"- [{issue.severity}] {issue.code}：{issue.message}")
            lines.append(f"  建议：{issue.recommendation}")
    lines.extend(["", "研究问题："])
    lines.extend(f"- {item.get('id')}: {item.get('text')}" for item in result.research_questions)
    lines.extend(["", "研究假设："])
    lines.extend(f"- {item.get('id')}: {item.get('text')}" for item in result.hypotheses)
    return "\n".join(lines)


def render_markdown(result: AuditResult) -> str:
    """渲染可上传 GitHub、供面试官阅读的 Markdown 报告。"""

    lines = [
        "# ThesisKit 研究链条审计报告",
        "",
        f"- 项目：{result.project_name}",
        f"- 研究类型：{result.project_type}",
        f"- 总体状态：`{result.status}`",
        "",
        "## 研究链条",
        "",
        "| 检查项 | 状态 | 说明 |",
        "|---|---|---|",
    ]
    lines.extend(f"| {check.name} | `{check.status}` | {check.detail} |" for check in result.checks)
    lines.extend(["", "## 研究问题", ""])
    lines.extend(f"- **{item.get('id')}**：{item.get('text')}" for item in result.research_questions)
    lines.extend(["", "## 研究假设", ""])
    if result.hypotheses:
        lines.extend(f"- **{item.get('id')}**：{item.get('text')}" for item in result.hypotheses)
    else:
        lines.append("- 当前项目未配置研究假设。")

    if result.issues:
        lines.extend(["", "## 风险与待复核项", ""])
        for issue in result.issues:
            lines.append(f"- **{issue.code}**（{issue.severity}）：{issue.message}")
            lines.append(f"  - 建议：{issue.recommendation}")
    else:
        lines.extend(["", "## 审计结论", "", "基础结构审计通过；仍需由研究者确认理论解释、统计方法和最终结论。"])
    return "\n".join(lines) + "\n"


def dump_json(data: dict[str, Any]) -> str:
    """以稳定格式输出 JSON，便于测试和 GitHub Actions 比较。"""

    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"
