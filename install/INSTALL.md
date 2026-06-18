# 安装说明

本仓库同时面向两类使用方式：

1. **GitHub 阅读 / 二次维护**
2. **安装到本地 AI 工具中直接使用**

---

## 一、安装矩阵

| 工具 | 适配文件 | 推荐安装位置 | 触发方式 |
|------|----------|--------------|----------|
| Kiro | `adapters/kiro.md` | 对应命令或规则目录 | 对话中描述需求 / 自定义命令 |
| Claude Code | `adapters/claude-code.md` | `~/.claude/commands/` 或项目规则目录 | 对话中描述需求 / 自定义命令 |
| OpenAI Codex CLI | `adapters/codex.md` | `~/.codex/instructions.md` | 对话中描述需求 |
| Cursor | `adapters/cursor.mdc` | `.cursor/rules/` | 对话中描述需求 |
| Windsurf | `adapters/windsurf.md` | `.windsurf/rules/` | 对话中描述需求 |
| Trae | `adapters/trae.md` | `.trae/rules/` | 对话中描述需求 |
| Gemini / Antigravity | `adapters/antigravity.md` | 项目根目录 `GEMINI.md` 或技能目录 | 对话中描述需求 |
| 通用 AI 工具 | `adapters/system-prompt.md` | 系统提示词 / 自定义规则 | 对话中描述需求 |

---

## 二、Gemini / Antigravity 安装

这是当前最推荐的安装方式，因为本仓库里的 skill 原始内容就是从 Gemini 运行态整理出来的。

### 安装目标目录

```text
~/.gemini/config/skills/
```

### 安装步骤

1. 复制以下目录到 `~/.gemini/config/skills/`

```text
skills/ai-product-toolkit
skills/ai-product-0to1
skills/requirement-architect
skills/ai-prd-writer
skills/ai-prd-review
skills/ai-prototype-designer
```

2. 保持目录名不变

3. 直接在对话中描述需求，或明确说：

- “用 ai-product-toolkit”
- “用 ai-product-0to1 做分析”
- “用 ai-prd-writer 写 PRD”

### 说明

为了兼容 Gemini 运行结构，`skills/ai-product-toolkit/` 里已经带有运行所需的 `shared/`、`templates/` 镜像目录。  
所以 Gemini 安装时，优先复制 `skills/` 目录里的内容即可。

这也是为什么发布前没有删除 `skills/ai-product-toolkit/` 下的这两组镜像目录。

---

## 三、Codex CLI 安装

### 安装文件

复制：

```text
adapters/codex.md
```

到：

```text
~/.codex/instructions.md
```

### 使用方式

1. 本地保留本仓库
2. 让 Codex 在本仓库内工作
3. 通过对话描述需求，例如：

- “先做 0-1 需求分析，再写 PRD”
- “检查这份 PRD 能不能进原型”
- “评估这个临时需求该不该做”

---

## 四、Cursor / Windsurf / Trae 安装

将对应适配文件复制到项目规则目录：

- Cursor：`adapters/cursor.mdc` → `.cursor/rules/`
- Windsurf：`adapters/windsurf.md` → `.windsurf/rules/`
- Trae：`adapters/trae.md` → `.trae/rules/`

建议同时把本仓库作为工作区打开，方便工具读取：

- `skills/`
- `shared/`
- `templates/`

---

## 五、Claude Code / Kiro 安装

将对应适配文件复制到命令或规则目录：

- Claude Code：`adapters/claude-code.md`
- Kiro：`adapters/kiro.md`

如果你的环境支持自定义命令，可以把它们作为“产品设计工作流入口”命令使用。

---

## 六、通用 AI 工具安装

如果工具不支持 Skill 目录机制，可以直接使用：

```text
adapters/system-prompt.md
```

把其中内容作为系统提示词或长期规则，然后把本仓库作为上下文文件仓库使用。

---

## 七、推荐用法

### 用总控

适合完整链路：

```text
需求 → 分析 → PRD → 检查 → 原型
```

入口：

```text
skills/ai-product-toolkit/
```

### 用独立 skill

适合单点任务：

- 0-1 分析：`skills/ai-product-0to1/`
- 已有需求评估：`skills/requirement-architect/`
- PRD：`skills/ai-prd-writer/`
- PRD 检查：`skills/ai-prd-review/`
- 原型：`skills/ai-prototype-designer/`
