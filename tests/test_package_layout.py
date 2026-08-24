"""验证 Python 包发现范围不会把示例目录当成可安装包。"""

from __future__ import annotations

import tomllib
from pathlib import Path


def test_setuptools_only_discovers_thesiskit_package() -> None:
    """项目安装配置应明确排除 evals、examples 和 tests。"""

    pyproject = tomllib.loads(
        (Path(__file__).resolve().parents[1] / "pyproject.toml").read_text(
            encoding="utf-8"
        )
    )
    package_config = (
        pyproject.get("tool", {})
        .get("setuptools", {})
        .get("packages", {})
        .get("find", {})
    )

    assert package_config.get("include") == ["thesiskit*"]
    assert set(package_config.get("exclude", [])) >= {
        "tests*",
        "evals*",
        "examples*",
    }
