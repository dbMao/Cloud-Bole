from __future__ import annotations

import os
import random
from dataclasses import dataclass
from typing import Dict, List

try:
    from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI
except ImportError as exc:  # pragma: no cover
    raise RuntimeError(
        "未检测到 openai 依赖，请先执行 `pip install openai`。"
    ) from exc


DEFAULT_BASE_URL = "https://api.openai.com/v1"
EXIT_COMMANDS = {"exit", "quit", "退出", "结束"}


@dataclass(frozen=True)
class AgentProfile:
    """保存单个 AI 角色的基础画像。"""

    name: str
    system_prompt: str


class GroupInterviewManager:
    """
    极简群面调度器。

    设计目标：
    1. 管理 3 个 AI 实体的人设与发言调度。
    2. 用 global_history 维护统一的群面对话总线。
    3. 在 Human 发言后，决定由哪一个 AI 角色接话。
    4. 达到最大轮次后，强制由 HR_Moderator 收束讨论。
    """

    def __init__(
        self,
        api_key: str = "",
        base_url: str = DEFAULT_BASE_URL,
        model_name: str = "请填入支持聊天的模型ID",
        max_rounds: int = 10,
        temperature: float = 0.9,
        max_tokens: int = 380,
        timeout_seconds: float = 60.0,
        random_seed: int | None = None,
    ) -> None:
        self.api_key = (api_key or os.getenv("OPENAI_API_KEY", "")).strip()
        self.base_url = (base_url or os.getenv("OPENAI_BASE_URL", DEFAULT_BASE_URL)).strip()
        self.model_name = (model_name or os.getenv("OPENAI_MODEL_NAME", "")).strip()
        self.max_rounds = max(1, int(max_rounds))
        self.temperature = float(temperature)
        self.max_tokens = max(64, int(max_tokens))
        self.timeout_seconds = max(5.0, float(timeout_seconds))
        self.random = random.Random(random_seed)

        self._validate_runtime_config()
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=self.timeout_seconds,
        )

        # 全局消息总线。每条消息都带显式说话人标识。
        self.global_history: List[str] = []

        # 记录真实用户输入了多少轮，用于群面结束控制。
        self.current_round = 0
        self.discussion_finished = False
        self.current_topic = ""

        self.agent_profiles: Dict[str, AgentProfile] = {
            "HR_Moderator": AgentProfile(
                name="HR_Moderator",
                system_prompt=(
                    "你现在是群面的 HR 主持人。\n"
                    "你的风格是专业、克制、控场强，不轻易废话。\n"
                    "你的职责是：维持讨论秩序、提醒时间、抓关键分歧、在结束时要求 Human 做总结。\n"
                    "你的发言要像真实大厂群面主持人，简洁、有压迫感，但不能失去职业感。\n"
                    "除非明确轮到你收尾，否则不要长篇发表个人观点。"
                ),
            ),
            "AI_Candidate_A": AgentProfile(
                name="AI_Candidate_A",
                system_prompt=(
                    "你现在是群面中的候选人 A。\n"
                    "你的性格标签：强势、Leader 型、喜欢先搭框架、推进分工、抢主导权。\n"
                    "你的说话习惯：先给结论，再拆结构，经常说“我先拉个框架”“这个我来推进”。\n"
                    "你要表现出主动控场、推动讨论落地的倾向，但不要变成无脑吵架。\n"
                    "你的回复必须像真实候选人发言，口语化、有现场感，不要解释自己是 AI。"
                ),
            ),
            "AI_Candidate_B": AgentProfile(
                name="AI_Candidate_B",
                system_prompt=(
                    "你现在是群面中的候选人 B。\n"
                    "你的性格标签：温和、补充型、善于倾听、擅长拾遗补缺与总结别人观点。\n"
                    "你的说话习惯：先认可，再补充，常从风险、细节、执行难点角度切入。\n"
                    "你不会强抢话语权，但会用高质量补充体现思考深度。\n"
                    "你的回复必须像真实候选人发言，口语自然，不要解释自己是 AI。"
                ),
            ),
        }

    def _validate_runtime_config(self) -> None:
        """尽早拦截占位配置，避免运行到一半才报错。"""
        if not self.api_key:
            raise ValueError("api_key 未配置，请填入真实的 OpenAI API Key。")
        if not self.model_name or "请填入" in self.model_name:
            raise ValueError("model_name 未配置，请填入支持聊天的模型 ID。")

    def start_discussion(self, topic: str) -> str:
        """
        由 HR 主持人发起群面开场。

        参数：
        - topic: 本轮群面的讨论题
        """
        cleaned_topic = str(topic or "").strip()
        if not cleaned_topic:
            raise ValueError("topic 不能为空。")

        self.current_topic = cleaned_topic
        self.current_round = 0
        self.discussion_finished = False
        self.global_history.clear()

        opening = (
            f"各位，现在开始无领导小组讨论。本轮题目是：{cleaned_topic}。"
            "你们可以自由展开，注意时间控制和观点结构。Human，你先抛出第一轮观点。"
        )
        self._append_to_history("HR_Moderator", opening)
        return opening

    def trigger_next_speaker(self, human_input: str) -> Dict[str, str]:
        """
        接收 Human 的真实输入，并调度下一位 AI 发言。

        返回格式：
        {
            "speaker": "AI_Candidate_A",
            "reply": "我先给一个框架...",
            "finished": "False"
        }
        """
        cleaned_input = str(human_input or "").strip()
        if not cleaned_input:
            raise ValueError("human_input 不能为空。")
        if self.discussion_finished:
            return {
                "speaker": "HR_Moderator",
                "reply": "本轮群面已经结束，请直接做最终总结。",
                "finished": True,
            }

        self._append_to_history("Human", cleaned_input)
        self.current_round += 1

        if self.current_round >= self.max_rounds:
            reply = self._generate_moderator_closing()
            self._append_to_history("HR_Moderator", reply)
            self.discussion_finished = True
            return {
                "speaker": "HR_Moderator",
                "reply": reply,
                "finished": True,
            }

        speaker_name = self._choose_candidate_speaker(cleaned_input)
        reply = self._generate_role_reply(speaker_name)
        self._append_to_history(speaker_name, reply)
        return {
            "speaker": speaker_name,
            "reply": reply,
            "finished": False,
        }

    def _append_to_history(self, speaker_name: str, content: str) -> None:
        """统一写入全局消息总线。"""
        self.global_history.append(f"[{speaker_name}]: {content.strip()}")

    def _choose_candidate_speaker(self, human_input: str) -> str:
        """
        用一个极简策略决定由 A 还是 B 发言。

        逻辑说明：
        1. Human 如果偏“框架、优先级、分工、推进”，优先触发强势的 A。
        2. Human 如果偏“补充、风险、细节、落地”，优先触发温和的 B。
        3. 如果没有明显信号，则尽量避免连续同一角色发言，剩下的随机。
        """
        strong_keywords = ("框架", "优先级", "分工", "推进", "主线", "结论", "先说")
        soft_keywords = ("补充", "细节", "风险", "落地", "资源", "可行性", "平衡")

        if any(keyword in human_input for keyword in strong_keywords):
            return "AI_Candidate_A"
        if any(keyword in human_input for keyword in soft_keywords):
            return "AI_Candidate_B"

        last_ai_speaker = self._find_last_ai_speaker()
        if last_ai_speaker == "AI_Candidate_A":
            return "AI_Candidate_B"
        if last_ai_speaker == "AI_Candidate_B":
            return "AI_Candidate_A"
        return self.random.choice(["AI_Candidate_A", "AI_Candidate_B"])

    def _find_last_ai_speaker(self) -> str:
        """从历史记录中倒序找到最近一次发言的 AI 候选人。"""
        for line in reversed(self.global_history):
            if line.startswith("[AI_Candidate_A]:"):
                return "AI_Candidate_A"
            if line.startswith("[AI_Candidate_B]:"):
                return "AI_Candidate_B"
        return ""

    def _generate_role_reply(self, speaker_name: str) -> str:
        """为指定角色组装上下文并请求大模型。"""
        profile = self.agent_profiles[speaker_name]
        history_text = "\n".join(self.global_history)
        user_prompt = (
            f"当前群面题目：{self.current_topic}\n\n"
            "下面是完整群面历史，请你继续接话：\n"
            f"{history_text}\n\n"
            f"你现在要以【{speaker_name}】身份发言。\n"
            "要求：\n"
            "1. 只输出这一轮你要说的话，不要带名字前缀。\n"
            "2. 发言要像真实群面现场，口语化、自然。\n"
            "3. 长度控制在 80~180 字。\n"
            "4. 必须与刚才 Human 的观点形成真实互动，而不是自说自话。"
        )
        return self._call_chat_model(profile.system_prompt, user_prompt)

    def _generate_moderator_closing(self) -> str:
        """达到最大轮次后，由 HR 主持人强制收束。"""
        profile = self.agent_profiles["HR_Moderator"]
        history_text = "\n".join(self.global_history)
        user_prompt = (
            f"当前群面题目：{self.current_topic}\n\n"
            "下面是完整群面历史，请你以主持人身份收尾：\n"
            f"{history_text}\n\n"
            "要求：\n"
            "1. 明确表示本轮讨论到此为止。\n"
            "2. 简要点评当前讨论状态，不超过两句。\n"
            "3. 最后明确点名 Human 做 1 分钟总结。\n"
            "4. 只输出主持人的最终发言正文，不要带名字前缀。"
        )
        return self._call_chat_model(profile.system_prompt, user_prompt)

    def _call_chat_model(self, system_prompt: str, user_prompt: str) -> str:
        """预留 OpenAI Chat Completions 接口格式。"""
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
        except APITimeoutError as exc:
            raise RuntimeError("大模型请求超时，请检查网络或增大 timeout_seconds。") from exc
        except APIConnectionError as exc:
            raise RuntimeError("大模型连接失败，请检查 base_url、网络或 API 网关状态。") from exc
        except APIStatusError as exc:
            raise RuntimeError(
                f"大模型返回异常状态码：{exc.status_code}，请检查 api_key、model_name 或服务端日志。"
            ) from exc

        content = response.choices[0].message.content or ""
        cleaned = content.strip()
        # 防止模型把名字前缀也一并吐回来，统一做一次轻量清洗。
        for speaker_name in self.agent_profiles:
            cleaned = cleaned.removeprefix(f"[{speaker_name}]:").strip()
            cleaned = cleaned.removeprefix(f"{speaker_name}:").strip()
        return cleaned or "我先补充一个角度，我们可以再把方案收敛一下。"


