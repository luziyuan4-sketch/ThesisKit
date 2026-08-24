"""验证 ThesisKit 对不同论文类型示例的通用性。"""

from __future__ import annotations

from pathlib import Path

import pytest

from thesiskit.auditor import audit_project


PROJECT_ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    "example_name",
    ["quantitative-demo", "qualitative-demo", "literature-review-demo"],
)
def test_public_examples_pass_basic_audit(example_name: str) -> None:
    """公开示例都应通过基础结构审计。"""

    result = audit_project(PROJECT_ROOT / "examples" / example_name)

    assert result.status == "PASS", result.to_dict()


def test_audit_reports_missing_evidence_as_error(tmp_path: Path) -> None:
    """缺少证据文件时，工具必须明确失败而不是静默通过。"""

    (tmp_path / "thesis.yaml").write_text(
        """
project:
  name: "缺少证据的测试论文"
  type: "qualitative"
research_questions:
  - id: "RQ1"
    text: "测试研究问题"
methods:
  design: "访谈"
""",
        encoding="utf-8",
    )

    result = audit_project(tmp_path)

    assert result.status == "FAIL"
    assert any(issue.code == "EVIDENCE_FILE_MISSING" for issue in result.issues)
