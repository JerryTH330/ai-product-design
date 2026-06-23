#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
from collections import defaultdict
from pathlib import Path

from openpyxl import load_workbook

from create_project_estimation_workbook import build_workbook


ROLE_COLUMNS = {
    "产品经理": "B",
    "UI设计": "C",
    "前端开发": "D",
    "后端开发": "E",
    "测试": "F",
    "算法/AI": "G",
    "数据开发/分析": "H",
    "实施/运维": "I",
}

PRICE_TIERS = {
    "basic": {
        "产品经理": 1200,
        "UI设计": 800,
        "前端开发": 1000,
        "后端开发": 1200,
        "测试": 800,
        "算法/AI": 1800,
        "数据开发/分析": 1200,
        "实施/运维": 900,
    },
    "median": {
        "产品经理": 1800,
        "UI设计": 1200,
        "前端开发": 1500,
        "后端开发": 1800,
        "测试": 1200,
        "算法/AI": 2600,
        "数据开发/分析": 1800,
        "实施/运维": 1300,
    },
    "premium": {
        "产品经理": 2500,
        "UI设计": 1800,
        "前端开发": 2200,
        "后端开发": 2600,
        "测试": 1800,
        "算法/AI": 4000,
        "数据开发/分析": 2600,
        "实施/运维": 1800,
    },
}

GENERIC_HEADINGS = {
    "执行摘要",
    "项目背景",
    "产品定义",
    "本期版本目标",
    "用户与权限",
    "核心业务场景",
    "业务流程",
    "产品架构",
    "功能清单",
    "详细功能需求",
    "核心数据设计",
    "非功能需求",
    "埋点与指标",
    "版本范围",
    "依赖与风险",
    "验收方案",
    "待确认项",
    "估算结论摘要",
}

RELEVANT_SECTION_KEYWORDS = ("功能", "模块", "能力", "页面", "场景", "P0", "版本范围", "产品架构", "详细需求")
IGNORE_SECTION_KEYWORDS = ("风险", "待确认", "背景", "指标", "验收", "非功能", "埋点")

FEATURE_PATTERNS = [
    ("ai", ("AI", "智能", "生成", "总结", "质检", "推荐", "抽取", "识别", "分析", "大模型")),
    ("dashboard", ("看板", "报表", "统计", "数据概览", "趋势", "图表")),
    ("workflow", ("审批", "审核", "流转", "状态", "任务", "工单", "流程")),
    ("permission", ("权限", "角色", "组织", "数据范围")),
    ("integration", ("接口", "同步", "对接", "推送", "Webhook", "导入", "导出", "上传")),
    ("config", ("配置", "规则", "模板", "策略")),
    ("detail", ("详情", "表单", "新建", "编辑", "列表", "查询", "筛选")),
    ("data", ("数据", "指标", "埋点", "报表", "口径", "导出")),
]


def round_half(value: float) -> float:
    return round(value * 2) / 2


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="根据 PRD Markdown 生成项目估算 Excel 初稿")
    parser.add_argument("prd_path", help="PRD Markdown 文件路径")
    parser.add_argument("output_path", help="输出的 .xlsx 文件路径")
    parser.add_argument("--project-name", help="覆盖项目名称")
    parser.add_argument("--version-name", help="覆盖版本名称")
    parser.add_argument("--pricing-tier", choices=("basic", "median", "premium"), default="median")
    parser.add_argument("--buffer", type=float, default=0.15, help="风险缓冲比例，默认 0.15")
    return parser.parse_args()