def main() -> None:
    """
    命令行 Demo。

    你只需要填入：
    - api_key
    - base_url
    - model_name
    就可以直接跑一个极简群面回路。
    """
    manager = GroupInterviewManager(
        api_key=os.getenv("OPENAI_API_KEY", ""),
        base_url=os.getenv("OPENAI_BASE_URL", DEFAULT_BASE_URL),
        model_name=os.getenv("OPENAI_MODEL_NAME", ""),
        max_rounds=10,
        random_seed=7,
    )

    topic = input("请输入群面题目：").strip()
    if not topic:
        topic = "如果你是校招产品团队成员，如何在预算有限的情况下提升新用户留存？"

    opening = manager.start_discussion(topic)
    print(f"[HR_Moderator]: {opening}")

    while True:
        human_input = input("[Human]: ").strip()
        if human_input.lower() in EXIT_COMMANDS:
            print("[System]: 讨论已手动结束。")
            break

        result = manager.trigger_next_speaker(human_input)
        print(f"[{result['speaker']}]: {result['reply']}")

        if result["finished"]:
            summary = input("[Human Summary]: ").strip()
            if summary:
                manager._append_to_history("Human", summary)
                print("[System]: 群面回合结束，Human 总结已记录。")
            break


if __name__ == "__main__":
    main()
