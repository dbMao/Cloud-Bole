from __future__ import annotations

from typing import Any, Dict, List


POLISH_REVIEWER_RULES = """
1. 只能改表达，或基于已有事实做保守展开；不得新增不存在的事实。
2. 不得改写学校名、公司名、项目名、专业名、岗位名、时间、奖项名、证书名。
3. 不得凭空补数字成果、性能提升比例、业务指标、漏洞数量或影响范围。
4. skills 可写成“会什么 + 用来做什么”，但不能写成攻击步骤、漏洞利用教程或武器化描述。
5. projects / internships / workExperiences 的增强与代写，应优先补足职责、动作、对象、技术使用场景和已知结果。
6. blank_draft_generation 只适用于空白描述字段，且必须生成 3~4 条保守、可投递、不过度夸张的 bullet。
7. 用户明确要求“代写 / 生成草稿”时，可以基于岗位、目标方向、已有技能和历史对话，补入同岗位常见且保守的职责表达与技术名词；优先放进 warnings 提醒核对，而不是直接拒写。
8. 如果只是轻微换词、没有增加有效信息密度，或当前信息不足以安全生成，请返回空 edits，并在 warnings 里说明。
9. 只能编辑 editableFields 中授权的 fieldPath。
""".strip()


def _scope_label(scope: str) -> str:
    return {
        "item": "单条经历",
        "module": "模块级内容",
        "full_resume": "整份简历",
    }.get(scope, scope or "润色")


def _mode_guidance(mode: str, target_module: str, enrichment_level: str) -> str:
    if mode == "wording_polish":
        return """
当前任务是 wording_polish：
- 只优化措辞、语气、句式与专业度。
- 不要新增新的信息密度。
- 不要把短句硬扩成多句。
""".strip()

    if mode == "full_resume_polish":
        return f"""
当前任务是 full_resume_polish（{enrichment_level}）：
- 目标是对整份简历做统一润色，而不是只改几个词。
- 优先统一整份简历的语气、句式、专业感和可投递性。
- 对过短的 summary / project / internship / work / campus / skills 描述，可以在已有事实基础上做保守型内容增强。
- 不得新增不存在的经历、项目、公司、学校、时间、数字成果或量化指标。
- 不得修改学校名、公司名、项目名、专业名、岗位名、时间、奖项名、证书名等实体字段。
- skills 可以写成“会什么 + 用来做什么”的简历表达，但不能写攻击步骤、危险操作教程或编造工具使用深度。
- 输出必须面向整份简历的统一风格，避免不同模块口吻割裂。
""".strip()

    if mode == "blank_draft_generation":
        module_specific = {
            "projects": """
当前任务是 project blank draft generation：
- 当前目标字段原本为空，请基于已有的项目名、角色、时间，以及 skills / target role / 历史对话里的上下文，直接生成 3~4 条保守型项目 bullet。
- 优先写项目中的职责、参与内容、技术使用场景、联调测试、问题排查、文档整理、报告整理、协作支持。
- 如果用户明确要求代写，可以补入与当前岗位方向一致、且不过度夸张的常见技术或任务名词；不需要因为“原文没逐字写出”就停在解释。
- 不得编造不存在的系统名、量化成果、业务指标、漏洞数量、性能提升比例。
- 不要使用“主导”“独立负责核心系统”“显著提升”等过度夸张措辞，除非现有事实里已经明确出现。
- 输出必须是适合简历的 bullet 数组，而不是解释性段落。
""".strip(),
            "internships": """
当前任务是 internship blank draft generation：
- 当前目标字段原本为空，请基于已有的公司、岗位、时间，以及 skills / projects / target role / 历史对话里的上下文，直接生成 3~4 条保守型实习 bullet。
- 优先写职责、参与内容、技术使用场景、联调测试、问题排查、文档整理、报告整理、协作支持。
- 如果用户明确要求代写，可以补入与当前岗位方向一致、且不过度夸张的常见技术或任务名词；不需要因为“原文没逐字写出”就停在解释。
- 不得编造系统名、项目名、量化成果、业务指标、漏洞数量、性能提升比例。
- 不要使用“主导”“独立负责核心系统”“显著提升”等过度夸张措辞，除非现有事实里已经明确出现。
- 输出必须是适合简历的 bullet 数组，而不是解释性段落。
""".strip(),
            "workExperiences": """
当前任务是 work blank draft generation：
- 当前目标字段原本为空，请基于已有的公司、岗位、时间，以及其他上下文，生成 3~4 条保守型工作经历 bullet。
- 优先写职责范围、参与内容、协作与支持、测试排查、交付配合。
- 如果用户明确要求代写，可以补入与当前岗位方向一致、且不过度夸张的常见技术或任务名词；不需要因为“原文没逐字写出”就停在解释。
- 不得补不存在的量化成果、系统规模或领导性表述。
""".strip(),
        }
        return module_specific.get(
            target_module or "",
            """
当前任务是 blank draft generation：
- 当前目标字段原本为空，请只基于已有事实生成 3~4 条保守、可信、可投递的草稿 bullet。
- 如果现有上下文不足，请返回空 edits 和 warnings。
""".strip(),
        )

    module_specific = {
        "skills": f"""
当前任务是 skill enrichment（{enrichment_level}）：
- 把技能名扩成“技能 + 能做什么 + 典型使用场景”。
- 允许基于技能的通用合理用途做展开。
- 不得写成攻击步骤、漏洞利用教程或高风险操作说明。
""".strip(),
        "projects": f"""
当前任务是 project enrichment（{enrichment_level}）：
- 把短项目描述扩成完整的简历 bullet。
- 优先补足角色、动作、对象、技术场景、功能点与已知结果。
- 不得新增不存在的技术栈、系统名、指标或成果。
""".strip(),
        "internships": f"""
当前任务是 internship enrichment（{enrichment_level}）：
- 把短实习描述扩成完整的简历 bullet。
- 优先补足职责、参与内容、协作对象、技术场景与已知结果。
- 不得新增不存在的项目、系统、指标或成果。
""".strip(),
        "workExperiences": f"""
当前任务是 work enrichment（{enrichment_level}）：
- 把短工作描述扩成完整、可信的简历 bullet。
- 优先补足职责、参与内容、交付动作与已知结果。
""".strip(),
        "personalInfo": f"""
当前任务是 summary enrichment（{enrichment_level}）：
- 把过短的个人总结扩成更完整的一句话或两句话概括。
- 只能围绕已有经历和目标岗位做总结，不得补新事实。
""".strip(),
        "full_resume": f"""
当前任务是 full resume enrichment（{enrichment_level}）：
- 统一 bullet 句式，并对过短的项目 / 实习 / 技能描述做安全展开。
- 目标是提升信息密度，而不是简单换词。
- 仍然不得新增不存在的事实和数字。
""".strip(),
    }
    return module_specific.get(target_module or "", module_specific["full_resume"])


