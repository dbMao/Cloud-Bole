from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List
from uuid import uuid4

from .interview_prediction_fallback_bank import (
    FallbackQuestionBankItem,
    InterviewPredictionFallbackQuestionBank,
)
from .interview_prediction_provider import InterviewPredictionProvider
from .interview_prediction_types import (
    PredictionConfig,
    PredictedInterviewQuestion,
    ResumeAnalysisInput,
    ResumeAnalysisResult,
    ResumeInterviewPredictionSession,
    allocate_question_counts,
    build_empty_analysis_result,
    normalize_prediction_config,
    normalize_questions,
    normalize_resume_analysis_input,
    normalize_text,
)

AI_GENERATION_QUESTION_CAP = 20
TECH_STACK_KEYWORD_HINTS: List[tuple[str, tuple[str, ...]]] = [
    ("Java", ("java", "jvm")),
    ("Spring Boot", ("spring boot", "springboot", "spring cloud")),
    ("Python", ("python",)),
    ("FastAPI", ("fastapi",)),
    ("Django", ("django",)),
    ("Flask", ("flask",)),
    ("C++", ("c++", "cpp")),
    ("JavaScript", ("javascript",)),
    ("TypeScript", ("typescript",)),
    ("Vue", ("vue", "vue3", "nuxt")),
    ("React", ("react", "next.js", "nextjs")),
    ("Node.js", ("node.js", "nestjs", "nest.js", "node ")),
    ("MySQL", ("mysql",)),
    ("PostgreSQL", ("postgresql", "postgres")),
    ("Redis", ("redis",)),
    ("MongoDB", ("mongodb",)),
    ("SQL", ("sql",)),
    ("Docker", ("docker",)),
    ("Kubernetes", ("kubernetes", "k8s")),
    ("Linux", ("linux",)),
    ("Nginx", ("nginx",)),
    ("PyTorch", ("pytorch",)),
    ("TensorFlow", ("tensorflow",)),
    ("Transformer", ("transformer",)),
    ("机器学习", ("机器学习", "machine learning")),
    ("深度学习", ("深度学习", "deep learning")),
    ("自然语言处理", ("自然语言处理", "nlp")),
    ("推荐系统", ("推荐系统", "recommendation", "recsys")),
    ("搜索算法", ("搜索", "retrieval", "ranking")),
    ("渗透测试", ("渗透测试", "渗透", "penetration", "pentest")),
    ("漏洞扫描", ("漏洞扫描", "漏洞", "scanner")),
    ("Web 安全", ("web 安全", "web安全", "sql 注入", "sql注入", "xss", "csrf", "owasp")),
    ("Burp Suite", ("burp suite", "burp")),
    ("Nmap", ("nmap",)),
    ("Wireshark", ("wireshark",)),
    ("安全测试", ("安全测试",)),
    ("安全运营", ("安全运营", "soc", "蓝队", "研判")),
    ("应急响应", ("应急响应", "应急处置", "incident response")),
    ("内网渗透", ("内网渗透",)),
]
ROLE_BASED_TECH_HINTS: List[tuple[str, tuple[str, ...]]] = [
    ("安全", ("渗透测试", "Web 安全", "Linux", "Burp Suite")),
    ("测试", ("测试设计", "接口测试", "Linux")),
    ("前端", ("JavaScript", "TypeScript", "Vue", "React")),
    ("后端", ("Java", "Spring Boot", "MySQL", "Redis")),
    ("数据", ("Python", "SQL", "机器学习")),
]
TECH_LIKE_KEYWORDS = (
    "安全",
    "测试",
    "渗透",
    "漏洞",
    "扫描",
    "前端",
    "后端",
    "数据库",
    "缓存",
    "网络",
    "算法",
    "模型",
    "部署",
    "微服务",
    "并发",
    "推荐",
    "搜索",
)


