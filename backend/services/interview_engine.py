from __future__ import annotations

import asyncio
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict

try:
    from openai import AsyncOpenAI
except ImportError:  # pragma: no cover - 依赖缺失时用于给出更清晰的降级行为
    AsyncOpenAI = None  # type: ignore[assignment]

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - 项目环境通常已安装
    load_dotenv = None


if __package__ in {None, ""}:
    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))
else:
    PROJECT_ROOT = Path(__file__).resolve().parents[2]

from backend.services.in_memory_graph import ActionType, SkillGraphManager


if load_dotenv is not None:
    load_dotenv(PROJECT_ROOT / ".env")


DEFAULT_ARK_BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"
DEFAULT_START_NODE_ID = "redis_basic_data_types"
FORBIDDEN_REFERENCE_TERMS = (
    "牛客网",
    "面经分享",
    "文档已编辑成册",
    "参考资料",
    "参考知识库",
)


class InterviewAgent:
    """
    动态面试引擎。

    这个类把三类 Agent 行为揉在一起：
    1. Judge Agent: 用大模型评估候选人回答，并输出分数与原因。
    2. Router Agent: 根据分数选择深挖、回退或平移。
    3. Speaker Agent: 基于图谱跳转结果生成下一道真实的面试追问。
    """

    def __init__(
        self,
        graph_json_path: str | Path,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
        start_node_id: str = DEFAULT_START_NODE_ID,
        timeout_seconds: float = 60.0,
    ) -> None:
        self.graph_manager = SkillGraphManager(graph_json_path)
        self.api_key = (api_key or os.getenv("SF_API_KEY") or os.getenv("ARK_API_KEY") or "").strip()
        self.base_url = (
            base_url
            or os.getenv("SF_API_BASE")
            or os.getenv("ARK_BASE_URL")
            or DEFAULT_ARK_BASE_URL
        ).strip()
        self.model = (model or os.getenv("SF_LLM_MODEL") or os.getenv("ARK_MODEL") or "").strip()
        self.timeout_seconds = max(5.0, float(timeout_seconds))
        self.last_evaluation: Dict[str, Any] = {"score": 60, "reason": "尚未开始判卷。", "raw": ""}

        self.current_node_id = start_node_id.strip()
        current_node = self.graph_manager.get_node_info(self.current_node_id)
        if current_node is None:
            raise ValueError(f"起始节点不存在: {self.current_node_id}")

        self._client = self._build_client()

    def _build_client(self) -> AsyncOpenAI | None:
        """按需构建火山引擎 OpenAI 兼容客户端。"""
        if AsyncOpenAI is None:
            return None
        if not self.api_key or not self.model:
            return None
        return AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=self.timeout_seconds,
        )

    async def close(self) -> None:
        """释放底层 HTTP 连接，避免脚本退出前仍持有连接池。"""
        if self._client is None:
            return
        close_method = getattr(self._client, "close", None)
        if close_method is None:
            return
        result = close_method()
        if asyncio.iscoroutine(result):
            await result

    def get_start_node(self) -> Dict[str, Any]:
        """
        获取根节点信息。

        REST 接口是无状态的，所以每次“开始面试”都应回到固定起点，
        而不是依赖某次请求修改过的 current_node_id。
        """
        start_node = self.graph_manager.get_node_info(DEFAULT_START_NODE_ID)
        if start_node is None:
            raise RuntimeError(f"默认起始节点不存在: {DEFAULT_START_NODE_ID}")
        return start_node

    async def evaluate_answer_detail(self, user_answer: str, current_node: Dict[str, Any]) -> Dict[str, Any]:
        """
        Judge Agent 的无状态版本。

        返回完整判卷结果，便于 Web API 直接使用局部结果，而不是依赖
        全局共享的 self.last_evaluation，避免并发请求之间相互污染。
        """
        concept_name = str(current_node.get("concept_name", "未知知识点")).strip()
        standard_answer = self._node_standard_answer(current_node)
        cleaned_answer = user_answer.strip()

        if not cleaned_answer:
            result = {
                "score": 0,
                "reason": "候选人没有提供有效回答。",
                "raw": "",
            }
            self.last_evaluation = result
            return dict(result)

        system_prompt = (
            "你是一位严格但公允的技术面试判卷官。"
            "你只允许输出 JSON，不允许输出任何解释、前后缀、代码块或多余文字。"
        )
        user_prompt = f"""
请根据给定知识点的标准答案核心，评估候选人的回答质量。

知识点：{concept_name}
标准答案核心：{standard_answer}
候选人回答：{cleaned_answer}

评分要求：
1. score 必须是 0 到 100 的整数。
2. 如果回答抓住核心原理且表达清晰，分数可到 80 分以上。
3. 如果回答基本正确但不完整，建议打 60 到 79 分。
4. 如果回答明显偏题、错误或过于空泛，建议低于 60 分。

请严格输出如下 JSON：
{{"score": 85, "reason": "提到了 xxx，但缺少 yyy"}}
""".strip()

        raw_text = ""
        try:
            raw_text = await self._chat(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=0.1,
                max_tokens=220,
            )
            parsed = self._parse_score_json(raw_text)
            result = {
                "score": parsed["score"],
                "reason": parsed["reason"],
                "raw": raw_text,
            }
        except Exception:
            result = {
                "score": 60,
                "reason": "模型判卷结果解析失败，按保底分 60 处理。",
                "raw": raw_text,
            }

        self.last_evaluation = result
        return dict(result)

    async def evaluate_answer(self, user_answer: str, current_node: Dict[str, Any]) -> int:
        """
        Judge Agent：把候选人回答与标准答案核心一起发给大模型判卷。

        说明：
        - 按你的要求，这个方法只返回整数分数。
        - 但为了让后续 Speaker Agent 能看到打分原因，完整判卷结果会保存在 self.last_evaluation。
        - 如果模型输出 JSON 解析失败，默认打 60 分。
        """
        evaluation = await self.evaluate_answer_detail(user_answer, current_node)
        return int(evaluation["score"])

    def decide_next_action(self, score: int) -> str:
        """
        Router Agent：根据分数做最简单的路由决策。

        - score >= 80: 深挖
        - score < 60: 回到前置知识
        - 其他: 平级切换
        """
        if score >= 80:
            return ActionType.DEEP_DIVE.value
        if score < 60:
            return ActionType.PREREQUISITE.value
        return ActionType.LATERAL_MOVE.value

    async def generate_next_question(
        self,
        next_node: Dict[str, Any],
        action_type: str,
        last_evaluation: Dict[str, Any],
    ) -> str:
        """
        Speaker Agent：根据图谱动作和新节点生成下一句追问。

        如果大模型暂时不可用，则自动退化到模板化追问，保证流程不断。
        """
        concept_name = str(next_node.get("concept_name", "未知知识点")).strip()
        standard_answer = self._node_standard_answer(next_node)
        score = int(last_evaluation.get("score", 60))
        reason = str(last_evaluation.get("reason", "未提供评分原因。")).strip()
        normalized_action = self._normalize_action(action_type)

        tone_hint = {
            ActionType.DEEP_DIVE.value: "候选人刚才答得不错，你要继续加压深挖。",
            ActionType.PREREQUISITE.value: "候选人刚才答得偏弱，你要往基础知识回收确认底层理解。",
            ActionType.LATERAL_MOVE.value: "候选人回答中规中矩，你要平滑切到同层级话题继续考察。",
        }[normalized_action]

        retrieved_context = "\n".join(
            [
                f"知识点：{concept_name}",
                f"标准答案核心：{standard_answer}",
                f"上一轮评分：{score}",
                f"评分原因：{reason}",
                f"当前动作：{normalized_action}",
                f"动作要求：{tone_hint}",
            ]
        )
        system_prompt = f"""
你是一个拥有 10 年经验的大厂资深技术面试官。
你现在的任务是根据检索到的【参考知识库】，向候选人抛出一个真实的面试问题。

【极其严格的纪律】：
1. 绝对禁止复读！【参考知识库】只是给你的技术参考，绝对不允许在你的回复中出现“牛客网”、“面经分享”、“文档已编辑成册”、“参考资料”等任何非对话词汇！
2. 保持高冷专业！你的开场白必须像真实人类面试官。
3. 话少而精！你的回复不能超过 40 个字，必须是一句连贯的口语化提问。

【参考知识库】：
{retrieved_context}

请基于上述知识，直接生成你作为面试官要对候选人说的话：
""".strip()
        user_prompt = "\n".join(
            [
                f"候选人上一轮得分：{score}",
                f"评分原因：{reason}",
                f"当前策略动作：{normalized_action}",
                "直接输出一句真实、简短、口语化的技术面试提问。",
            ]
        )

        try:
            question = await self._chat(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=0.55,
                max_tokens=96,
            )
            question = self._clean_question(question)
            if question:
                return question
        except Exception:
            pass

        return self._fallback_question(next_node, normalized_action, last_evaluation)

    async def _chat(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
        max_tokens: int,
    ) -> str:
        """对火山引擎 Ark 的 OpenAI 兼容接口发起一次聊天请求。"""
        if self._client is None:
            raise RuntimeError(
                "未配置可用的大模型客户端。请确认已安装 openai，并设置 SF_API_KEY / SF_LLM_MODEL / SF_API_BASE。"
            )

        response = await self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )

        try:
            content = response.choices[0].message.content
        except Exception as exc:  # pragma: no cover - 兼容不同 provider 的边界返回
            raise RuntimeError("大模型返回内容为空。") from exc

        if isinstance(content, str):
            text = content.strip()
        elif isinstance(content, list):
            parts: list[str] = []
            for item in content:
                if isinstance(item, str):
                    parts.append(item.strip())
                elif isinstance(item, dict):
                    maybe_text = item.get("text") or item.get("content")
                    if isinstance(maybe_text, str) and maybe_text.strip():
                        parts.append(maybe_text.strip())
            text = " ".join(parts).strip()
        else:
            text = str(content).strip()

        if not text:
            raise RuntimeError("大模型返回了空文本。")
        return text

    @staticmethod
    def _node_standard_answer(node: Dict[str, Any]) -> str:
        """兼容 standard_summary / standard_answer 两种字段名。"""
        return str(
            node.get("standard_summary")
            or node.get("standard_answer")
            or "暂无标准答案核心"
        ).strip()

    @staticmethod
    def _parse_score_json(raw_text: str) -> Dict[str, Any]:
        """尽量稳地从模型输出里提取 JSON，并校验 score / reason 字段。"""
        if not raw_text.strip():
            raise ValueError("模型判卷输出为空。")

        candidate_text = raw_text.strip()
        try:
            payload = json.loads(candidate_text)
        except json.JSONDecodeError:
            match = re.search(r"\{[\s\S]*\}", candidate_text)
            if not match:
                raise ValueError("模型输出中未找到合法 JSON 对象。")
            payload = json.loads(match.group(0))

        if not isinstance(payload, dict):
            raise ValueError("模型判卷输出不是 JSON 对象。")

        raw_score = payload.get("score", 60)
        if isinstance(raw_score, str):
            score_match = re.search(r"-?\d+", raw_score)
            raw_score = int(score_match.group(0)) if score_match else 60
        score = max(0, min(100, int(raw_score)))

        reason = str(payload.get("reason", "")).strip() or "模型未返回明确理由。"
        return {"score": score, "reason": reason}

    @staticmethod
    def _normalize_action(action_type: str) -> str:
        """把外部传入的动作名称统一成约定值。"""
        action = str(action_type).strip().upper()
        valid_actions = {
            ActionType.DEEP_DIVE.value,
            ActionType.PREREQUISITE.value,
            ActionType.LATERAL_MOVE.value,
        }
        if action not in valid_actions:
            raise ValueError(f"不支持的 action_type: {action_type}")
        return action

    @staticmethod
    def _clean_question(question: str) -> str:
        """清理模型输出，避免出现引号、前缀说明和空白噪音。"""
        cleaned = question.strip()
        cleaned = cleaned.strip('"').strip("'").strip()
        cleaned = re.sub(r"^(面试官[:：]\s*)", "", cleaned)
        cleaned = cleaned.replace("**", " ")
        for term in FORBIDDEN_REFERENCE_TERMS:
            cleaned = cleaned.replace(term, "")
        cleaned = re.sub(r"(参考|来自|根据)[^。！？?]{0,20}(资料|文档|面经|牛客网)", "", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned)
        sentences = [part.strip() for part in re.split(r"(?<=[。！？!?])", cleaned) if part.strip()]
        limited = "".join(sentences[:2]) if sentences else cleaned
        if len(limited) > 40:
            limited = limited[:40].rstrip("，,；;：: ")
        for term in FORBIDDEN_REFERENCE_TERMS:
            limited = limited.replace(term, "")
        if limited and limited[-1] not in "。！？!?":
            limited += "？"
        return limited

    def _fallback_question(
        self,
        next_node: Dict[str, Any],
        action_type: str,
        last_evaluation: Dict[str, Any],
    ) -> str:
        """
        当大模型不可用时的兜底追问模板。

        这样就算 API 没配好，整条面试链路也能本地演示。
        """
        concept_name = str(next_node.get("concept_name", "这个知识点")).strip()
        standard_answer = self._node_standard_answer(next_node)
        short_summary = standard_answer[:36] + "..." if len(standard_answer) > 36 else standard_answer
        score = int(last_evaluation.get("score", 60))

        if action_type == ActionType.DEEP_DIVE.value:
            return self._clean_question(
                f"嗯，前面你答得还可以，那我继续追问一下 {concept_name}，"
                f"你别只讲结论，把原理、场景和实现细节都展开说说。"
            )
        if action_type == ActionType.PREREQUISITE.value:
            return self._clean_question(
                f"这块你回答得还不够扎实，我们先往基础收一层。"
                f"你先讲清楚 {concept_name}，最好结合 {short_summary} 来说。"
            )
        return self._clean_question(
            f"那我们换个相关话题。你现在聊聊 {concept_name}，"
            f"我想听你结合原理和业务场景说明为什么这么设计，刚才那题你是 {score} 分。"
        )

    @staticmethod
    def build_opening_question(current_node: Dict[str, Any]) -> str:
        """构造首轮开场题，避免一上来就依赖模型。"""
        concept_name = str(current_node.get("concept_name", "当前知识点")).strip()
        return InterviewAgent._clean_question(
            f"我们先从 {concept_name} 开始吧。"
            f"你先按你的理解讲一讲它的核心概念、典型场景，还有线上会遇到哪些坑？"
        )


