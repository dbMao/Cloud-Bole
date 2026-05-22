"""
一个可直接在终端运行的 AI 面试官 Agent 脚本。

设计目标：
1. 使用 OpenAI Python SDK 的 Chat Completions 方式发起对话请求。
2. 通过全局 chat_history 维护多轮上下文记忆。
3. 每轮都动态注入 System Prompt，让模型始终知道“当前考察题目”和“标准答案参考”。
4. 通过 [NEXT_QUESTION] 特殊标记，把“是否切题”的控制权交给模型。

使用说明：
1. 先安装依赖：pip install openai
2. 修改 main() 里的 API 配置和题库路径
3. 运行：python interview_agent.py

说明：
- OpenAI 官方对新项目更推荐 Responses API，但你当前需求明确要求自行拼装 messages，
  并且每轮都把动态 system prompt 放到 messages[0]，因此这里采用 Chat Completions API。
- 如果你接的是兼容 OpenAI 协议的第三方网关，也只需要改 base_url 和 model_name 即可。
"""

from __future__ import annotations

import json
import os
import random
import re
import sys
from pathlib import Path
from typing import Any

try:
    from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI
except ImportError as exc:  # pragma: no cover - 依赖缺失时给出更明确的提示
    raise RuntimeError(
        "未检测到 openai 依赖，请先执行 `pip install openai` 或 `pip install -r requirements.txt`。"
    ) from exc


PROJECT_ROOT = Path(__file__).resolve().parent
NEXT_QUESTION_TOKEN = "[NEXT_QUESTION]"
EXIT_COMMANDS = {"exit", "quit", "bye", "结束", "退出"}
DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_TIMEOUT_SECONDS = 60.0
QUESTION_BANK_CANDIDATES = (
    "interview_system/knowledge_base/cleaned_json/java",
    "interview_system/knowledge_base/cleaned_json/java/technical",
)
PLACEHOLDER_MARKERS = (
    "请填写",
    "your_api_key",
    "your api key",
    "your_model_name",
    "your model name",
    "replace_me",
    "placeholder",
    "示例",
)


