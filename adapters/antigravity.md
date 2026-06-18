# AI Product Design Workflow Adapter For Gemini / Antigravity

本仓库的 GitHub 结构用于分享与维护。  
Gemini / Antigravity 运行时，优先安装 `skills/` 目录中的独立 skill。

## 总控入口

- `skills/ai-product-toolkit/`

## 独立 skill

- `skills/ai-product-0to1/`
- `skills/requirement-architect/`
- `skills/ai-prd-writer/`
- `skills/ai-prd-review/`
- `skills/ai-prototype-designer/`

## 运行规则

1. 完整任务从 `ai-product-toolkit` 进入
2. 单独任务可直接调用独立 skill
3. 关键产出必须人工确认
4. 不得跳过需求分析直接虚构 PRD