def _default_graph_path() -> Path:
    """返回仓库内置的示例图谱路径。"""
    return PROJECT_ROOT / "interview_system" / "knowledge_base" / "retrieval_index" / "mock_skill_tree.json"


async def interactive_demo() -> None:
    """
    命令行交互测试闭环。

    流程：
    1. 从默认起始节点开始发问。
    2. 输入候选人回答后，大模型打分。
    3. 根据分数决定图谱跳转动作。
    4. 生成下一道追问并继续循环。
    """
    graph_path = _default_graph_path()
    agent = InterviewAgent(graph_json_path=graph_path)

    current_node = agent.graph_manager.get_node_info(agent.current_node_id)
    if current_node is None:
        raise RuntimeError(f"无法找到起始节点: {agent.current_node_id}")

    print("=" * 80)
    print("AI 模拟面试引擎已启动")
    print(f"图谱文件: {graph_path}")
    print(f"起始节点: {current_node['concept_name']} ({current_node['node_id']})")
    if not agent.api_key or not agent.model:
        print("提示: 当前未检测到完整的大模型配置，将自动走本地保底追问。")
    print("=" * 80)
    print(f"面试官: {agent.build_opening_question(current_node)}")

    try:
        while True:
            user_input = input("\n候选人> ").strip()
            if user_input.lower() in {"exit", "quit"}:
                print("面试结束。")
                break

            score = await agent.evaluate_answer(user_input, current_node)
            evaluation = dict(agent.last_evaluation)
            action_type = agent.decide_next_action(score)
            next_node_id = agent.graph_manager.get_next_node(current_node["node_id"], action_type)

            print(f"\n判卷结果: {evaluation['score']} 分")
            print(f"判卷理由: {evaluation['reason']}")
            print(f"路由动作: {action_type}")

            if next_node_id is None:
                print("图谱里已经没有可继续追问的节点了，面试流程到此结束。")
                break

            next_node = agent.graph_manager.get_node_info(next_node_id)
            if next_node is None:
                print(f"图谱跳转异常，找不到目标节点: {next_node_id}")
                break

            next_question = await agent.generate_next_question(
                next_node=next_node,
                action_type=action_type,
                last_evaluation=evaluation,
            )

            print(f"下个节点: {next_node['concept_name']} ({next_node['node_id']})")
            print(f"面试官: {next_question}")

            current_node = next_node
            agent.current_node_id = next_node["node_id"]
    finally:
        await agent.close()


if __name__ == "__main__":
    asyncio.run(interactive_demo())
