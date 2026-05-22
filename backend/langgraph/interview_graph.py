from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict, List

from backend.config import Settings
from backend.langgraph.state import InterviewState
from backend.services.agentic_interview import AgenticInterviewService
from backend.services.knowledge import KnowledgeBase


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


def _role_defaults(role: str) -> Dict[str, List[str]]:
    normalized_role = KnowledgeBase.normalize_role(role)
    if normalized_role == "java_backend":
        return {
            "strengths": ["表达比较稳定", "具备基础后端开发概念"],
            "weaknesses": ["需要补强 Java 基础、并发或 JVM 相关知识", "回答里项目指标和架构权衡不够具体"],
            "suggestions": ["复盘 Java 基础、并发/JVM、Spring、MySQL、Redis 的高频考点", "准备项目里的性能优化、故障定位和架构取舍案例"],
            "practice_plan": [
                "第1周：按模块梳理 Java 基础、并发/JVM、数据库缓存三大块。",
                "第2周：围绕项目经历准备架构取舍、性能优化和问题定位三类追问答案。",
            ],
        }
    if normalized_role == "python_backend":
        return {
            "strengths": ["语言基础回答较自然", "对脚本和接口开发有一定经验"],
            "weaknesses": ["并发模型、解释器机制和框架底层还不够扎实", "工程化与线上经验表达偏弱"],
            "suggestions": ["复盘 Python 语言特性、装饰器、生成器、GIL、协程与异步编程", "补充 Django/FastAPI、任务队列和线上部署排障案例"],
            "practice_plan": [
                "第1周：系统整理 Python 基础、并发与常见框架原理。",
                "第2周：补齐项目里的接口设计、性能瓶颈和排障复盘。",
            ],
        }
    if normalized_role == "data_engineer":
        return {
            "strengths": ["基础 SQL 概念较清晰", "对数据库常见对象有初步理解"],
            "weaknesses": ["索引、事务、锁和执行计划讲解不够深入", "性能优化与高并发场景经验不足"],
            "suggestions": ["复盘索引失效、事务隔离级别、锁机制、执行计划和慢查询优化", "准备 MySQL 架构、高可用与容量规划类问题"],
            "practice_plan": [
                "第1周：梳理 SQL、索引、事务、锁、执行计划五个核心专题。",
                "第2周：补充数据库性能调优、主从复制和高可用案例。",
            ],
        }
    if normalized_role == "cybersec":
        return {
            "strengths": ["回答节奏稳定", "具备基础安全意识"],
            "weaknesses": ["漏洞原理和利用链条还不够完整", "防御措施缺少体系化表达"],
            "suggestions": ["复盘 Web 安全、网络安全与应急响应高频问题", "整理漏洞原理、危害、利用条件、防御方案四段式答案"],
            "practice_plan": [
                "第1周：梳理 XSS、CSRF、SQL 注入、SSRF 等高频漏洞。",
                "第2周：补齐网络安全基础与真实项目中的安全治理案例。",
            ],
        }
    if normalized_role == "llm_algorithm":
        return {
            "strengths": ["对大模型热点概念有一定了解", "能描述部分训练与推理流程"],
            "weaknesses": ["底层公式、训练细节与评估方法不够扎实", "RAG/Agent 与工程落地经验表达偏弱"],
            "suggestions": ["复盘 Transformer、位置编码、注意力、SFT、RLHF、对齐训练与推理优化", "准备向量检索、RAG 评估、Agent 规划和工具调用案例"],
            "practice_plan": [
                "第1周：按模型结构、训练流程、对齐方法三条线复盘知识点。",
                "第2周：补齐 RAG、Agent、推理部署和评测方法的项目案例。",
            ],
        }
    if normalized_role == "devops":
        return {
            "strengths": ["具备基础运维与交付意识", "对常见工具链有一定接触"],
            "weaknesses": ["CI/CD、容器编排和监控体系表达不够完整", "高可用、故障演练和容量规划案例不足"],
            "suggestions": ["复盘 Linux、Docker、Kubernetes、Jenkins、监控告警和发布体系", "准备真实故障处理、自动化运维和平台化建设案例"],
            "practice_plan": [
                "第1周：梳理 Linux、容器、编排、CI/CD 核心知识。",
                "第2周：补齐监控、告警、发布、回滚和高可用案例。",
            ],
        }
    return {
        "strengths": ["表达状态稳定", "具备基本的前端工程意识"],
        "weaknesses": ["需要补强浏览器原理与性能优化知识", "项目经历回答不够结构化"],
        "suggestions": ["复盘事件循环、Vue3 响应式、工程化与前端性能优化", "整理性能与安全相关的项目案例"],
        "practice_plan": [
            "第1周：梳理浏览器机制、渲染性能和安全三大主题。",
            "第2周：针对项目经历补充指标、方案权衡和线上问题处理细节。",
        ],
    }


