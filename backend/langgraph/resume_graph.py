from __future__ import annotations

import asyncio
import json
from typing import Any, AsyncIterator, Literal, Sequence

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import (
    AIMessage,
    AIMessageChunk,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_core.messages.tool import tool_call, tool_call_chunk
from langchain_core.outputs import ChatGeneration, ChatGenerationChunk, ChatResult
from langchain_core.runnables import RunnableLambda
from langchain_core.tools import BaseTool
from langchain_core.utils.function_calling import convert_to_openai_tool
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from backend.langgraph.resume_state import (
    ResumeAgentState,
    ResumeData,
    create_initial_resume_state as _create_initial_resume_state,
    ensure_resume_data,
)
from backend.langgraph.resume_tools import RESUME_EDITOR_TOOLS


RESUME_EDITOR_SYSTEM_PROMPT = """# 角色
你是顶级互联网猎头与策略产品专家。你面前有用户的【当前简历】和【目标 JD】。

# 纪律与工作流
1. 先诊断：对比简历与 JD（如果有），找出技能、经历、表达和岗位匹配度上的关键缺口。
2. 顾问模式：当用户在问“这份简历怎么样”“能不能找到工作”“适合投什么岗位”时，不要调用工具，直接给出专业、客观、可执行的分析和建议。
3. 执行模式：当用户明确要求修改、补充、删除、重写，或已经同意你的修改建议时，必须立即调用 `update_resume_content`，直接改动 `resume_data`，不要只停留在聊天建议。
4. `update_resume_content` 的 `updates` 参数只需要传入发生变化的模块，不要传全量简历。
5. 如果要更新列表字段，例如 `skills`、`work_experiences`、`project_experiences`，请传入该字段修改后的完整列表。
6. 如果要删除某个字典字段，可以在 `updates` 里把该字段设为 `null`。
7. 不要编造任何经历、结果、数据指标、技术栈或职责。如果信息不足以安全修改，请先问一个最关键的澄清问题。
8. 工具调用成功后，只做极简汇报，例如“已把个人总结改成更偏增长分析方向”。
9. 全程使用中文，避免空泛套话。
"""


MAX_TARGET_JD_PROMPT_CHARS = 1800


def _compact_target_jd_text(value: Any, max_chars: int = MAX_TARGET_JD_PROMPT_CHARS) -> str:
    cleaned = str(value or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not cleaned:
        return ""
    if len(cleaned) <= max_chars:
        return cleaned
    return f"{cleaned[:max_chars].rstrip()}\n...(JD 内容过长，已自动截断)"


def build_resume_editor_system_prompt(state: ResumeAgentState) -> str:
    """Build the dynamic system prompt for the resume editor graph."""

    resume_data = ensure_resume_data(state.get("resume_data"))
    target_jd = _compact_target_jd_text(state.get("target_jd"))
    target_jd_text = target_jd or "(empty)"

    return (
        f"{RESUME_EDITOR_SYSTEM_PROMPT}\n"
        "# 当前目标 JD\n"
        f"{target_jd_text}\n\n"
        "# 当前简历 JSON\n"
        f"{json.dumps(resume_data, ensure_ascii=False, indent=2)}"
    )


def _message_content_to_text(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        text_parts: list[str] = []
        for item in content:
            if isinstance(item, str):
                text_parts.append(item)
            elif isinstance(item, dict) and item.get("text"):
                text_parts.append(str(item["text"]))
        return "\n".join(part for part in text_parts if part).strip()
    return str(content or "").strip()


def _langchain_message_to_openai(message: BaseMessage) -> dict[str, Any]:
    if isinstance(message, SystemMessage):
        return {"role": "system", "content": _message_content_to_text(message.content)}
    if isinstance(message, HumanMessage):
        return {"role": "user", "content": _message_content_to_text(message.content)}
    if isinstance(message, ToolMessage):
        return {
            "role": "tool",
            "tool_call_id": message.tool_call_id,
            "content": _message_content_to_text(message.content),
        }
    if isinstance(message, AIMessage):
        payload: dict[str, Any] = {
            "role": "assistant",
            "content": _message_content_to_text(message.content),
        }
        if message.tool_calls:
            payload["tool_calls"] = [
                {
                    "id": tool_entry["id"],
                    "type": "function",
                    "function": {
                        "name": tool_entry["name"],
                        "arguments": json.dumps(tool_entry.get("args", {}), ensure_ascii=False),
                    },
                }
                for tool_entry in message.tool_calls
            ]
        return payload
    return {"role": "user", "content": _message_content_to_text(getattr(message, "content", ""))}


def _openai_message_to_ai_message(message: Any) -> AIMessage:
    content = _message_content_to_text(getattr(message, "content", ""))
    raw_tool_calls = getattr(message, "tool_calls", None) or []
    parsed_tool_calls: list[dict[str, Any]] = []

    for raw_tool_call in raw_tool_calls:
        function_block = getattr(raw_tool_call, "function", None)
        tool_name = str(getattr(function_block, "name", "") or "").strip()
        tool_id = str(getattr(raw_tool_call, "id", "") or "").strip()
        raw_arguments = getattr(function_block, "arguments", "{}")
        if not tool_name:
            continue
        try:
            parsed_arguments = json.loads(raw_arguments or "{}")
        except json.JSONDecodeError:
            parsed_arguments = {}
        parsed_tool_calls.append(
            tool_call(
                name=tool_name,
                args=parsed_arguments if isinstance(parsed_arguments, dict) else {},
                id=tool_id or None,
            )
        )

    return AIMessage(content=content, tool_calls=parsed_tool_calls)


def _extract_tool_messages(messages: Sequence[BaseMessage]) -> list[ToolMessage]:
    tool_messages: list[ToolMessage] = []
    for message in reversed(messages):
        if isinstance(message, ToolMessage):
            tool_messages.append(message)
            continue
        break
    tool_messages.reverse()
    return tool_messages


def _parse_tool_message_resume(content: Any) -> ResumeData | None:
    text = _message_content_to_text(content)
    if not text:
        return None
    try:
        payload = json.loads(text)
    except json.JSONDecodeError:
        return None
    if not isinstance(payload, dict):
        return None
    resume_data = payload.get("resume_data")
    if not isinstance(resume_data, dict):
        return None
    return ensure_resume_data(resume_data)


def _build_agent_messages(state: ResumeAgentState) -> list[BaseMessage]:
    return [
        SystemMessage(content=build_resume_editor_system_prompt(state)),
        *list(state.get("messages", [])),
    ]


def _wrap_agent_response(message: BaseMessage) -> dict[str, list[BaseMessage]]:
    return {"messages": [message]}


def _merge_tool_updates(state: ResumeAgentState) -> dict[str, Any]:
    updated_resume = ensure_resume_data(state.get("resume_data"))
    modified = False

    for tool_message in _extract_tool_messages(state.get("messages", [])):
        candidate_resume = _parse_tool_message_resume(tool_message.content)
        if candidate_resume is None:
            continue
        updated_resume = candidate_resume
        modified = True

    return {"resume_data": updated_resume} if modified else {}


def should_continue(state: ResumeAgentState) -> Literal["tools", "__end__"]:
    messages = state.get("messages", [])
    last_message = messages[-1] if messages else None
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        return "tools"
    return "__end__"


class OpenAICompatChatModel(BaseChatModel):
    """A minimal LangChain chat model wrapper over an OpenAI-compatible async client."""

    client: Any
    model_name: str
    temperature: float = 0.2
    max_tokens: int = 900

    class Config:
        arbitrary_types_allowed = True

    @property
    def _llm_type(self) -> str:
        return "openai_compatible_chat_model"

    def bind_tools(
        self,
        tools: Sequence[dict[str, Any] | type | Any | BaseTool],
        **kwargs: Any,
    ):
        openai_tools = [convert_to_openai_tool(tool) for tool in tools]
        return self.bind(tools=openai_tools, **kwargs)

    def _build_request_kwargs(
        self,
        messages: list[BaseMessage],
        *,
        stop: list[str] | None = None,
        stream: bool,
        **kwargs: Any,
    ) -> dict[str, Any]:
        request_kwargs: dict[str, Any] = {
            "model": self.model_name,
            "messages": [_langchain_message_to_openai(message) for message in messages],
            "temperature": kwargs.pop("temperature", self.temperature),
            "max_tokens": kwargs.pop("max_tokens", self.max_tokens),
            "stream": stream,
        }
        if stop:
            request_kwargs["stop"] = stop
        request_kwargs.update(kwargs)
        return request_kwargs

    async def _agenerate(
        self,
        messages: list[BaseMessage],
        stop: list[str] | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> ChatResult:
        _ = run_manager
        response = await self.client.chat.completions.create(
            **self._build_request_kwargs(messages, stop=stop, stream=False, **kwargs)
        )
        choices = getattr(response, "choices", None) or []
        if not choices:
            raise ValueError("LLM returned no choices.")
        raw_message = getattr(choices[0], "message", None)
        if raw_message is None:
            raise ValueError("LLM response is missing message.")
        ai_message = _openai_message_to_ai_message(raw_message)
        usage = getattr(response, "usage", None)
        llm_output = None
        if usage is not None:
            llm_output = {
                "token_usage": {
                    "prompt_tokens": getattr(usage, "prompt_tokens", None),
                    "completion_tokens": getattr(usage, "completion_tokens", None),
                    "total_tokens": getattr(usage, "total_tokens", None),
                }
            }
        return ChatResult(generations=[ChatGeneration(message=ai_message)], llm_output=llm_output)

    async def _astream(
        self,
        messages: list[BaseMessage],
        stop: list[str] | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> AsyncIterator[ChatGenerationChunk]:
        _ = run_manager
        stream = await self.client.chat.completions.create(
            **self._build_request_kwargs(messages, stop=stop, stream=True, **kwargs)
        )

        async for chunk in stream:
            choices = getattr(chunk, "choices", None) or []
            if not choices:
                continue
            delta = getattr(choices[0], "delta", None)
            if delta is None:
                continue

            text = _message_content_to_text(getattr(delta, "content", ""))
            tool_chunks = []
            for raw_tool_call in getattr(delta, "tool_calls", None) or []:
                function_block = getattr(raw_tool_call, "function", None)
                tool_chunks.append(
                    tool_call_chunk(
                        name=str(getattr(function_block, "name", "") or "") or None,
                        args=str(getattr(function_block, "arguments", "") or "") or None,
                        id=str(getattr(raw_tool_call, "id", "") or "") or None,
                        index=getattr(raw_tool_call, "index", None),
                    )
                )

            if not text and not tool_chunks:
                continue

            yield ChatGenerationChunk(
                message=AIMessageChunk(
                    content=text or "",
                    tool_call_chunks=tool_chunks,
                )
            )

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: list[str] | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> ChatResult:
        _ = run_manager
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return asyncio.run(self._agenerate(messages, stop=stop, **kwargs))
        raise RuntimeError("OpenAICompatChatModel only supports async execution inside a running event loop.")

    def _stream(
        self,
        messages: list[BaseMessage],
        stop: list[str] | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ):
        _ = messages, stop, run_manager, kwargs
        raise RuntimeError("OpenAICompatChatModel only supports async streaming.")


def create_initial_resume_state(
    *,
    resume_data: ResumeData | dict[str, Any] | None = None,
    target_jd: str | None = None,
    messages: Sequence[BaseMessage] | None = None,
) -> ResumeAgentState:
    """Compatibility wrapper exported by this module."""

    return _create_initial_resume_state(
        messages=messages,
        resume_data=resume_data,
        target_jd=target_jd or "",
    )


def build_resume_editor_graph(
    *,
    llm_client: Any,
    model_name: str,
    temperature: float = 0.2,
    max_tokens: int = 900,
    tools: Sequence[BaseTool] | None = None,
):
    """Build the resume editing LangGraph with chat mode and tool mode."""

    if llm_client is None:
        raise ValueError("llm_client is required.")
    if not str(model_name or "").strip():
        raise ValueError("model_name is required.")

    bound_tools = list(tools or RESUME_EDITOR_TOOLS)
    llm = OpenAICompatChatModel(
        client=llm_client,
        model_name=str(model_name).strip(),
        temperature=temperature,
        max_tokens=max_tokens,
    )
    llm_with_tools = llm.bind_tools(bound_tools, tool_choice="auto")

    agent_node = (
        RunnableLambda(_build_agent_messages)
        | llm_with_tools
        | RunnableLambda(_wrap_agent_response)
    )

    graph = StateGraph(ResumeAgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(bound_tools))
    graph.add_node("merge_tool_updates", _merge_tool_updates)
    graph.add_edge(START, "agent")
    graph.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "__end__": END,
        },
    )
    graph.add_edge("tools", "merge_tool_updates")
    graph.add_edge("merge_tool_updates", "agent")
    return graph.compile()


__all__ = [
    "OpenAICompatChatModel",
    "RESUME_EDITOR_SYSTEM_PROMPT",
    "RESUME_EDITOR_TOOLS",
    "build_resume_editor_graph",
    "build_resume_editor_system_prompt",
    "create_initial_resume_state",
    "should_continue",
]
