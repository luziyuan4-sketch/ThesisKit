"""论文研究链条的可复现结构审计。"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import yaml


class ProjectLoadError(ValueError):
    """论文项目配置无法读取或不符合最低结构要求。"""


@dataclass(frozen=True)
class AuditCheck:
    """单项审计结果。"""

    name: str
    status: str
    detail: str


@dataclass(frozen=True)
class AuditIssue:
    """需要研究者关注的问题。"""

    code: str
    severity: str
    message: str
    recommendation: str


@dataclass
class AuditResult:
    """论文项目审计的结构化结果。"""

    project_dir: Path
    project_name: str
    project_type: str
    research_questions: list[dict[str, Any]] = field(default_factory=list)
    hypotheses: list[dict[str, Any]] = field(default_factory=list)
    methods: dict[str, Any] = field(default_factory=dict)
    checks: list[AuditCheck] = field(default_factory=list)
    issues: list[AuditIssue] = field(default_factory=list)

    @property
    def status(self) -> str:
        """返回适合报告展示的总体状态。"""

        return "FAIL" if any(issue.severity == "error" for issue in self.issues) else "PASS"

    def to_dict(self) -> dict[str, Any]:
        """转换为 JSON 可序列化结构。"""

        return {
            "project_dir": str(self.project_dir),
            "project_name": self.project_name,
            "project_type": self.project_type,
            "research_questions": self.research_questions,
            "hypotheses": self.hypotheses,
            "methods": self.methods,
            "status": self.status,
            "checks": [asdict(check) for check in self.checks],
            "issues": [asdict(issue) for issue in self.issues],
        }


def _as_list(value: Any) -> list[dict[str, Any]]:
    """将 YAML 列表转换为字典列表，避免后续审计出现隐式类型错误。"""

    if value is None:
        return []
    if not isinstance(value, list):
        raise ProjectLoadError("research_questions 和 hypotheses 必须是列表")
    return [item for item in value if isinstance(item, dict)]


def load_config(project_dir: str | Path) -> tuple[Path, dict[str, Any]]:
    """读取论文项目目录中的 thesis.yaml。"""

    root = Path(project_dir).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise ProjectLoadError(f"论文项目目录不存在：{root}")

    config_path = root / "thesis.yaml"
    if not config_path.exists():
        raise ProjectLoadError(f"缺少项目配置文件：{config_path}")

    try:
        config = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        raise ProjectLoadError(f"无法解析 YAML 配置：{exc}") from exc

    if not isinstance(config, dict):
        raise ProjectLoadError("thesis.yaml 顶层结构必须是对象")
    return root, config


def _add_check(result: AuditResult, name: str, status: str, detail: str) -> None:
    result.checks.append(AuditCheck(name=name, status=status, detail=detail))


def _add_issue(
    result: AuditResult,
    code: str,
    severity: str,
    message: str,
    recommendation: str,
) -> None:
    result.issues.append(
        AuditIssue(
            code=code,
            severity=severity,
            message=message,
            recommendation=recommendation,
        )
    )


def _validate_evidence(root: Path, result: AuditResult, evidence_config: dict[str, Any]) -> None:
    """检查证据文件是否存在且包含配置要求的字段。"""

    candidates = [root / "evidence.md", root / "evidence.csv", root / "evidence"]
    evidence_path = next((path for path in candidates if path.exists()), None)
    if evidence_path is None:
        _add_issue(
            result,
            "EVIDENCE_FILE_MISSING",
            "error",
            "未找到证据文件或证据目录",
            "新增 evidence.md、evidence.csv 或 evidence/，并为关键观点记录来源。",
        )
        return

    required_fields = evidence_config.get("required_fields", [])
    if not isinstance(required_fields, list):
        required_fields = []
    content = evidence_path.read_text(encoding="utf-8") if evidence_path.is_file() else ""
    missing_fields = [field for field in required_fields if str(field) not in content]
    if missing_fields:
        _add_issue(
            result,
            "EVIDENCE_FIELDS_MISSING",
            "error",
            f"证据文件缺少字段：{', '.join(map(str, missing_fields))}",
            "为每条证据补充来源、观点和定位信息。",
        )
        return

    _add_check(result, "证据", "PASS", f"已发现 {evidence_path.name}，包含要求的字段。")


def audit_project(project_dir: str | Path) -> AuditResult:
    """审计论文研究问题、方法、证据和可复现结构。"""

    root, config = load_config(project_dir)
    project_config = config.get("project") or {}
    if not isinstance(project_config, dict):
        raise ProjectLoadError("project 必须是对象")

    project_name = str(project_config.get("name") or root.name)
    project_type = str(project_config.get("type") or "unknown")
    research_questions = _as_list(config.get("research_questions"))
    hypotheses = _as_list(config.get("hypotheses"))
    methods = config.get("methods") or {}
    if not isinstance(methods, dict):
        raise ProjectLoadError("methods 必须是对象")

    result = AuditResult(
        project_dir=root,
        project_name=project_name,
        project_type=project_type,
        research_questions=research_questions,
        hypotheses=hypotheses,
        methods=methods,
    )

    valid_questions = all(item.get("id") and item.get("text") for item in research_questions)
    if research_questions and valid_questions:
        _add_check(result, "研究问题", "PASS", f"已识别 {len(research_questions)} 个研究问题。")
    else:
        _add_issue(
            result,
            "RESEARCH_QUESTION_MISSING",
            "error",
            "未定义完整的研究问题",
            "在 thesis.yaml 中为每个研究问题提供 id 和 text。",
        )

    if methods:
        _add_check(
            result,
            "研究方法",
            "PASS",
            f"已定义研究方法：{methods.get('design', '未命名方法')}。",
        )
    else:
        _add_issue(
            result,
            "METHOD_MISSING",
            "error",
            "未定义研究方法",
            "补充 methods.design 和数据来源，说明如何回答研究问题。",
        )

    if project_type == "quantitative" and not hypotheses:
        _add_issue(
            result,
            "HYPOTHESIS_MISSING",
            "warning",
            "定量研究没有定义假设",
            "如果论文不使用假设检验，请在配置中说明研究设计；否则补充假设和变量。",
        )
    elif hypotheses:
        valid_hypotheses = all(item.get("id") and item.get("text") for item in hypotheses)
        if valid_hypotheses:
            _add_check(result, "研究假设", "PASS", f"已识别 {len(hypotheses)} 个研究假设。")
        else:
            _add_issue(
                result,
                "HYPOTHESIS_INVALID",
                "error",
                "部分研究假设缺少 id 或 text",
                "为每条假设补充稳定的 id 和完整表述。",
            )

    for hypothesis in hypotheses:
        if project_type == "quantitative" and not hypothesis.get("variables"):
            _add_issue(
                result,
                "HYPOTHESIS_VARIABLE_MISSING",
                "error",
                f"假设 {hypothesis.get('id', '<unknown>')} 未关联变量",
                "为假设补充 variables，并确保变量出现在方法和分析文件中。",
            )

    evidence_config = config.get("evidence") or {}
    if not isinstance(evidence_config, dict):
        evidence_config = {}
    _validate_evidence(root, result, evidence_config)

    if not result.issues:
        _add_check(result, "研究链条", "PASS", "研究问题、方法、假设和证据均已通过基础结构审计。")
    return result
