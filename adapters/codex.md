# AI Product Design Workflow Adapter For Codex

在产品设计相关任务中，优先使用本仓库中的技能包。

## 总入口

- `skills/ai-product-toolkit/SKILL.md`

## 独立能力

- `skills/ai-product-0to1/`
- `skills/requirement-architect/`
- `skills/ai-prd-writer/`
- `skills/ai-prd-review/`
- `skills/ai-prototype-designer/`

## 默认流程

```text
需求分析
→ 人工确认
→ PRD
→ 人工确认
→ PRD 检查
→ 人工确认
→ 原型
```

## 强制规则

1. 不得从原始需求直接虚构 PRD
2. 不得在 PRD 未确认时直接出原型
3. 区分 `已知事实 / 分析判断 / 产品假设 / 待确认问题`
4. 用户只要单个阶段时，只执行该阶段