class ResumeInterviewPredictionService:
    def __init__(
        self,
        *,
        analysis_provider: InterviewPredictionProvider,
        prediction_provider: InterviewPredictionProvider,
        fallback_question_bank: InterviewPredictionFallbackQuestionBank | None = None,
    ) -> None:
        self._analysis_provider = analysis_provider
        self._prediction_provider = prediction_provider
        self._fallback_question_bank = fallback_question_bank

    async def analyze_resume(
        self,
        resume_input: Dict[str, Any] | ResumeAnalysisInput | None,
        config: Dict[str, Any] | PredictionConfig | None,
    ) -> ResumeAnalysisResult:
        normalized_input = normalize_resume_analysis_input(
            resume_input if isinstance(resume_input, dict) else dict(resume_input or {})
        )
        normalized_config = normalize_prediction_config(
            config if isinstance(config, dict) else dict(config or {})
        )
        effective_input = self._inject_target_role(normalized_input, normalized_config["targetRole"])
        result = await self._analysis_provider.analyze_resume(effective_input, normalized_config)
        return self._review_analysis_result(result, normalized_config, effective_input)

    async def generate_questions(
        self,
        resume_input: Dict[str, Any] | ResumeAnalysisInput | None,
        analysis: Dict[str, Any] | ResumeAnalysisResult | None,
        config: Dict[str, Any] | PredictionConfig | None,
    ) -> ResumeInterviewPredictionSession:
        normalized_input = normalize_resume_analysis_input(
            resume_input if isinstance(resume_input, dict) else dict(resume_input or {})
        )
        normalized_config = normalize_prediction_config(
            config if isinstance(config, dict) else dict(config or {})
        )
        effective_input = self._inject_target_role(normalized_input, normalized_config["targetRole"])
        normalized_analysis = self._review_analysis_result(
            analysis or build_empty_analysis_result(),
            normalized_config,
            effective_input,
        )

        provider_config: PredictionConfig = dict(normalized_config)
        provider_config["questionCount"] = min(normalized_config["questionCount"], AI_GENERATION_QUESTION_CAP)
        provider_questions = await self._prediction_provider.generate_questions(
            effective_input,
            normalized_analysis,
            provider_config,
        )
        reviewed_questions = self._review_questions(provider_questions, normalized_config, effective_input)
        reviewed_questions = self._top_up_questions_with_fallback(
            reviewed_questions,
            effective_input,
            normalized_analysis,
            normalized_config,
        )
        if not reviewed_questions:
            raise RuntimeError("未生成可用押题结果，请稍后重试，或调整简历与 JD 后再试一次。")

        return {
            "id": f"prediction_{uuid4().hex}",
            "resumeId": normalize_text(effective_input.get("resumeId")),
            "source": effective_input.get("source", "resume_library"),
            "resumeTitle": normalize_text(effective_input.get("resumeTitle")) or "未命名简历",
            "targetRole": normalized_config["targetRole"],
            "analysis": normalized_analysis,
            "questions": reviewed_questions[: normalized_config["questionCount"]],
            "createdAt": datetime.now(timezone.utc).isoformat(),
        }

    async def run_prediction(
        self,
        resume_input: Dict[str, Any] | ResumeAnalysisInput | None,
        config: Dict[str, Any] | PredictionConfig | None,
    ) -> ResumeInterviewPredictionSession:
        normalized_input = normalize_resume_analysis_input(
            resume_input if isinstance(resume_input, dict) else dict(resume_input or {})
        )
        normalized_config = normalize_prediction_config(
            config if isinstance(config, dict) else dict(config or {})
        )
        analysis = await self.analyze_resume(normalized_input, normalized_config)
        return await self.generate_questions(normalized_input, analysis, normalized_config)

    def _inject_target_role(self, resume_input: ResumeAnalysisInput, target_role: str) -> ResumeAnalysisInput:
        next_input = dict(resume_input)
        next_input["targetRole"] = target_role
        return next_input

    def _review_analysis_result(
        self,
        analysis: Dict[str, Any] | ResumeAnalysisResult,
        config: PredictionConfig,
        resume_input: ResumeAnalysisInput | None = None,
    ) -> ResumeAnalysisResult:
        source = analysis if isinstance(analysis, dict) else dict(analysis)
        profile_summary = normalize_text(source.get("profileSummary"))
        strengths = self._normalize_list(source.get("strengths"), limit=6)
        risks = self._normalize_list(source.get("risks"), limit=6)
        core_stack = self._normalize_list(source.get("coreTechStack"), limit=10)
        if not core_stack:
            core_stack = self._infer_core_tech_stack(resume_input, config)

        reviewed: ResumeAnalysisResult = {
            "profileSummary": profile_summary
            or f"当前更适合围绕 {config['targetRole']} 岗位相关的真实项目、核心技术栈和风险点展开准备。",
            "strengths": strengths or ["简历里存在可继续深挖的项目经历和技能线索。"],
            "risks": risks or ["部分经历描述偏短，面试时需要主动补充背景、难点和结果。"],
            "coreTechStack": core_stack,
            "interviewPredictionPlan": allocate_question_counts(config["questionCount"]),
        }

        plan_source = (
            source.get("interviewPredictionPlan")
            if isinstance(source.get("interviewPredictionPlan"), dict)
            else {}
        )
        total = 0
        for key in reviewed["interviewPredictionPlan"]:
            raw = plan_source.get(key) if isinstance(plan_source, dict) else 0
            try:
                value = int(raw)
            except (TypeError, ValueError):
                value = reviewed["interviewPredictionPlan"][key]
            reviewed["interviewPredictionPlan"][key] = max(0, value)  # type: ignore[index]
            total += reviewed["interviewPredictionPlan"][key]

        if total <= 0:
            reviewed["interviewPredictionPlan"] = allocate_question_counts(config["questionCount"])

        return reviewed

    def _infer_core_tech_stack(
        self,
        resume_input: ResumeAnalysisInput | None,
        config: PredictionConfig,
    ) -> List[str]:
        if not resume_input:
            return self._fallback_stack_from_role(config["targetRole"])

        structured = resume_input.get("structuredResume") or {}
        candidates: List[str] = []
        seen: set[str] = set()

        def append_candidate(value: Any) -> None:
            cleaned = normalize_text(value)
            if not cleaned or len(cleaned) > 32:
                return
            lowered = cleaned.casefold()
            if lowered in seen:
                return
            tech_like = any("a" <= char.lower() <= "z" for char in cleaned) or any(
                keyword in cleaned for keyword in TECH_LIKE_KEYWORDS
            )
            if not tech_like:
                return
            seen.add(lowered)
            candidates.append(cleaned)

        skill_items = structured.get("skills", [])
        if isinstance(skill_items, list):
            for item in skill_items:
                if isinstance(item, dict):
                    append_candidate(
                        item.get("name")
                        or item.get("label")
                        or item.get("skillName")
                        or item.get("title")
                    )
                else:
                    append_candidate(item)

        text_parts: List[str] = [
            normalize_text(resume_input.get("rawText")),
            normalize_text(resume_input.get("jobDescription")),
            normalize_text(resume_input.get("targetRole")),
        ]
        for section_key in ("projects", "internships", "workExperiences", "campusExperiences"):
            section_items = structured.get(section_key)
            if not isinstance(section_items, list):
                continue
            for item in section_items[:6]:
                if not isinstance(item, dict):
                    continue
                for value in item.values():
                    if isinstance(value, (str, int, float)):
                        text_parts.append(str(value))
                    elif isinstance(value, list):
                        text_parts.extend(
                            str(entry) for entry in value if isinstance(entry, (str, int, float))
                        )

        lowered_blob = "\n".join(part for part in text_parts if part).lower()
        for canonical, aliases in TECH_STACK_KEYWORD_HINTS:
            if any(alias.lower() in lowered_blob for alias in aliases):
                append_candidate(canonical)
            if len(candidates) >= 8:
                return candidates[:8]

        if candidates:
            return candidates[:8]
        return self._fallback_stack_from_role(config["targetRole"])

    def _fallback_stack_from_role(self, target_role: str) -> List[str]:
        lowered_role = normalize_text(target_role).lower()
        for keyword, defaults in ROLE_BASED_TECH_HINTS:
            if keyword in lowered_role:
                return list(defaults)
        return ["将根据简历技能与岗位要求补齐"]

    def _top_up_questions_with_fallback(
        self,
        questions: List[PredictedInterviewQuestion],
        resume_input: ResumeAnalysisInput,
        analysis: ResumeAnalysisResult,
        config: PredictionConfig,
    ) -> List[PredictedInterviewQuestion]:
        if len(questions) >= config["questionCount"]:
            return questions

        fallback_questions = self._build_question_bank_fallback_questions(
            resume_input,
            analysis,
            config,
        )
        if not questions:
            return fallback_questions[: config["questionCount"]]
        if not fallback_questions:
            return questions

        merged = list(questions)
        seen_questions = {
            normalize_text(item.get("question")).casefold()
            for item in questions
            if normalize_text(item.get("question"))
        }
        for item in fallback_questions:
            normalized_question = normalize_text(item.get("question"))
            lowered = normalized_question.casefold()
            if not normalized_question or lowered in seen_questions:
                continue
            seen_questions.add(lowered)
            merged.append(item)
            if len(merged) >= config["questionCount"]:
                break
        return merged

    def _build_question_bank_fallback_questions(
        self,
        resume_input: ResumeAnalysisInput,
        analysis: ResumeAnalysisResult,
        config: PredictionConfig,
    ) -> List[PredictedInterviewQuestion]:
        if self._fallback_question_bank is None:
            return []

        query_text = self._build_fallback_query(resume_input, analysis, config)
        fallback_items = self._fallback_question_bank.search(
            config["targetRole"],
            query_text,
            limit=max(config["questionCount"] * 4, config["questionCount"]),
        )
        if not fallback_items:
            fallback_items = self._fallback_question_bank.role_items(config["targetRole"])
        if not fallback_items:
            return []

        converted: List[PredictedInterviewQuestion] = []
        seen_questions: set[str] = set()
        for item in fallback_items:
            question_text = normalize_text(item.question)
            lowered = question_text.casefold()
            if not question_text or lowered in seen_questions:
                continue
            seen_questions.add(lowered)
            mapped_category = self._map_question_bank_category(item)
            converted.append(
                {
                    "id": f"fallback_{item.id}",
                    "resumeId": normalize_text(resume_input.get("resumeId")),
                    "source": resume_input.get("source", "resume_library"),
                    "targetRole": config["targetRole"],
                    "category": mapped_category,
                    "difficulty": config["difficulty"],
                    "question": question_text,
                    "whyThisQuestion": self._build_fallback_reason(mapped_category, analysis, config),
                    "sourceSections": [self._default_section_for_category(mapped_category)],
                    "sourceEvidence": self._build_fallback_evidence(resume_input, analysis, mapped_category),
                    "referenceAnswer": self._build_reference_answer(item.answer_points),
                    "bonusPoints": self._build_bonus_points(mapped_category),
                    "followUps": self._normalize_list(item.follow_up, limit=5),
                    "tags": self._normalize_list(item.tags, limit=6),
                }
            )
            if len(converted) >= config["questionCount"]:
                break
        return converted

    def _build_fallback_query(
        self,
        resume_input: ResumeAnalysisInput,
        analysis: ResumeAnalysisResult,
        config: PredictionConfig,
    ) -> str:
        parts: List[str] = [config["targetRole"]]
        job_description = normalize_text(resume_input.get("jobDescription"))
        if job_description:
            parts.append(job_description[:240])
        raw_text = normalize_text(resume_input.get("rawText"))
        if raw_text:
            parts.append(raw_text[:360])

        structured = resume_input.get("structuredResume") or {}
        for section_key in ("projects", "internships", "workExperiences"):
            section_items = structured.get(section_key)
            if not isinstance(section_items, list):
                continue
            for item in section_items[:2]:
                if not isinstance(item, dict):
                    continue
                parts.extend(
                    [
                        normalize_text(item.get("name")),
                        normalize_text(item.get("company")),
                        normalize_text(item.get("role")),
                        normalize_text(item.get("title")),
                    ]
                )

        skill_items = structured.get("skills", [])
        if isinstance(skill_items, list):
            for item in skill_items[:6]:
                if isinstance(item, dict):
                    parts.append(
                        normalize_text(
                            item.get("name")
                            or item.get("label")
                            or item.get("skillName")
                            or item.get("title")
                        )
                    )
                else:
                    parts.append(normalize_text(item))

        parts.extend(analysis.get("coreTechStack", [])[:6])
        parts.extend(analysis.get("strengths", [])[:3])
        parts.extend(analysis.get("risks", [])[:2])
        return " ".join(part for part in parts if part)

    def _map_question_bank_category(self, item: FallbackQuestionBankItem) -> str:
        raw_category = normalize_text(item.category).lower()
        text = f"{item.question} {' '.join(item.tags)}".lower()
        if raw_category == "behavioral":
            return "behavioral"
        if "实习" in text or "intern" in text:
            return "internship"
        if raw_category == "risk" or any(
            keyword in text
            for keyword in ("风险", "故障", "异常", "告警", "白屏", "崩溃", "恢复", "止损", "risk", "incident")
        ):
            return "risk"
        if raw_category == "scenario":
            return "project"
        return "skill"

    def _build_fallback_reason(
        self,
        category: str,
        analysis: ResumeAnalysisResult,
        config: PredictionConfig,
    ) -> str:
        if category == "behavioral":
            return f"这道题用于补齐 {config['targetRole']} 岗位常见的协作表达、推进过程和复盘能力。"
        if category == "project":
            return "这道题更贴近真实项目落地场景，适合结合你的经历说明方案、排查和取舍。"
        if category == "internship":
            return "这道题会把实习或项目执行过程追问得更细，帮助你补足一线细节。"
        if category == "risk":
            return "这道题用于提前覆盖简历里最容易被追问或被质疑的风险点。"
        core_stack = analysis.get("coreTechStack", [])[:2]
        if core_stack:
            return f"这道题和你的目标岗位及核心技术栈 {', '.join(core_stack)} 直接相关。"
        return f"这道题用于补足 {config['targetRole']} 岗位的高频基础考点。"

    def _build_fallback_evidence(
        self,
        resume_input: ResumeAnalysisInput,
        analysis: ResumeAnalysisResult,
        category: str,
    ) -> List[str]:
        evidence: List[str] = []
        structured = resume_input.get("structuredResume") or {}

        if category == "project":
            project_items = structured.get("projects", [])
            if isinstance(project_items, list):
                for project in project_items[:2]:
                    if not isinstance(project, dict):
                        continue
                    name = normalize_text(project.get("name"))
                    role = normalize_text(project.get("role"))
                    if name:
                        evidence.append(name if not role else f"{name} / {role}")
        elif category == "internship":
            internship_items = structured.get("internships", [])
            if isinstance(internship_items, list):
                for internship in internship_items[:2]:
                    if not isinstance(internship, dict):
                        continue
                    company = normalize_text(internship.get("company"))
                    role = normalize_text(internship.get("role") or internship.get("title"))
                    if company:
                        evidence.append(company if not role else f"{company} / {role}")

        if not evidence:
            evidence.extend(analysis.get("coreTechStack", [])[:3])
        if not evidence:
            evidence.extend(analysis.get("strengths", [])[:2])
        if not evidence:
            evidence.append(
                normalize_text(resume_input.get("targetRole"))
                or normalize_text(resume_input.get("resumeTitle"))
                or "当前简历内容"
            )
        return self._normalize_list(evidence, limit=5)

    def _build_reference_answer(self, answer_points: List[str] | Any) -> str:
        normalized_points = self._normalize_list(answer_points, limit=4)
        if not normalized_points:
            return "建议先交代背景，再说明方案、关键实现、风险控制和最终结果。"
        return "\n".join(f"- {point}" for point in normalized_points)

    def _build_bonus_points(self, category: str) -> List[str]:
        if category == "behavioral":
            return ["尽量用真实案例回答", "补充结果与复盘收获"]
        if category == "project":
            return ["说明排查顺序和优先级", "补充方案取舍与止损思路"]
        if category == "risk":
            return ["先承认边界，再补足证据", "避免为了圆答案而编造细节"]
        return ["结合真实项目举例说明", "补充实际优化或排查经验"]

    def _review_questions(
        self,
        questions: List[Dict[str, Any]],
        config: PredictionConfig,
        resume_input: ResumeAnalysisInput,
    ) -> List[PredictedInterviewQuestion]:
        reviewed = normalize_questions(
            questions,
            resume_id=normalize_text(resume_input.get("resumeId")),
            source=resume_input.get("source", "resume_library"),
            target_role=config["targetRole"],
            difficulty=config["difficulty"],
            limit=config["questionCount"],
        )
        completed: List[PredictedInterviewQuestion] = []
        for item in reviewed:
            category = normalize_text(item.get("category")).lower()
            source_sections = self._normalize_list(item.get("sourceSections"), limit=4)
            source_evidence = self._normalize_list(item.get("sourceEvidence"), limit=5)
            if not source_sections:
                source_sections = [self._default_section_for_category(category)]
            if not source_evidence:
                source_evidence = ["简历中存在相关经历或关键词"]
            completed.append(
                {
                    **item,
                    "sourceSections": source_sections,
                    "sourceEvidence": source_evidence,
                    "bonusPoints": self._normalize_list(item.get("bonusPoints"), limit=5),
                    "followUps": self._normalize_list(item.get("followUps"), limit=5),
                    "tags": self._normalize_list(item.get("tags"), limit=6),
                    "difficulty": config["difficulty"],
                    "targetRole": config["targetRole"],
                }
            )
        return completed

    def _normalize_list(self, value: Any, *, limit: int) -> List[str]:
        if isinstance(value, list):
            raw_items = value
        elif isinstance(value, str):
            raw_items = value.splitlines()
        else:
            raw_items = []

        normalized: List[str] = []
        seen: set[str] = set()
        for item in raw_items:
            cleaned = normalize_text(item)
            if not cleaned:
                continue
            lowered = cleaned.casefold()
            if lowered in seen:
                continue
            seen.add(lowered)
            normalized.append(cleaned)
            if len(normalized) >= limit:
                break
        return normalized

    def _default_section_for_category(self, category: str) -> str:
        if category == "project":
            return "projects"
        if category == "skill":
            return "skills"
        if category == "internship":
            return "internships"
        return "personalInfo"