def read_text(path: Path) -> str:
    for encoding in ("utf-8", "utf-8-sig", "gbk"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    return path.read_text()


def normalize_text(value: str) -> str:
    value = re.sub(r"`+", "", value)
    value = re.sub(r"\[(.*?)\]\(.*?\)", r"\1", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip(" -*\t：:;；，,")


def is_relevant_section(path_titles: list[str]) -> bool:
    path_text = " / ".join(path_titles)
    if any(keyword in path_text for keyword in IGNORE_SECTION_KEYWORDS):
        return False
    return any(keyword in path_text for keyword in RELEVANT_SECTION_KEYWORDS)


def detect_pattern_flags(text: str) -> dict[str, bool]:
    return {
        name: any(keyword.lower() in text.lower() for keyword in keywords)
        for name, keywords in FEATURE_PATTERNS
    }


def parse_meta(text: str) -> dict[str, str]:
    patterns = {
        "project_name": [r"项目名称[：:]\s*(.+)", r"产品名称[：:]\s*(.+)", r"#\s+(.+)"],
        "version_name": [r"版本名称[：:]\s*(.+)", r"版本目标[：:]\s*(.+)", r"版本性质[：:]\s*(.+)"],
        "p0_scope": [r"本次\s*P0[：:]\s*(.+)", r"P0 功能[：:]\s*(.+)", r"MVP 范围[：:]\s*(.+)"],
        "excluded_scope": [r"明确不做[：:]\s*(.+)", r"不做清单[：:]\s*(.+)"],
        "core_user": [r"核心用户[：:]\s*(.+)"],
        "core_scenario": [r"核心场景[：:]\s*(.+)"],
    }
    results: dict[str, str] = {}
    lines = text.splitlines()
    for key, regexes in patterns.items():
        for regex in regexes:
            for line in lines:
                clean = normalize_text(line)
                match = re.match(regex, clean)
                if match:
                    results[key] = normalize_text(match.group(1))
                    break
            if key in results:
                break
    return results


def parse_features(text: str) -> list[dict[str, str]]:
    headings: list[tuple[int, str]] = []
    current_titles: list[str] = []
    features: list[dict[str, str]] = []

    def module_from_titles(titles: list[str]) -> str:
        for title in reversed(titles):
            clean = normalize_text(title)
            if clean and clean not in GENERIC_HEADINGS:
                return clean
        return "核心功能"

    lines = text.splitlines()
    for raw_line in lines:
        line = raw_line.rstrip()
        heading_match = re.match(r"^(#{1,6})\s+(.+)$", line)
        if heading_match:
            level = len(heading_match.group(1))
            title = normalize_text(heading_match.group(2))
            while headings and headings[-1][0] >= level:
                headings.pop()
            headings.append((level, title))
            current_titles = [item[1] for item in headings]
            if is_relevant_section(current_titles) and title not in GENERIC_HEADINGS:
                features.append({"module": module_from_titles(current_titles[:-1]), "feature": title})
            continue

        bullet_match = re.match(r"^\s*[-*]\s+(.+)$", line)
        numbered_match = re.match(r"^\s*\d+[.)、]\s+(.+)$", line)
        value_match = re.match(r"^(?:本次\s*P0|P0 功能|重点功能模块|功能模块)[：:]\s*(.+)$", normalize_text(line))

        candidate = None
        if bullet_match and is_relevant_section(current_titles):
            candidate = bullet_match.group(1)
        elif numbered_match and is_relevant_section(current_titles):
            candidate = numbered_match.group(1)
        elif value_match:
            items = re.split(r"[、/,，；;]", value_match.group(1))
            for item in items:
                item = normalize_text(item)
                if item:
                    features.append({"module": "P0范围", "feature": item})
        if candidate:
            clean = normalize_text(candidate)
            if len(clean) >= 3 and clean not in GENERIC_HEADINGS:
                features.append({"module": module_from_titles(current_titles), "feature": clean})

    deduped: list[dict[str, str]] = []
    seen = set()
    for item in features:
        key = (item["module"], item["feature"])
        if key not in seen:
            seen.add(key)
            deduped.append(item)
    return deduped[:30]


def estimate_role_days(feature_text: str) -> dict[str, float]:
    flags = detect_pattern_flags(feature_text)
    complexity = 1.0
    complexity += 0.5 if len(feature_text) >= 12 else 0.0
    complexity += 1.0 if flags["ai"] else 0.0
    complexity += 0.8 if flags["workflow"] else 0.0
    complexity += 0.8 if flags["permission"] else 0.0
    complexity += 0.8 if flags["integration"] else 0.0
    complexity += 0.6 if flags["dashboard"] else 0.0
    complexity += 0.6 if flags["config"] else 0.0
    complexity += 0.4 if flags["detail"] else 0.0
    complexity += 0.5 if flags["data"] else 0.0

    user_facing = flags["detail"] or flags["dashboard"] or flags["config"] or not (flags["integration"] and not flags["detail"])
    efforts = {
        "产品经理": round_half(0.5 + 0.25 * complexity),
        "UI设计": round_half((0.5 + 0.2 * complexity) if user_facing else 0.0),
        "前端开发": round_half((1.0 + 0.7 * complexity) if user_facing else (0.5 + 0.4 * complexity)),
        "后端开发": round_half(1.0 + 0.8 * complexity),
        "测试": round_half(0.5 + 0.45 * complexity),
        "算法/AI": round_half((1.0 + 1.0 * complexity) if flags["ai"] else 0.0),
        "数据开发/分析": round_half((0.5 + 0.55 * complexity) if (flags["data"] or flags["dashboard"] or flags["integration"]) else 0.0),
        "实施/运维": round_half(0.5 if (flags["integration"] or flags["permission"] or flags["ai"]) else 0.0),
    }
    return {role: days for role, days in efforts.items() if days > 0}


def split_role_tasks(role: str, total_days: float) -> list[tuple[str, float]]:
    templates = {
        "产品经理": ["需求澄清与范围确认", "验收口径与里程碑确认"],
        "UI设计": ["高保真界面设计", "交互状态补齐与设计走查"],
        "前端开发": ["页面与组件开发", "接口联调", "前端自测与修复"],
        "后端开发": ["数据结构与接口设计", "业务逻辑与权限实现", "联调修复"],
        "测试": ["测试用例设计", "主流程与异常测试"],
        "算法/AI": ["AI能力配置与Prompt设计", "效果调优与验证"],
        "数据开发/分析": ["数据口径与埋点设计", "报表/数据处理实现"],
        "实施/运维": ["上线准备与环境配置", "验收支持"],
    }
    names = templates[role]
    tasks: list[tuple[str, float]] = []
    remaining = total_days
    idx = 0
    while remaining > 0:
        chunk = min(2.0, remaining)
        if remaining - chunk < 0.5 and remaining - chunk > 0:
            chunk = remaining
        tasks.append((names[min(idx, len(names) - 1)], round_half(chunk)))
        remaining = round(remaining - chunk, 2)
        idx += 1
    return tasks


def build_feature_models(features: list[dict[str, str]]) -> list[dict]:
    models = []
    for item in features:
        feature = item["feature"]
        module = item["module"]
        role_days = estimate_role_days(feature)
        models.append({
            "module": module,
            "feature": feature,
            "role_days": role_days,
            "flags": detect_pattern_flags(feature),
        })
    return models


def fill_summary_sheet(wb, meta: dict[str, str], pricing_tier: str, buffer_value: float):
    ws = wb["汇总"]
    ws["B3"] = meta.get("project_name", "待补项目名称")
    ws["B4"] = meta.get("version_name", "MVP版本")
    ws["B5"] = "PRD自动生成第一版估算"
    ws["B6"] = {"basic": "基础版", "median": "中位版", "premium": "高配版"}[pricing_tier]
    ws["B7"] = buffer_value
    ws["B12"] = "建议 3-6 周，需结合并行度确认"
    ws["B15"] = meta.get("p0_scope", "需结合 PRD 补充")
    ws["B16"] = "非核心模块可后置至下一版本"
    ws["B17"] = meta.get("excluded_scope", "PRD 未明确时需人工确认")


def fill_effort_sheet(wb, models: list[dict]):
    ws = wb["人天评估"]
    row = 2
    for model in models:
        ws[f"A{row}"] = f"{model['module']} / {model['feature']}"
        for role, column in ROLE_COLUMNS.items():
            ws[f"{column}{row}"] = model["role_days"].get(role, 0)
        row += 1


def fill_cost_sheet(wb, pricing_tier: str):
    ws = wb["费用评估"]
    prices = PRICE_TIERS[pricing_tier]
    tier_name = {"basic": "基础版", "median": "中位版", "premium": "高配版"}[pricing_tier]
    row_map = {
        "产品经理": 2,
        "UI设计": 3,
        "前端开发": 4,
        "后端开发": 5,
        "测试": 6,
        "算法/AI": 7,
        "数据开发/分析": 8,
        "实施/运维": 9,
    }
    for role, row in row_map.items():
        ws[f"B{row}"] = prices[role]
        ws[f"E{row}"] = tier_name


def fill_schedule_sheet(wb, meta: dict[str, str], models: list[dict]):
    ws = wb["排期与风险"]
    flags_total = defaultdict(int)
    for model in models:
        for key, enabled in model["flags"].items():
            if enabled:
                flags_total[key] += 1

    ws["B3"] = "前端与后端可按模块并行，测试建议从首个核心模块联调后提前介入。"
    ws["B6"] = "关键路径通常为：需求确认 → UI/方案 → 前后端开发 → 联调测试 → 验收。"

    risks = ["需求边界仍可能变更", "历史系统改造复杂度需二次确认"]
    if flags_total["ai"]:
        risks.append("AI效果和提示词调优存在不确定性")
    if flags_total["integration"]:
        risks.append("外部接口/第三方系统依赖可能影响周期")
    if flags_total["permission"]:
        risks.append("多角色权限和组织数据范围规则容易低估")
    ws["B9"] = "；".join(risks)

    pending = []
    if meta.get("core_user"):
        pending.append(f"核心用户：{meta['core_user']}")
    else:
        pending.append("核心用户仍需确认")
    if meta.get("core_scenario"):
        pending.append(f"核心场景：{meta['core_scenario']}")
    else:
        pending.append("核心场景仍需确认")
    pending.append("如需正式报价，建议再校准岗位单价和缓冲比例")
    ws["B13"] = "；".join(pending)


def fill_wbs_sheet(wb, models: list[dict], pricing_tier: str):
    ws = wb["WBS明细"]
    role_prices = PRICE_TIERS[pricing_tier]
    row = 2
    last_task_code: dict[tuple[str, str], str] = {}

    for module_idx, model in enumerate(models, start=1):
        feature_idx = 1
        role_primary_codes: dict[str, str] = {}
        for role, total_days in model["role_days"].items():
            tasks = split_role_tasks(role, total_days)
            for task_idx, (task_name, task_days) in enumerate(tasks, start=1):
                task_code = f"{module_idx}.{feature_idx}.{len(role_primary_codes)+1}.{task_idx}"
                ws[f"A{row}"] = task_code
                ws[f"B{row}"] = model["module"]
                ws[f"C{row}"] = model["feature"]
                ws[f"D{row}"] = f"{role}-{task_name}"
                ws[f"E{row}"] = role
                ws[f"I{row}"] = task_days
                ws[f"J{row}"] = role_prices[role]
                ws[f"L{row}"] = task_name
                ws[f"M{row}"] = "任务完成并可进入下一环节"
                ws[f"N{row}"] = "待开始"

                depends = ""
                previous_same_role = last_task_code.get((model["feature"], role))
                if previous_same_role:
                    depends = previous_same_role
                elif role == "UI设计" and "产品经理" in role_primary_codes:
                    depends = role_primary_codes["产品经理"]
                elif role in ("前端开发", "后端开发", "算法/AI") and "产品经理" in role_primary_codes:
                    depends = role_primary_codes["产品经理"]
                elif role == "前端开发" and "UI设计" in role_primary_codes:
                    depends = role_primary_codes["UI设计"]
                elif role == "测试":
                    refs = [role_primary_codes.get("前端开发"), role_primary_codes.get("后端开发")]
                    depends = ",".join([ref for ref in refs if ref])
                elif role == "数据开发/分析" and "后端开发" in role_primary_codes:
                    depends = role_primary_codes["后端开发"]
                elif role == "实施/运维":
                    refs = [role_primary_codes.get("测试"), role_primary_codes.get("后端开发")]
                    depends = ",".join([ref for ref in refs if ref])
                ws[f"H{row}"] = depends
                ws[f"O{row}"] = "PRD 自动估算初稿"

                role_primary_codes.setdefault(role, task_code)
                last_task_code[(model["feature"], role)] = task_code
                row += 1


def generate_workbook(prd_path: Path, output_path: Path, project_name: str | None, version_name: str | None, pricing_tier: str, buffer_value: float):
    text = read_text(prd_path)
    meta = parse_meta(text)
    if project_name:
        meta["project_name"] = project_name
    if version_name:
        meta["version_name"] = version_name
    if not meta.get("project_name"):
        meta["project_name"] = prd_path.stem

    features = parse_features(text)
    if not features:
        features = [{"module": "核心功能", "feature": "需根据 PRD 手动补充第一版功能模块"}]

    models = build_feature_models(features)
    build_workbook(output_path)
    wb = load_workbook(output_path)
    fill_summary_sheet(wb, meta, pricing_tier, buffer_value)
    fill_effort_sheet(wb, models)
    fill_cost_sheet(wb, pricing_tier)
    fill_schedule_sheet(wb, meta, models)
    fill_wbs_sheet(wb, models, pricing_tier)
    wb.save(output_path)


def main():
    args = parse_args()
    prd_path = Path(args.prd_path).expanduser().resolve()
    output_path = Path(args.output_path).expanduser().resolve()
    if not prd_path.exists():
        raise SystemExit(f"PRD file not found: {prd_path}")
    if output_path.suffix.lower() != ".xlsx":
        raise SystemExit("Output file must end with .xlsx")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    generate_workbook(
        prd_path=prd_path,
        output_path=output_path,
        project_name=args.project_name,
        version_name=args.version_name,
        pricing_tier=args.pricing_tier,
        buffer_value=args.buffer,
    )
    print(output_path)


if __name__ == "__main__":
    main()
