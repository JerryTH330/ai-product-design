# AI Product Design Skill Pack

面向 AI 产品经理的完整技能包，支持：

- 0-1 产品需求分析
- 已有产品需求分析 / 临时需求评估
- PRD 撰写
- PRD 检查
- WBS / 人天 / 费用评估
- 原型输出
- 总控编排 + 独立调用
- 关键产出的人审闸门

## 核心能力

| Skill | 用途 | 是否可独立调用 |
|------|------|---------------|
| `ai-product-toolkit` | 总控入口，负责路由、衔接、闸门控制 | 是 |
| `ai-product-0to1` | 0-1 AI 产品需求分析 | 是 |
| `requirement-architect` | 已有产品 / 临时需求分析与评估 | 是 |
| `ai-prd-writer` | PRD 撰写 | 是 |
| `ai-prd-review` | PRD 检查 | 是 |
| `project-estimation-planner` | 基于 PRD 生成 Excel 版 WBS / 人天 / 费用估算 | 是 |
| `ai-prototype-designer` | 原型输出 | 是 |

## 推荐使用方式

### 完整链路

```text
原始需求
→ ai-product-toolkit
→ 需求分析
→ 人工确认
→ PRD
→ 人工确认
→ PRD 检查
→ 人工确认
→ 项目估算（Excel）
→ 原型输出
```

### 单独调用

- 只做 0-1 分析：`skills/ai-product-0to1/`
- 只做已有需求评估：`skills/requirement-architect/`
- 只写 PRD：`skills/ai-prd-writer/`
- 只做 PRD 检查：`skills/ai-prd-review/`
- 只做项目估算：`skills/ai-product-toolkit/project-estimation-planner/`
- 只出原型：`skills/ai-prototype-designer/`

## 仓库结构

```text
ai-product-design/
├── README.md
├── skills/
│   ├── ai-product-toolkit/
│   │   └── project-estimation-planner/
│   ├── ai-product-0to1/
│   ├── requirement-architect/
│   ├── ai-prd-writer/
│   ├── ai-prd-review/
│   └── ai-prototype-designer/
├── shared/
├── templates/
├── adapters/
└── install/
```

## 目录说明

- `skills/`
  各个独立 skill 的主体内容
- `shared/`
  通用 schema、术语、质量标准、阶段闸门
- `templates/`
  需求分析、PRD、PRD 检查、原型模板
- `adapters/`
  面向不同 AI 工具的适配入口文件
- `install/`
  安装说明和安装矩阵

## 安装说明

安装入口见：

- [install/INSTALL.md](./install/INSTALL.md)

## 多工具适配

已提供以下工具的适配文件：

- Kiro
- Claude Code
- OpenAI Codex CLI
- Cursor
- Windsurf
- Trae
- Gemini / Antigravity
- 通用 System Prompt

适配文件目录见：

- [adapters](./adapters)

## 项目估算 Excel 化

`project-estimation-planner` 支持两种模式：

- 生成空白但带公式和结构的 Excel 工作簿
- 读取 Markdown PRD，自动生成第一版 Excel 估算表

## 说明

这个仓库是 GitHub 分享版源码结构。

为了兼容 Gemini / Antigravity 的运行方式，`skills/ai-product-toolkit/` 内保留了一份与运行态兼容的 `shared/`、`templates/` 镜像目录。  
仓库根目录下的 `shared/`、`templates/` 则更适合阅读、维护和对外展示。

这部分镜像属于**保留的运行兼容结构**，不是遗漏的重复文件。  
如果后续你只做 GitHub 展示、不再兼容 Gemini 直装模式，再考虑继续瘦身。

另外，仓库根目录下如有具体项目的 PRD、约束表、原型草稿等业务文档，它们属于**本地工作产物**，不属于技能包公开发布内容。  
当前 `.gitignore` 已默认排除这类文件，避免误提交到 GitHub。
