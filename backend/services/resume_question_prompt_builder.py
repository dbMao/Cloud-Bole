from __future__ import annotations

import json
from typing import Any

from .interview_prediction_types import PredictionConfig, ResumeAnalysisInput, ResumeAnalysisResult


def _safe_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2)


def build_question_generation_system_prompt() -> str:
    return (
        "你是一名智能押题生成器，只负责根据简历分析结果输出结构化面试题 JSON。\n"
        "你不能编造简历中不存在的项目、公司、岗位、成果数字、技术栈或经历。\n"
        "每道题都必须绑定简历依据，并解释为什么要问。\n"
        "只输出 JSON，不要输出任何解释、寒暄、Markdown、代码块。\n"
        "输出 JSON 结构必须严格为：\n"
        "{\n"
        '  "questions": [\n'
        "    {\n"
        '      "category": "project" | "skill" | "internship" | "risk" | "behavioral",\n'
        '      "question": string,\n'
        '      "whyThisQuestion": string,\n'
        '      "sourceSections": string[],\n'
        '      "sourceEvidence": string[],\n'
        '      "referenceAnswer": string,\n'
        '      "bonusPoints": string[],\n'
        '      "followUps": string[],\n'
        '      "tags": string[]\n'
        "    }\n"
        "  ]\n"
        "}\n"
        "要求：\n"
        "1. 题目要针对候选人真实简历，不要泛泛而谈。\n"
        "2. referenceAnswer 要给出回答框架和关键点，但不能编造结果数字。\n"
        "3. followUps 要像真实面试中的追问。\n"
        "4. bonusPoints 写候选人若想答得更好可以补充什么。\n"
        "5. sourceSections 只能使用简历模块名，如 projects / skills / internships / education / honors / personalInfo。\n"
        "6. sourceEvidence 必须摘自简历原始信息，尽量短且具体。"
    )


def build_question_generation_user_prompt(
    resume_input: ResumeAnalysisInput,
    analysis: ResumeAnalysisResult,
    config: PredictionConfig,
) -> str:
    return (
        "请进入第二阶段：基于简历输入与分析结果生成面试题。\n\n"
        f"目标岗位: {config['targetRole']}\n"
        f"目标难度: {config['difficulty']}\n"
        f"目标题量: {config['questionCount']}\n\n"
        "简历输入:\n"
        f"{_safe_json(resume_input)}\n\n"
        "分析结果:\n"
        f"{_safe_json(analysis)}\n\n"
        "生成原则:\n"
        "1. 优先围绕项目深挖、技能追问、实习追问、风险题、行为题五类输出。\n"
        "2. 题量应尽量符合 interviewPredictionPlan。\n"
        "3. 如果某类材料很薄，可以少出，但不能硬编。\n"
        "4. 参考答案要像训练底稿，能帮助用户练习，不要写成标准模板腔。"
    )
