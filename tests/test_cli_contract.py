"""ThesisKit CLI 行为契约。"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEMO_PROJECT = PROJECT_ROOT / "examples" / "quantitative-demo"


def run_cli(*arguments: str) -> subprocess.CompletedProcess[str]:
    """在项目根目录运行 CLI，保持测试与用户实际调用方式一致。"""

    return subprocess.run(
        [sys.executable, "-m", "thesiskit", *arguments],
        cwd=PROJECT_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def test_audit_command_reports_research_chain_status() -> None:
    """audit 应识别示例项目并输出研究链条检查结果。"""

    result = run_cli("audit", str(DEMO_PROJECT))

    assert result.returncode == 0, result.stderr
    assert "研究问题" in result.stdout
    assert "研究方法" in result.stdout
    assert "证据" in result.stdout
    assert "RQ1" in result.stdout
    assert "H1" in result.stdout


def test_report_command_writes_markdown_report(tmp_path: Path) -> None:
    """report 应生成可供面试官直接查看的 Markdown 报告。"""

    output_path = tmp_path / "audit-report.md"
    result = run_cli("report", str(DEMO_PROJECT), "--output", str(output_path))

    assert result.returncode == 0, result.stderr
    assert output_path.exists()
    report = output_path.read_text(encoding="utf-8")
    assert "ThesisKit" in report
    assert "研究链条" in report
    assert "数字化能力是否会影响企业创新绩效" in report


def test_review_command_supports_offline_mode(tmp_path: Path) -> None:
    """review 在没有 API Key 时也应能用离线审阅器生成结果。"""

    output_path = tmp_path / "review.json"
    result = run_cli(
        "review",
        str(DEMO_PROJECT),
        "--provider",
        "mock",
        "--output",
        str(output_path),
    )

    assert result.returncode == 0, result.stderr
    assert output_path.exists()
    review = output_path.read_text(encoding="utf-8")
    assert "human_review_required" in review