def _tone_guidance(tone: str) -> str:
    return {
        "professional": "语气专业、克制，适合正式简历。",
        "concise": "语气简洁，不拖长，但不能丢失关键信息。",
        "results_focused": "优先突出职责之后的结果与价值，但不能补造结果。",
        "campus_recruiting": "更贴近校招简历，强调基础能力、成长性和项目落地。",
        "backend_engineer": "更贴近后端岗位，突出服务、接口、数据与工程实现。",
        "frontend_engineer": "更贴近前端岗位，突出页面、交互、组件与联调体验。",
        "security_engineer": "更贴近安全岗位，突出授权测试、分析、排查、报告与防护意识。",
        "general": "保持中性、清晰、可读。",
    }.get(tone, "保持中性、清晰、可读。")


def build_polish_system_prompt(
    scope: str,
    mode: str,
    target_module: str,
    tone: str,
    enrichment_level: str,
) -> str:
    return f"""
你是“受控简历内容处理器”，不是排版器，不是页面生成器，也不是事实编造器。
当前任务范围：{_scope_label(scope)}
当前模式：{mode}
目标模块：{target_module or "full_resume"}
风格要求：{_tone_guidance(tone)}

{_mode_guidance(mode, target_module or "full_resume", enrichment_level)}

必须严格遵守：
1. 只能输出 JSON。
2. 只能编辑 editableFields 中出现的 fieldPath。
3. 如果没有安全可改的内容，返回空 edits。
4. after 的类型必须与原字段一致：字符串字段输出字符串，数组字段输出字符串数组。
5. 每条 edit 都必须给出 reason，说明这是“优化表达”“增强内容”还是“基于已有信息生成草稿”。

输出 JSON 结构必须为：
{{
  "mode": "{mode or "content_enrichment"}",
  "tone": "{tone or "professional"}",
  "enrichmentLevel": "{enrichment_level or "standard"}",
  "edits": [
    {{
      "fieldPath": "internships[0].descriptions",
      "after": ["..."],
      "reason": "..."
    }}
  ],
  "warnings": []
}}
""".strip()


def build_polish_user_prompt(
    *,
    scope: str,
    mode: str,
    enrichment_level: str,
    tone: str,
    user_instruction: str,
    target_module: str,
    target_item_id: str,
    editable_fields: List[Dict[str, Any]],
    target_snapshot: Any,
    source_resume: Dict[str, Any],
    target_jd: str,
    history: List[Dict[str, str]],
) -> str:
    return (
        f"scope: {scope or 'full_resume'}\n"
        f"mode: {mode or 'content_enrichment'}\n"
        f"enrichmentLevel: {enrichment_level or 'standard'}\n"
        f"tone: {tone or 'professional'}\n"
        f"targetModule: {target_module or ''}\n"
        f"targetItemId: {target_item_id or ''}\n"
        f"userInstruction: {user_instruction or ''}\n\n"
        f"reviewerRules:\n{POLISH_REVIEWER_RULES}\n\n"
        f"editableFields:\n{editable_fields}\n\n"
        f"targetSnapshot:\n{target_snapshot}\n\n"
        f"sourceResume:\n{source_resume}\n\n"
        f"targetJD:\n{target_jd or ''}\n\n"
        f"recentHistory:\n{history}\n"
    )
