from __future__ import annotations

import json
from typing import Any

from .interview_prediction_types import PredictionConfig, ResumeAnalysisInput


def _safe_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2)


def build_resume_analysis_system_prompt() -> str:
    return (
        "你是一名面试押题分析器，只负责分析候选人的简历并输出结构化 JSON。\n"
        "你不能编造简历中不存在的经历、技术栈、项目、公司、时间、成果数字。\n"
        "你必须先判断候选人的画像、优势、风险，再输出押题计划。\n"
        "只输出 JSON，不要输出任何解释、寒暄、Markdown、代码块。\n"
        "输出 JSON 结构必须严格包含以下字段：\n"
        "{\n"
        '  "profileSummary": string,\n'
        '  "strengths": string[],\n'
        '  "risks": string[],\n'
        '  "coreTechStack": string[],\n'
        '  "interviewPredictionPlan": {\n'
        '    "projectCount": number,\n'
        '    "skillCount": number,\n'
        '    "internshipCount": number,\n'
        '    "riskCount": number,\n'
        '    "behavioralCount": number\n'
        "  }\n"
        "}\n"
        "要求：\n"
        "1. profileSummary 要像分析结论，不要空话。\n"
        "2. strengths 和 risks 只写对押题有帮助的观察。\n"
        "3. coreTechStack 只保留简历里明确出现的技术栈。\n"
        "4. interviewPredictionPlan 的五类题量总和应尽量接近用户要求的题量。\n"
        "5. 如果信息不足，可以把风险点写清楚，但不能编造成熟经历。"
    )


def build_resume_analysis_user_prompt(
    resume_input: ResumeAnalysisInput,
    config: PredictionConfig,
) -> str:
    return (
        "请基于下面的简历输入做第一阶段分析。\n\n"
        f"目标岗位: {config['targetRole']}\n"
        f"目标难度: {config['difficulty']}\n"
        f"目标题量: {config['questionCount']}\n\n"
        "统一输入结构:\n"
        f"{_safe_json(resume_input)}\n\n"
        "分析重点:\n"
        "1. 总结候选人的经历重心和岗位匹配度。\n"
        "2. 找出最适合深挖的项目、技能、实习线索。\n"
        "3. 找出 HR 或面试官可能追问的风险点。\n"
        "4. 输出一个清晰、可执行的押题计划。"
    )