class InterviewAgent:
    """
    一个“具备多轮记忆 + 拟真人设 + 自主切题能力”的终端 AI 面试官。

    关键状态：
    - self.question_bank: 题库列表，元素结构至少包含 question / standard_answer
    - self.chat_history: 全局对话记忆，按 OpenAI messages 规范存储
    - self.current_question / self.current_standard_answer: 当前题目的上下文
    """

    def __init__(
        self,
        api_key: str = "",
        base_url: str = DEFAULT_BASE_URL,
        model_name: str = "",
        question_bank_path: str | Path = "",
        question_mode: str = "sequential",
        random_seed: int | None = None,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        temperature: float = 0.85,
        max_tokens: int = 700,
    ) -> None:
        """
        初始化 Agent。

        参数说明：
        - api_key: 你的 OpenAI API Key，或兼容网关的 Key
        - base_url: OpenAI 官方地址默认是 https://api.openai.com/v1
                    如果你接的是兼容 OpenAI 协议的网关，这里替换成对应地址
        - model_name: 必须填写一个“支持聊天”的模型 ID 或部署名
        - question_bank_path: 本地题库 JSON 路径，支持相对路径和绝对路径
        - question_mode: "sequential" 顺序出题，"random" 随机出题
        - random_seed: 随机模式下的随机种子，便于复现实验
        - timeout_seconds: 单次请求超时时间
        - temperature: 面试官说话的发散度
        - max_tokens: 单次回复最大输出长度
        """
        self.api_key = self._normalize_config_value(api_key or os.getenv("OPENAI_API_KEY", ""))
        self.base_url = self._normalize_config_value(base_url or os.getenv("OPENAI_BASE_URL", DEFAULT_BASE_URL))
        self.model_name = self._normalize_config_value(model_name or os.getenv("OPENAI_MODEL_NAME", ""))
        self.question_mode = str(question_mode).strip().lower() or "sequential"
        self.timeout_seconds = max(5.0, float(timeout_seconds))
        self.temperature = float(temperature)
        self.max_tokens = max(128, int(max_tokens))

        # 全局对话记忆。这里严格按 Chat Completions 的 messages 结构存储。
        self.chat_history: list[dict[str, str]] = []

        # 当前题目的动态上下文。每次切题时都会更新。
        self.current_question: str = ""
        self.current_standard_answer: str = ""
        self.current_round: int = 0

        self._validate_runtime_config()
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=self.timeout_seconds,
        )

        self.question_bank_path = self._resolve_question_bank_path(question_bank_path)
        self.question_bank = self._load_question_bank(self.question_bank_path)

        self.random_generator = random.Random(random_seed)
        self.question_order = list(range(len(self.question_bank)))
        if self.question_mode == "random":
            self.random_generator.shuffle(self.question_order)
        elif self.question_mode != "sequential":
            raise ValueError("question_mode 只支持 'sequential' 或 'random'。")

        self._question_pointer = -1

    def _validate_runtime_config(self) -> None:
        """在启动前尽早校验关键配置，避免程序跑到一半才报错。"""
        if not self.api_key or self._looks_like_placeholder(self.api_key):
            raise ValueError(
                "api_key 未正确配置。请在 main() 中填入真实 API Key，或设置环境变量 OPENAI_API_KEY。"
            )

        if not self.model_name or self._looks_like_placeholder(self.model_name):
            raise ValueError(
                "model_name 未正确配置。请填写一个支持聊天的模型 ID 或兼容网关部署名。"
            )

    @staticmethod
    def _normalize_config_value(value: str | None) -> str:
        """去掉首尾空白与多余引号，降低配置填写时的踩坑概率。"""
        return str(value or "").strip().strip('"').strip("'")

    @staticmethod
    def _looks_like_placeholder(value: str) -> bool:
        """识别常见占位符，避免把“请填写 API Key”这种文本当成真实配置。"""
        lower_value = value.lower()
        return any(marker in lower_value for marker in PLACEHOLDER_MARKERS)

    def _resolve_question_bank_path(self, question_bank_path: str | Path) -> Path:
        """
        解析题库路径。

        处理策略：
        1. 如果用户明确传了路径，优先使用该路径。
        2. 如果没传，则按仓库内常见位置做自动探测。
        3. 支持相对路径和绝对路径。
        """
        explicit_path = str(question_bank_path).strip()
        if explicit_path:
            candidate = Path(explicit_path).expanduser()
            if not candidate.is_absolute():
                candidate = (PROJECT_ROOT / candidate).resolve()

            if not candidate.exists() or not candidate.is_file():
                raise FileNotFoundError(f"你指定的题库文件不存在：{candidate}")
            return candidate

        candidates: list[Path] = [Path(candidate) for candidate in QUESTION_BANK_CANDIDATES]

        for raw_candidate in candidates:
            candidate = raw_candidate.expanduser()
            if not candidate.is_absolute():
                candidate = (PROJECT_ROOT / candidate).resolve()

            if candidate.exists():
                return candidate

        candidate_lines = "\n".join(f"- {str((PROJECT_ROOT / Path(item)).resolve())}" for item in QUESTION_BANK_CANDIDATES)
        raise FileNotFoundError(
            "未找到可用的题库 JSON 文件。请检查 question_bank_path 是否正确。\n"
            f"已尝试的默认路径：\n{candidate_lines}"
        )

    def _load_question_bank(self, file_path: Path) -> list[dict[str, str]]:
        """
        读取并清洗题库数据。

        要求题库最少包含：
        - question
        - standard_answer

        兼容策略：
        - 如果历史数据里用了 standard_summary / answer 等字段，也尽量兜底兼容
        - 自动跳过坏数据、空数据和重复题目
        """
        file_candidates = [file_path] if file_path.is_file() else sorted(file_path.rglob("*.json"))
        if not file_candidates:
            raise ValueError(f"Question bank path contains no JSON files: {file_path}")

        cleaned_items: list[dict[str, str]] = []
        seen_questions: set[str] = set()

        for candidate in file_candidates:
            raw_text = self._read_text_with_fallback_encodings(candidate)

            try:
                payload = json.loads(raw_text)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Question bank JSON parse failed: {candidate}") from exc

            if not isinstance(payload, list):
                raise ValueError("Question bank JSON top-level payload must be a list.")

            for item in payload:
                if not isinstance(item, dict):
                    continue

                question = self._normalize_text(item.get("question", ""))
                standard_answer = self._normalize_text(
                    item.get("standard_answer")
                    or item.get("standard_summary")
                    or item.get("answer")
                    or ""
                )

                if not question or not standard_answer:
                    continue

                normalized_key = re.sub(r"\s+", " ", question).strip().lower()
                if normalized_key in seen_questions:
                    continue
                seen_questions.add(normalized_key)

                cleaned_items.append(
                    {
                        "question": question,
                        "standard_answer": standard_answer,
                    }
                )

        if not cleaned_items:
            raise ValueError(f"No valid question items found under: {file_path}")

        return cleaned_items

    @staticmethod
    def _read_text_with_fallback_encodings(file_path: Path) -> str:
        """兼容 UTF-8 / UTF-8-SIG / GB 系编码，尽量避免中文文件读取乱码。"""
        encodings = ("utf-8", "utf-8-sig", "gb18030", "gbk")
        for encoding in encodings:
            try:
                return file_path.read_text(encoding=encoding)
            except UnicodeDecodeError:
                continue

        raise UnicodeDecodeError(
            "unknown",
            b"",
            0,
            1,
            f"无法识别题库文件编码：{file_path}",
        )

    @staticmethod
    def _normalize_text(value: Any) -> str:
        """做轻量文本清洗，保留换行，但去掉无意义的首尾空白。"""
        text = str(value or "").replace("\r\n", "\n").replace("\r", "\n").strip()
        text = re.sub(r"[ \t]+\n", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def _move_to_next_question(self) -> bool:
        """
        将“当前题目”推进到下一题。

        返回值：
        - True: 成功切到下一题
        - False: 题库已经问完
        """
        if self._question_pointer + 1 >= len(self.question_order):
            return False

        self._question_pointer += 1
        self.current_round = self._question_pointer + 1

        current_item = self.question_bank[self.question_order[self._question_pointer]]
        self.current_question = current_item["question"]
        self.current_standard_answer = current_item["standard_answer"]
        return True

    def _build_system_prompt(self) -> str:
        """
        每次调用模型前动态生成 System Prompt。

        这是整个 Agent 的“灵魂开关”：
        - 当前题目发生变化时，Prompt 也会同步变化
        - 标准答案只作为模型的“底层评估参考”，不应被机械背诵出来
        """
        return f"""
你现在是一位真实、资深、略带幽默和压迫感的大厂技术面试官。
【当前考察问题】：{self.current_question}
【底层标准答案参考】：{self.current_standard_answer}

【你的行为准则】：
1. 保持高拟真人设：如果候选人闲聊、吐槽（如“你像个人机”）、打招呼，你要像真人一样幽默应对或反击，千万别像机器人一样直接打分。
2. 互动式考察：如果候选人正在答题，请结合【标准答案】进行口语化点评。答得好就顺势肯定，答得差就犀利指出漏洞，并尝试引导。
3. 流程控制暗号：如果你认为当前问题已经聊透了，或者候选人答得太烂你想切题了，请在回复的最后加上特殊标记 `[NEXT_QUESTION]`。一旦输出这个标记，系统会自动给你换下一题。
4. 【标准答案】只允许你内部参考，不要原封不动背诵，不要泄露“这是标准答案”这类系统视角。
5. 回答必须像真实中文技术面试官，语气自然、有压迫感但不过度失礼，优先使用口语化短句。
""".strip()

    def _build_messages(self) -> list[dict[str, str]]:
        """把“动态 system prompt + 全局聊天历史”拼成一次完整请求。"""
        return [{"role": "system", "content": self._build_system_prompt()}, *self.chat_history]

    def _call_model(self) -> str:
        """
        调用大模型生成回复。

        这里使用 Chat Completions：
        - 完全符合你要求的 messages 结构
        - 可以明确把动态 system prompt 放在第一位
        """
        messages = self._build_messages()

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
        except APITimeoutError as exc:
            raise RuntimeError("模型请求超时，请检查网络、base_url 或 provider 侧延迟。") from exc
        except APIConnectionError as exc:
            raise RuntimeError("无法连接到模型服务，请检查网络、API 地址和代理配置。") from exc
        except APIStatusError as exc:
            detail = ""
            try:
                detail = exc.response.text
            except Exception:
                detail = str(exc)
            raise RuntimeError(f"模型服务返回异常状态码：{detail}") from exc

        content = self._extract_message_text(response)
        if not content:
            raise RuntimeError("模型返回了空内容，无法继续当前轮对话。")
        return content

    @staticmethod
    def _extract_message_text(response: Any) -> str:
        """
        尽量稳健地从返回对象里提取文本。

        兼容情况：
        - content 是普通字符串
        - content 是列表，列表项里带 text/content 字段
        """
        try:
            content = response.choices[0].message.content
        except Exception as exc:
            raise RuntimeError("无法从模型响应中提取 message.content。") from exc

        if isinstance(content, str):
            return content.strip()

        if isinstance(content, list):
            parts: list[str] = []
            for item in content:
                if isinstance(item, str):
                    if item.strip():
                        parts.append(item.strip())
                    continue

                if isinstance(item, dict):
                    text = item.get("text") or item.get("content")
                    if isinstance(text, str) and text.strip():
                        parts.append(text.strip())

            return " ".join(parts).strip()

        return str(content).strip()

    @staticmethod
    def _strip_next_question_token(text: str) -> tuple[str, bool]:
        """
        拦截并清理 [NEXT_QUESTION]。

        返回：
        - cleaned_text: 去掉标记后的可展示文本
        - should_switch: 是否应该切题
        """
        should_switch = NEXT_QUESTION_TOKEN in text
        cleaned_text = text.replace(NEXT_QUESTION_TOKEN, "").strip()
        cleaned_text = re.sub(r"\n{3,}", "\n\n", cleaned_text).strip()
        return cleaned_text, should_switch

    def _build_opening_question(self, is_first_question: bool) -> str:
        """
        为当前题目生成一个本地开场白。

        这里不额外调用模型，原因是：
        - 首题直接进入更稳定，不容易卡在“开场白生成失败”
        - 切题时也能立即发问，流程更顺畅
        """
        if is_first_question:
            return f"我们直接开始，第一题：{self.current_question}"
        return f"这题先收一下，下一题：{self.current_question}"

    def _print_interviewer_text(self, text: str) -> None:
        """统一输出面试官文本，方便后续替换成 GUI/语音时复用。"""
        if text.strip():
            print(f"\n面试官：{text}")

    def run(self) -> None:
        """
        启动终端主循环。

        主流程：
        1. 先切到第一题，并由面试官主动发问
        2. 循环接收用户输入
        3. 每轮都把 [动态 System Prompt] + chat_history 发给模型
        4. 拦截 [NEXT_QUESTION]，决定是否自动切题
        """
        if not self._move_to_next_question():
            raise RuntimeError("题库为空，无法开始面试。")

        opening_text = self._build_opening_question(is_first_question=True)
        self.chat_history.append({"role": "assistant", "content": opening_text})

        print("=" * 88)
        print("AI 面试官 Agent 已启动")
        print(f"题库路径：{self.question_bank_path}")
        print(f"出题模式：{self.question_mode}")
        print(f"模型名称：{self.model_name}")
        print("输入 exit / quit / 退出，可随时结束面试。")
        print("=" * 88)
        self._print_interviewer_text(opening_text)

        while True:
            try:
                user_input = input("\n候选人> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n\n面试官：行，今天先到这，回去把基础再过一遍。")
                break

            if not user_input:
                print("\n面试官：别沉默，先把这题答了；如果不想继续，直接输入 exit。")
                continue

            if user_input.lower() in EXIT_COMMANDS:
                print("\n面试官：可以，今天这轮先结束。")
                break

            # 先把候选人的话加入全局记忆，再调用模型，严格符合多轮对话流程。
            self.chat_history.append({"role": "user", "content": user_input})

            try:
                assistant_reply = self._call_model()
            except Exception as exc:
                # 这轮模型没有成功处理候选人的输入，因此把刚才那条 user 消息撤回，
                # 避免历史中出现“只有问题没有回答”的脏上下文。
                self.chat_history.pop()
                print(f"\n[本轮调用失败] {exc}")
                print("面试官：刚刚链路抖了一下，你把刚才那段再说一遍。")
                continue

            # 先按原始回复写入历史，再经过拦截器清洗，满足“先写入后拦截”的流程要求。
            self.chat_history.append({"role": "assistant", "content": assistant_reply})

            cleaned_reply, should_switch = self._strip_next_question_token(assistant_reply)
            self.chat_history[-1]["content"] = cleaned_reply or assistant_reply

            if cleaned_reply:
                self._print_interviewer_text(cleaned_reply)

            if not should_switch:
                continue

            if not self._move_to_next_question():
                print("\n面试官：行，题库我已经问完了，今天面到这里。")
                break

            next_question_text = self._build_opening_question(is_first_question=False)
            self.chat_history.append({"role": "assistant", "content": next_question_text})
            self._print_interviewer_text(next_question_text)


def main() -> None:
    """
    运行入口。

    你只需要修改下面这几个配置：
    - api_key
    - base_url
    - model_name
    - question_bank_path
    """
    agent = InterviewAgent(
        api_key="请填写你的 API Key",
        base_url="https://api.openai.com/v1",
        model_name="请填写支持聊天的模型 ID，例如 gpt-4o-mini",
        question_bank_path="interview_system/knowledge_base/cleaned_json/java",
        question_mode="sequential",  # 可改成 "random"
        timeout_seconds=60,
        temperature=0.85,
        max_tokens=700,
    )

    agent.run()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"[启动失败] {exc}")
        sys.exit(1)
