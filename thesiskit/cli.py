"""ThesisKit 命令行入口。"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .auditor import ProjectLoadError, audit_project
from .llm_adapter import build_reviewer
from .report import dump_json, render_markdown, render_text


def build_parser() -> argparse.ArgumentParser:
    """创建命令行解析器。"""

    parser = argparse.ArgumentParser(prog="thesiskit", description="可审计的 AI 论文研究工作流工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit_parser = subparsers.add_parser("audit", help="审计论文研究链条")
    audit_parser.add_argument("project", help="包含 thesis.yaml 的论文项目目录")
    audit_parser.add_argument("--json", action="store_true", help="以 JSON 输出")

    report_parser = subparsers.add_parser("report", help="生成 Markdown 审计报告")
    report_parser.add_argument("project", help="包含 thesis.yaml 的论文项目目录")
    report_parser.add_argument("--output", required=True, help="报告输出路径")

    review_parser = subparsers.add_parser("review", help="调用审阅器生成结构化研究意见")
    review_parser.add_argument("project", help="包含 thesis.yaml 的论文项目目录")
    review_parser.add_argument(
        "--provider",
        choices=["mock", "openai-compatible"],
        default="mock",
        help="审阅器类型，默认使用离线 mock",
    )
    review_parser.add_argument("--model", help="OpenAI-compatible 模型名")
    review_parser.add_argument("--output", required=True, help="JSON 输出路径")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """执行 CLI 命令并返回进程退出码。"""

    args = build_parser().parse_args(argv)
    try:
        result = audit_project(args.project)
        if args.command == "audit":
            if args.json:
                print(dump_json(result.to_dict()), end="")
            else:
                print(render_text(result))
            return 1 if result.status == "FAIL" else 0

        if args.command == "report":
            output = Path(args.output).expanduser()
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(render_markdown(result), encoding="utf-8")
            print(f"已生成报告：{output.resolve()}")
            return 1 if result.status == "FAIL" else 0

        reviewer = build_reviewer(args.provider, args.model)
        review = reviewer.review(result)
        output = Path(args.output).expanduser()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"已生成审阅结果：{output.resolve()}")
        return 0
    except (ProjectLoadError, ValueError, KeyError, OSError) as exc:
        print(f"错误：{exc}")
        return 2
