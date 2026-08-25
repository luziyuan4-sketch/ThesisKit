# ThesisKit

面向毕业论文的可审计 AI 研究工作流 Skill + Python CLI。

ThesisKit 不负责代写论文，而是帮助研究者检查“研究问题 → 方法 → 证据 → 分析 → 结论”是否连贯，并让大模型的审阅意见保留证据边界和人工复核状态。

## 为什么做这个项目

很多 AI 论文工具可以生成摘要或段落，但不能保证：

- 研究问题和方法真正对应；
- 结论没有超出数据或文献支持范围；
- 文献观点能够追溯到来源；
- 论文修改后，摘要、方法、结果和结论仍然一致。

ThesisKit 把确定性校验和可选的 AI 审阅结合起来，基础功能不依赖 API Key。

## 快速开始

```bash
git clone https://github.com/<your-account>/ThesisKit.git
cd ThesisKit
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

运行公开示例：

```bash
python -m thesiskit audit examples/quantitative-demo
python -m thesiskit report examples/quantitative-demo --output reports/audit.md
python -m thesiskit review examples/quantitative-demo --provider mock --output reports/review.json
```

## 输出示例

```text
ThesisKit 审计报告：数字化能力与企业创新绩效
研究类型：quantitative
总体状态：PASS

检查结果：
- [PASS] 研究问题：已识别 1 个研究问题。
- [PASS] 研究方法：已定义研究方法：面板数据回归。
- [PASS] 研究假设：已识别 1 个研究假设。
- [PASS] 证据：已发现 evidence.md，包含要求的字段。
```

## 支持的论文类型

项目通过 `thesis.yaml` 适配：

- `quantitative`：变量、假设、模型、数据和统计结果
- `qualitative`：访谈材料、编码、主题和原文证据
- `literature-review`：文献矩阵、理论脉络、争议和研究缺口
- `mixed`：定量与定性证据组合

示例位于 `examples/`。

## Skill 使用方式

[`SKILL.md`](SKILL.md) 是给 Codex 等 AI Agent 使用的通用论文研究工作流规范。它规定：

1. 先读取研究结构和证据材料；
2. 先运行确定性审计，再调用大模型；
3. AI 输出必须附带证据、风险、置信度和人工复核状态；
4. 不虚构文献、数据、访谈原文或统计结果。

## 大模型适配

离线演示：

```bash
python -m thesiskit review examples/quantitative-demo --provider mock --output reports/review.json
```

OpenAI-compatible 接口：

```bash
export THESISKIT_LLM_API_KEY="your-api-key"
export THESISKIT_LLM_BASE_URL="https://api.openai.com/v1"
export THESISKIT_LLM_MODEL="gpt-4o-mini"
python -m thesiskit review examples/quantitative-demo \
  --provider openai-compatible \
  --output reports/review.json
```

模型只是语义审阅器，不能覆盖基础审计结果，也不能替代研究者的最终判断。

## 项目结构

```text
ThesisKit/
├── SKILL.md                  # AI Agent 论文研究工作流
├── thesiskit/                # Python CLI 与核心逻辑
├── examples/                 # 定量、定性、文献综述示例
├── tests/                    # 行为测试和边界测试
├── evals/                    # Skill 测试提示和预期输出
├── .github/workflows/ci.yml  # GitHub Actions
└── pyproject.toml            # 安装与依赖配置
```

## 测试

```bash
python -m pytest
```

GitHub Actions 会在每次 Push 或 Pull Request 时运行测试、审计全部公开示例并上传 Markdown 报告。

## 研究边界

示例材料是公开或模拟内容，不包含真实未发表论文数据。工具只能发现结构性风险，不能替代导师、统计专家、伦理审查或正式学术评审。
