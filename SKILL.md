---
name: thesis-research
description: Use when 用户需要规划、审阅、复现或检查毕业论文、学位论文、文献综述、定量研究、定性研究或混合研究的研究链条，尤其是需要证据追踪、引用核验、方法一致性和 AI 辅助审阅时。
---

# ThesisKit 论文研究工作流

## 定位

把论文研究拆成可追溯的研究问题、方法、材料、证据、分析和结论。大模型负责信息抽取、提出审阅问题和生成候选解释；确定性脚本负责结构校验、数据质量检查和报告生成。

## 适用模式

- `quantitative`：变量、假设、模型、数据和统计结果。
- `qualitative`：访谈材料、编码、主题、原文证据和解释。
- `literature-review`：文献矩阵、理论脉络、争议和研究缺口。
- `mixed`：定量与定性证据的组合及其边界。

不要把某一种论文的评分表、章节名或统计方法硬编码到通用流程中；应先读取项目的 `thesis.yaml`。

## 工作流程

1. **明确研究问题**：记录每个问题的稳定 `id`、完整文本和研究边界。
2. **建立研究结构**：把假设、变量、方法、数据来源和分析对象写入配置。
3. **建立证据记录**：每条关键观点至少保留来源、原文或数据定位，以及它支持的论点。
4. **运行确定性审计**：先执行 `python -m thesiskit audit <project>`，修复结构性错误后再请求 AI 审阅。
5. **调用 AI 审阅器**：只允许 AI 基于输入材料提出建议，要求返回证据、置信度和人工复核状态。
6. **生成研究报告**：使用 `report` 输出 Markdown；报告必须区分已通过检查、风险和未验证事项。
7. **人工确认**：研究者最终负责理论解释、统计方法、引用真实性和论文结论。

## AI 输出规则

AI 不得：

- 虚构文献、数据、访谈原文、页码或统计结果。
- 把“材料中没有证据”直接解释为“该观点错误”。
- 用一个总体分数替代研究者对证据和方法的判断。
- 把相关关系自动写成因果关系。

AI 应输出：

```json
{
  "finding": "需要人工复核的研究问题",
  "evidence": "输入材料中的原文或结构化记录",
  "risk": "证据边界或方法风险",
  "confidence": "low|medium|high",
  "human_review_required": true
}
```

## CLI 入口

```bash
python -m thesiskit audit examples/quantitative-demo
python -m thesiskit report examples/quantitative-demo --output reports/audit.md
python -m thesiskit review examples/quantitative-demo --provider mock --output reports/review.json
```

没有 API Key 时使用 `mock`，保证基础演示可重复；需要真实模型时使用 `openai-compatible` 并设置 `THESISKIT_LLM_API_KEY`，同时保留人工复核。

## 交付格式

每次研究审阅至少输出：

1. 研究问题和研究类型。
2. 方法与证据覆盖情况。
3. 结构性错误、风险和待确认事项。
4. 可定位到来源的 AI 建议。
5. 下一步人工核验清单。
