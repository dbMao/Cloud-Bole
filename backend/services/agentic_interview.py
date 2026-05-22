from __future__ import annotations

import asyncio
import json
import re
from typing import Any, Dict, Iterable, List

try:
    from openai import APIConnectionError, APIStatusError, APITimeoutError, AsyncOpenAI
except ImportError:  # pragma: no cover - 依赖缺失时自动降级到本地兜底逻辑
    AsyncOpenAI = None  # type: ignore[assignment]
    APIConnectionError = APIStatusError = APITimeoutError = Exception  # type: ignore[misc,assignment]

from backend.services.knowledge import KnowledgeBase
from backend.siliconflow_client import SFError


NEXT_QUESTION_TOKEN = "[NEXT_QUESTION]"
DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_TIMEOUT_SECONDS = 60.0


def _clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(high, value))


class AgenticInterviewService:
    """
    多轮面试 Agent 的核心服务。

    这层负责：
    1. 题目选择
    2. 动态 system prompt 构造
    3. 候选人回答评估
    4. 面试官回复生成
    5. [NEXT_QUESTION] 流程控制
    """

    def __init__(
        self,
        knowledge_base: KnowledgeBase,
        api_key: str = "",
        base_url: str = DEFAULT_BASE_URL,
        model_name: str = "",
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
    ) -> None:
        self.kb = knowledge_base
        self.api_key = str(api_key or "").strip()
        self.base_url = str(base_url or DEFAULT_BASE_URL).strip()
        self.model_name = str(model_name or "").strip()
        self.timeout_seconds = max(5.0, float(timeout_seconds))
        self._client = self._build_client()

    def _build_client(self) -> AsyncOpenAI | None:
        if AsyncOpenAI is None:
            return None
        if not self.api_key or not self.model_name:
            return None
        return AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=self.timeout_seconds,
        )

    @property
    def model_ready(self) -> bool:
        return self._client is not None and bool(self.model_name)

    async def close(self) -> None:
        if self._client is None:
            return
        close_method = getattr(self._client, "close", None)
        if close_method is None:
            return
        result = close_method()
        if asyncio.iscoroutine(result):
            await result

    def opening_item(
        self,
        role: str,
        used_ids: Iterable[str] | None = None,
        selection_seed: str = "",
    ) -> Dict[str, Any] | None:
        return self.kb.opening_item(role, exclude_ids=used_ids or [], selection_seed=selection_seed)

    def next_item(
        self,
        role: str,
        used_ids: Iterable[str],
        current_question_id: str,
        user_text: str,
        selection_seed: str = "",
    ) -> Dict[str, Any] | None:
        current_item = self.kb.find_item(current_question_id)
        current_question = str((current_item or {}).get("question", "")).strip()
        current_keywords = " ".join(list((current_item or {}).get("keywords", []) or [])[:6]).strip()
        current_tags = list((current_item or {}).get("tags", []) or [])[:4]
        semantic_query = " ".join(
            part
            for part in [current_question, current_keywords, str(user_text or "").strip()]
            if str(part).strip()
        ).strip()
        preferred_topics = [
            topic
            for topic in [current_question_id, *current_tags]
            if topic
        ]
        retrieved_ids = [
            item_id
            for item_id in [current_question_id, *((current_item or {}).get("related_nodes", []) or [])[:3]]
            if item_id
        ]
        return self.kb.next_question(
            role=role,
            used_ids=used_ids,
            preferred_topics=preferred_topics,
            retrieved_ids=retrieved_ids,
            selection_seed=selection_seed,
            query_text=semantic_query or user_text,
        )

    def get_item(self, item_id: str) -> Dict[str, Any] | None:
        return self.kb.find_item(item_id)

    def build_opening_text(self, question: str, is_first_question: bool = True) -> str:
        cleaned_question = " ".join(str(question).replace("\r", " ").replace("\n", " ").split()).strip()
        if is_first_question:
            return f"我们直接开始，第一题：{cleaned_question}"
        return f"这题先收一下，下一题：{cleaned_question}"

    def build_transition_text(self, question: str, weak_feedback: bool = False) -> str:
        cleaned_question = " ".join(str(question).replace("\r", " ").replace("\n", " ").split()).strip()
        if weak_feedback:
            return f"这题先不陪你硬拗了，下一题：{cleaned_question}"
        return f"行，这题先收住。下一题：{cleaned_question}"

    def build_rest_start_text(self, question: str) -> str:
        return f"你好，我是今天的面试官。{self.build_opening_text(question, is_first_question=True)}"

    async def evaluate_answer_detail(
        self,
        *,
        question: str,
        standard_answer: str,
        user_answer: str,
        item: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        cleaned_user_answer = str(user_answer or "").strip()
        if not cleaned_user_answer:
            return {
                "score": 0,
                "reason": "候选人没有提供有效回答。",
                "strength": "",
                "weakness": "没有正面回答问题。",
                "raw": "",
            }

        if not self.model_ready:
            return self._heuristic_evaluate(
                question=question,
                standard_answer=standard_answer,
                user_answer=cleaned_user_answer,
                item=item,
            )

        system_prompt = (
            "你是一位严格但公允的技术面试评估官。"
            "你只能输出 JSON，不允许输出任何解释、前后缀、Markdown 代码块或多余文本。"
        )
        user_prompt = f"""
请根据给定问题和标准答案，评估候选人的回答质量。

【当前问题】
{question}

【标准答案参考】
{standard_answer}

【候选人回答】
{cleaned_user_answer}

请严格输出如下 JSON：
{{
  "score": 78,
  "reason": "一句话点评候选人回答质量",
  "strength": "回答中最像样的一点，没有就写空字符串",
  "weakness": "回答中最明显的漏洞，没有就写空字符串"
}}

要求：
1. score 必须是 0 到 100 的整数。
2. 回答抓住核心原理且表述清楚，通常可到 80 分以上。
3. 基本正确但不完整，通常在 60 到 79 分。
4. 明显偏题、错误或非常空泛，通常低于 60 分。
""".strip()

        raw_text = ""
        try:
            raw_text = await self._chat(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.1,
                max_tokens=260,
            )
            parsed = self._parse_evaluation_json(raw_text)
            parsed["raw"] = raw_text
            return parsed
        except Exception:
            heuristic = self._heuristic_evaluate(
                question=question,
                standard_answer=standard_answer,
                user_answer=cleaned_user_answer,
                item=item,
            )
            heuristic["raw"] = raw_text
            return heuristic

    async def generate_interviewer_reply(
        self,
        *,
        role: str,
        current_question: str,
        standard_answer: str,
        resume_text: str,
        chat_history: List[Dict[str, str]],
        evaluation: Dict[str, Any],
        current_question_turns: int,
        question_index: int,
        max_turns: int,
    ) -> tuple[str, str]:
        """
        返回：
        - raw_reply: 模型原始回复，可能包含 [NEXT_QUESTION]
        - source: model / fallback
        """
        if not self.model_ready:
            return (
                self._fallback_reply(
                    score=int(evaluation.get("score", 60)),
                    reason=str(evaluation.get("reason", "")).strip(),
                    current_question_turns=current_question_turns,
                ),
                "fallback",
            )

        messages = [
            {
                "role": "system",
                "content": self._build_dynamic_system_prompt(
                    role=role,
                    current_question=current_question,
                    standard_answer=standard_answer,
                    resume_text=resume_text,
                    evaluation=evaluation,
                    current_question_turns=current_question_turns,
                    question_index=question_index,
                    max_turns=max_turns,
                ),
            },
            *chat_history,
        ]

        try:
            reply = await self._chat(
                messages=messages,
                temperature=0.85,
                max_tokens=700,
            )
            if reply.strip():
                return reply, "model"
        except Exception:
            pass

        return (
            self._fallback_reply(
                score=int(evaluation.get("score", 60)),
                reason=str(evaluation.get("reason", "")).strip(),
                current_question_turns=current_question_turns,
            ),
            "fallback",
        )

    def _build_dynamic_system_prompt(
        self,
        *,
        role: str,
        current_question: str,
        standard_answer: str,
        resume_text: str,
        evaluation: Dict[str, Any],
        current_question_turns: int,
        question_index: int,
        max_turns: int,
    ) -> str:
        role_prompt = self.kb.role_prompt(role)
        score = int(evaluation.get("score", 60))
        reason = str(evaluation.get("reason", "")).strip()
        resume_excerpt = str(resume_text or "").strip()
        if len(resume_excerpt) > 2400:
            resume_excerpt = f"{resume_excerpt[:2400]}\n...(简历内容已截断)"
        resume_block = resume_excerpt or "暂无简历上下文"

        return f"""
銆愬€欓€變汉绠€鍘嗕笂涓嬫枃銆戯細{resume_block}
你现在是一位真实、资深、略带幽默和压迫感的大厂技术面试官。
{role_prompt}

【当前考察问题】：{current_question}
【底层标准答案参考】：{standard_answer}
【候选人刚才回答评分参考】：{score}
【候选人刚才主要问题】：{reason}
【当前问题下已交锋轮数】：{current_question_turns}
【当前是本场第几题】：{question_index}/{max_turns}

【你的行为准则】：
1. 保持高拟真人设：如果候选人闲聊、吐槽、打招呼，你要像真人一样接话或反击，千万别像机器人一样念分数。
2. 互动式考察：如果候选人正在答题，请结合【标准答案】进行口语化点评。答得好就顺势肯定，答得差就直接指出漏洞，并尝试引导。
3. 流程控制暗号：如果你认为当前问题已经聊透了，或者候选人答得太烂你想切题了，请在回复的最后加上特殊标记 `[NEXT_QUESTION]`。一旦输出这个标记，系统会自动给你换下一题。
4. 【标准答案】只允许你内部参考，不要原封不动背诵，更不要说“标准答案是”这种系统视角的话。
5. 回答必须像真实中文技术面试官，语气自然、有压迫感但不过度失礼，优先使用口语化短句。
6. 如果当前问题已经来回拉扯两轮以上，除非候选人明显还有可追的高价值内容，否则请倾向于收题并输出 `[NEXT_QUESTION]`。
""".strip()

    async def _chat(
        self,
        *,
        messages: List[Dict[str, str]],
        temperature: float,
        max_tokens: int,
    ) -> str:
        if self._client is None:
            raise SFError(message="OpenAI-compatible client is not configured.", status_code=503)

        try:
            response = await self._client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        except APITimeoutError as exc:
            raise SFError(message="LLM request timed out.", status_code=504) from exc
        except APIConnectionError as exc:
            raise SFError(message="Cannot connect to the LLM service.", status_code=502) from exc
        except APIStatusError as exc:
            detail = ""
            try:
                detail = exc.response.text
            except Exception:
                detail = str(exc)
            raise SFError(message=f"LLM returned an API error: {detail}", status_code=exc.status_code) from exc

        return self._extract_text(response)

    @staticmethod
    def _extract_text(response: Any) -> str:
        try:
            content = response.choices[0].message.content
        except Exception as exc:
            raise SFError(message="LLM returned no message content.", status_code=502) from exc

        if isinstance(content, str):
            return content.strip()

        if isinstance(content, list):
            parts: List[str] = []
            for item in content:
                if isinstance(item, str) and item.strip():
                    parts.append(item.strip())
                    continue
                if isinstance(item, dict):
                    maybe_text = item.get("text") or item.get("content")
                    if isinstance(maybe_text, str) and maybe_text.strip():
                        parts.append(maybe_text.strip())
            return " ".join(parts).strip()

        return str(content).strip()

    @staticmethod
    def strip_next_question_token(text: str) -> tuple[str, bool]:
        should_switch = NEXT_QUESTION_TOKEN in str(text)
        cleaned = str(text).replace(NEXT_QUESTION_TOKEN, "").strip()
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
        return cleaned, should_switch

    @staticmethod
    def _parse_evaluation_json(raw_text: str) -> Dict[str, Any]:
        if not raw_text.strip():
            raise ValueError("empty evaluation")

        candidate_text = raw_text.strip()
        try:
            payload = json.loads(candidate_text)
        except json.JSONDecodeError:
            match = re.search(r"\{[\s\S]*\}", candidate_text)
            if not match:
                raise
            payload = json.loads(match.group(0))

        if not isinstance(payload, dict):
            raise ValueError("evaluation payload is not a JSON object")

        raw_score = payload.get("score", 60)
        if isinstance(raw_score, str):
            score_match = re.search(r"-?\d+", raw_score)
            raw_score = int(score_match.group(0)) if score_match else 60
        score = int(_clamp(float(raw_score), 0, 100))

        return {
            "score": score,
            "reason": str(payload.get("reason", "")).strip() or "候选人的回答缺少足够的有效信息。",
            "strength": str(payload.get("strength", "")).strip(),
            "weakness": str(payload.get("weakness", "")).strip(),
        }

    def _heuristic_evaluate(
        self,
        *,
        question: str,
        standard_answer: str,
        user_answer: str,
        item: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        normalized_answer = user_answer.lower()
        keyword_pool = list(item.get("keywords", [])) if item else []
        keyword_pool.extend(item.get("expected_points", []) if item else [])
        keyword_pool.extend(self._extract_terms(question))
        keyword_pool.extend(self._extract_terms(standard_answer))

        ordered_keywords: List[str] = []
        seen = set()
        for keyword in keyword_pool:
            cleaned = str(keyword).strip()
            if not cleaned:
                continue
            lowered = cleaned.lower()
            if lowered in seen:
                continue
            seen.add(lowered)
            ordered_keywords.append(cleaned)

        matched = [keyword for keyword in ordered_keywords if keyword.lower() in normalized_answer][:4]
        missing = [keyword for keyword in ordered_keywords if keyword.lower() not in normalized_answer][:4]

        length_bonus = min(18.0, len(user_answer.strip()) / 7)
        score = 35.0 + len(matched) * 11.5 + length_bonus
        if len(user_answer.strip()) < 14:
            score -= 12
        if not matched and len(user_answer.strip()) < 24:
            score -= 8
        final_score = int(round(_clamp(score, 0, 100)))

        if matched:
            reason = f"回答提到了 {matched[0]}，但整体还不够完整。"
            strength = matched[0]
        else:
            reason = "回答比较空泛，核心概念和关键术语没有明显展开。"
            strength = ""

        weakness = missing[0] if missing else "可以继续补充原理、场景和边界条件。"

        if final_score >= 80:
            reason = f"回答已经抓住了关键点 {matched[0] if matched else '核心概念'}，但还可以再补充业务场景。"
        elif final_score < 60:
            reason = f"回答没有很好打中重点，缺少 {weakness} 这类关键内容。"

        return {
            "score": final_score,
            "reason": reason,
            "strength": strength,
            "weakness": weakness,
            "raw": "",
        }

    @staticmethod
    def _extract_terms(text: str) -> List[str]:
        lowered = str(text).lower()
        ascii_terms = re.findall(r"[a-z0-9_+#.-]+", lowered)
        chinese_terms = re.findall(r"[\u4e00-\u9fff]{2,}", str(text))
        return ascii_terms + chinese_terms

    @staticmethod
    def _fallback_reply(score: int, reason: str, current_question_turns: int) -> str:
        if score < 45:
            return f"这题你答得有点飘，关键点没抓住，我先给你换一题。{NEXT_QUESTION_TOKEN}"
        if current_question_turns >= 2:
            return f"行，这题我大概知道你的水平了，我们切下一题。{NEXT_QUESTION_TOKEN}"
        if score >= 80:
            return "思路还行，但别停在结论，原理、边界和线上场景再补一层。"
        if score < 60:
            return f"你现在这回答还不够扎实，{reason or '先把定义、原理和典型场景讲清楚。'}"
        return "回答有点意思，继续，把实现细节和取舍说清楚。"