class InterviewGraphRuntime:
    """
    为了兼容现有调用方，保留 ainvoke(state) 入口。

    这里不再沿用旧的“评分节点 -> 追问节点”机械拆分，而是改成一个面向状态机的
    多轮 Agent 运行时：
    - 开场时选题并主动发问
    - 每轮根据当前题目 + 全局 chat_history 生成自然回复
    - 由模型通过 [NEXT_QUESTION] 控制切题节奏
    - 继续复用现有报告结构，避免前端协议大改
    """

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.kb = KnowledgeBase.load_default()
        self.service = AgenticInterviewService(
            knowledge_base=self.kb,
            api_key=settings.sf_api_key,
            base_url=settings.sf_api_base,
            model_name=settings.sf_llm_model,
            timeout_seconds=settings.sf_llm_timeout_seconds,
        )

    async def close(self) -> None:
        await self.service.close()

    async def ainvoke(self, state: InterviewState) -> InterviewState:
        working_state = self._normalize_state(deepcopy(state))

        if not working_state.get("last_user_text", "").strip():
            self._prepare_opening_turn(working_state)
            return working_state

        await self._process_user_turn(working_state)
        self._update_soft_skill_score(working_state)
        if self._should_generate_report(working_state):
            self._build_report(working_state)
        return working_state

    def _normalize_state(self, state: InterviewState) -> InterviewState:
        state.setdefault("resume_text", "")
        state.setdefault("chat_history", [])
        state.setdefault("history", [])
        state.setdefault("hard_score", 58.0)
        state.setdefault("soft_score", 76.0)
        state.setdefault("turn", 0)
        state.setdefault("last_user_text", "")
        state.setdefault("last_ai_text", "")
        state.setdefault("last_ai_source", "model")
        state.setdefault("current_question_id", "")
        state.setdefault("current_question", "")
        state.setdefault("current_standard_answer", "")
        state.setdefault("current_question_turns", 0)
        state.setdefault("latest_score", 0.0)
        state.setdefault("latest_evaluation_reason", "")
        state.setdefault("latest_thinking", [])
        state.setdefault("last_question_id", "")
        state.setdefault("asked_question_ids", [])
        state.setdefault("retrieved_ids", [])
        state.setdefault("metrics", {})
        state.setdefault("judge_notes", "")
        state.setdefault("followup_topic", "")
        state.setdefault("strengths", [])
        state.setdefault("weaknesses", [])
        state.setdefault("report", None)
        return state

    def _state_max_turns(self, state: InterviewState) -> int:
        value = state.get("max_turns", self.settings.max_turns)
        try:
            parsed = int(value)
        except (TypeError, ValueError):
            parsed = self.settings.max_turns
        return max(1, parsed)

    def _prepare_opening_turn(self, state: InterviewState) -> None:
        role = state.get("role", "data_engineer")
        used_ids = list(state.get("asked_question_ids", []))
        resume_text = str(state.get("resume_text", "")).strip()
        next_item = None
        if resume_text:
            resume_query = " ".join(
                part
                for part in [self.kb.role_label(role), resume_text]
                if str(part).strip()
            ).strip()
            searched_items = self.kb.search(role, resume_query, exclude_ids=used_ids, limit=6)
            non_builtin_items = [item for item in searched_items if not str(item.get("id", "")).startswith("builtin_")]
            next_item = (non_builtin_items or searched_items or [None])[0]
        if next_item is None:
            next_item = self.service.opening_item(
                role,
                used_ids=used_ids,
                selection_seed=f"opening-{state.get('opening_order', 0)}",
            )
        if next_item is None:
            fallback_question = "我们先从一个基础问题开始，你挑一个你最有把握的项目亮点展开说说。"
            state["chat_history"].append({"role": "assistant", "content": fallback_question})
            self._append_assistant_turn(
                state,
                text=fallback_question,
                source="fallback",
                topic_id="",
            )
            state["current_question_id"] = ""
            state["current_question"] = fallback_question
            state["current_standard_answer"] = ""
            state["latest_thinking"] = [
                {"step": "建场", "content": "题库没有命中开场题，已切到兜底问题。"},
            ]
            return

        opening_text = self.service.build_opening_text(next_item["question"], is_first_question=True)
        state["chat_history"].append({"role": "assistant", "content": opening_text})
        state["current_question_id"] = next_item["id"]
        state["current_question"] = next_item["question"]
        state["current_standard_answer"] = str(next_item.get("excellent_answer", "")).strip()
        state["current_question_turns"] = 0
        state["last_question_id"] = next_item["id"]
        state["followup_topic"] = next_item["id"]
        state["retrieved_ids"] = [next_item["id"]]
        if next_item["id"] not in used_ids:
            state["asked_question_ids"] = used_ids + [next_item["id"]]
        self._append_assistant_turn(
            state,
            text=opening_text,
            source="opening",
            topic_id=next_item["id"],
        )
        state["latest_thinking"] = [
            {
                "step": "建场",
                "content": f"已锁定 {self.kb.role_label(role)} 方向，并选出开场题。",
            },
        ]

    async def _process_user_turn(self, state: InterviewState) -> None:
        role = state.get("role", "data_engineer")
        user_text = state.get("last_user_text", "").strip()
        current_item = self.service.get_item(state.get("current_question_id", ""))
        current_question = state.get("current_question", "") or (current_item or {}).get("question", "")
        standard_answer = state.get("current_standard_answer", "") or str((current_item or {}).get("excellent_answer", "")).strip()

        history = state.get("history", [])
        history.append({"role": "user", "text": user_text, "source": "user"})
        state["history"] = history

        chat_history = state.get("chat_history", [])
        chat_history.append({"role": "user", "content": user_text})
        state["chat_history"] = chat_history

        state["turn"] = state.get("turn", 0) + 1
        state["current_question_turns"] = state.get("current_question_turns", 0) + 1

        evaluation = await self.service.evaluate_answer_detail(
            question=current_question,
            standard_answer=standard_answer,
            user_answer=user_text,
            item=current_item,
        )
        self._update_hard_skill_score(state, evaluation)
        self._update_feedback_lists(state, evaluation)

        raw_reply, source = await self.service.generate_interviewer_reply(
            role=role,
            current_question=current_question,
            standard_answer=standard_answer,
            resume_text=str(state.get("resume_text", "")).strip(),
            chat_history=state.get("chat_history", []),
            evaluation=evaluation,
            current_question_turns=state.get("current_question_turns", 1),
            question_index=max(len(state.get("asked_question_ids", [])), 1),
            max_turns=self._state_max_turns(state),
        )

        cleaned_reply, should_switch = self.service.strip_next_question_token(raw_reply)
        weak_feedback = int(evaluation.get("score", 60)) < 60
        assistant_fragments: List[str] = []

        if cleaned_reply:
            state["chat_history"].append({"role": "assistant", "content": cleaned_reply})
            assistant_fragments.append(cleaned_reply)

        flow_note = "继续在当前问题上追问。"
        if should_switch:
            flow_note = "当前问题已聊透，准备切换到下一题。"
            questions_asked = len(state.get("asked_question_ids", []))
            if questions_asked >= self._state_max_turns(state):
                closing_text = "行，今天这轮我先收住，后面直接看你的面试报告。"
                state["chat_history"].append({"role": "assistant", "content": closing_text})
                assistant_fragments.append(closing_text)
            else:
                next_item = self.service.next_item(
                    role=role,
                    used_ids=state.get("asked_question_ids", []),
                    current_question_id=state.get("current_question_id", ""),
                    user_text=user_text,
                    selection_seed="|".join(
                        [
                            str(state.get("session_id", "")).strip(),
                            str(state.get("turn", 0)),
                            str(state.get("current_question_id", "")).strip(),
                        ]
                    ),
                )
                if next_item is not None:
                    transition_text = self.service.build_transition_text(
                        next_item["question"],
                        weak_feedback=weak_feedback,
                    )
                    state["chat_history"].append({"role": "assistant", "content": transition_text})
                    assistant_fragments.append(transition_text)
                    state["current_question_id"] = next_item["id"]
                    state["current_question"] = next_item["question"]
                    state["current_standard_answer"] = str(next_item.get("excellent_answer", "")).strip()
                    state["current_question_turns"] = 0
                    state["last_question_id"] = next_item["id"]
                    state["followup_topic"] = next_item["id"]
                    state["retrieved_ids"] = [next_item["id"]]
                    if next_item["id"] not in state.get("asked_question_ids", []):
                        state["asked_question_ids"] = list(state.get("asked_question_ids", [])) + [next_item["id"]]
                else:
                    closing_text = "行，这个方向先到这，题库里暂时没有更合适的下一题了。"
                    state["chat_history"].append({"role": "assistant", "content": closing_text})
                    assistant_fragments.append(closing_text)
                    flow_note = "当前问题已聊透，但没有可用下一题。"

        if not assistant_fragments:
            fallback_text = "你继续，别只给结论，把原理和场景说完整。"
            state["chat_history"].append({"role": "assistant", "content": fallback_text})
            assistant_fragments.append(fallback_text)
            source = "fallback"

        combined_reply = "\n\n".join(fragment for fragment in assistant_fragments if fragment.strip()).strip()
        self._append_assistant_turn(
            state,
            text=combined_reply,
            source=source,
            topic_id=state.get("current_question_id", ""),
        )
        state["latest_thinking"] = [
            {"step": "点评", "content": str(evaluation.get("reason", "")).strip()},
            {"step": "流程", "content": flow_note},
        ]

        if str(state.get("resume_text", "")).strip():
            state["latest_thinking"].insert(0, {"step": "resume", "content": "本轮提问已结合候选人的简历信息。"})

    def _append_assistant_turn(
        self,
        state: InterviewState,
        *,
        text: str,
        source: str,
        topic_id: str,
    ) -> None:
        state["last_ai_text"] = text
        state["last_ai_source"] = source
        history = state.get("history", [])
        history.append({"role": "assistant", "text": text, "source": source, "topic_id": topic_id})
        state["history"] = history

    def _update_hard_skill_score(self, state: InterviewState, evaluation: Dict[str, Any]) -> None:
        latest_score = float(evaluation.get("score", 60))
        previous_turns = max(state.get("turn", 1) - 1, 0)
        previous_hard = float(state.get("hard_score", 58.0))
        if previous_turns <= 0:
            hard_score = latest_score
        else:
            hard_score = ((previous_hard * previous_turns) + latest_score) / (previous_turns + 1)

        state["hard_score"] = round(_clamp(hard_score), 2)
        state["latest_score"] = round(latest_score, 2)
        state["latest_evaluation_reason"] = str(evaluation.get("reason", "")).strip()
        state["judge_notes"] = str(evaluation.get("reason", "")).strip()

    def _update_feedback_lists(self, state: InterviewState, evaluation: Dict[str, Any]) -> None:
        strengths = list(state.get("strengths", []))
        weaknesses = list(state.get("weaknesses", []))

        strength = str(evaluation.get("strength", "")).strip()
        weakness = str(evaluation.get("weakness", "")).strip()
        score = float(evaluation.get("score", 60))

        if strength:
            strengths.append(f"回答抓住了 {strength}")
        elif score >= 80:
            strengths.append("回答抓住了核心概念")

        if weakness:
            weaknesses.append(f"仍缺少 {weakness}")
        elif score < 60:
            weaknesses.append("回答偏空，核心点没有展开")

        state["strengths"] = list(dict.fromkeys(strengths))[:6]
        state["weaknesses"] = list(dict.fromkeys(weaknesses))[:6]

    def _update_soft_skill_score(self, state: InterviewState) -> None:
        metrics = state.get("metrics", {})
        speech_rate = float(metrics.get("speech_rate_cpm", 260))
        pause_score = float(metrics.get("pause_score", 0.6))
        confidence_score = float(metrics.get("confidence_score", 0.75))
        eye_contact = float(metrics.get("eye_contact_score", 0.65))
        smile = float(metrics.get("smile_index", 0.25))

        pace_score = 1.0
        if speech_rate < 180:
            pace_score = max(0.55, speech_rate / 180)
        elif speech_rate > 420:
            pace_score = max(0.45, 1 - min(0.55, (speech_rate - 420) / 420))

        current_soft = (
            pace_score * 25
            + pause_score * 18
            + confidence_score * 22
            + eye_contact * 22
            + smile * 13
        )

        completed_turns = max(state.get("turn", 0), 1)
        previous_soft = state.get("soft_score", 72.0)
        if completed_turns <= 1:
            soft_score = current_soft
        else:
            soft_score = ((previous_soft * (completed_turns - 1)) + current_soft) / completed_turns

        state["soft_score"] = round(_clamp(soft_score), 2)

    def _should_generate_report(self, state: InterviewState) -> bool:
        return state.get("turn", 0) >= self._state_max_turns(state)

    def _build_report(self, state: InterviewState) -> None:
        role = state.get("role", "data_engineer")
        defaults = _role_defaults(role)
        hard = round(_clamp(state.get("hard_score", 0.0)), 2)
        soft = round(_clamp(state.get("soft_score", 0.0)), 2)
        overall = round(hard * 0.72 + soft * 0.28, 2)
        metrics = state.get("metrics", {})

        strengths = list(dict.fromkeys((state.get("strengths", []) + defaults["strengths"])))[:3]
        weaknesses = list(dict.fromkeys((state.get("weaknesses", []) + defaults["weaknesses"])))[:3]
        suggestions = list(
            dict.fromkeys(
                defaults["suggestions"]
                + [
                    f"针对 {self.kb.role_label(role)} 岗位的高频考点做分主题复盘。",
                    "每次回答尽量按照“结论-原理-场景-风险”四步展开。",
                ]
            )
        )[:3]
        practice_plan = defaults["practice_plan"]

        state["report"] = {
            "role": role,
            "planned_questions": self._state_max_turns(state),
            "completed_questions": len(state.get("asked_question_ids", [])),
            "scores": {
                "hard": hard,
                "soft": soft,
                "overall": overall,
                "dimensions": {
                    "technical_accuracy": hard,
                    "logic": round(_clamp(hard * 0.95), 2),
                    "expression": round(_clamp(soft * 0.9), 2),
                    "confidence": round(_clamp(float(metrics.get("confidence_score", 0.75)) * 100), 2),
                },
            },
            "strengths": strengths,
            "weaknesses": weaknesses,
            "suggestions": suggestions,
            "practice_plan": practice_plan,
            "judge_summary": state.get("latest_evaluation_reason", "") or state.get("judge_notes", ""),
        }


def build_graph(_unused_llm_generate: Any, settings: Settings) -> InterviewGraphRuntime:
    return InterviewGraphRuntime(settings)
