from __future__ import annotations

from copy import deepcopy
from typing import Any, Annotated

from langchain_core.tools import BaseTool, tool
from langgraph.prebuilt import InjectedState

from backend.langgraph.resume_state import ResumeAgentState, ensure_resume_data


def deep_merge(dict1: dict[str, Any], dict2: dict[str, Any]) -> dict[str, Any]:
    """递归深度合并两个字典，dict2 的值会覆盖 dict1。"""

    result = deepcopy(dict1)
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = deepcopy(value)
    return result


@tool
def update_resume_content(
    updates: dict[str, Any],
    state: Annotated[ResumeAgentState, InjectedState],
) -> dict[str, dict[str, Any]]:
    """万能简历内容更新工具。

    当用户要求【增加、修改、重写或删除】简历中的任何内容时，例如个人总结、
    某段工作经历、项目经历、技能、教育信息等，请调用此工具，而不是只在对话中
    给出口头建议。

    Args:
        updates: 局部 JSON 补丁。结构必须与现有简历数据完全对齐。
            你只需要传入发生变化的模块。
            例如：
            - 修改个人总结：``{"personal_info": {"summary": "新总结"}}``
            - 修改技能列表：``{"skills": ["Python", "SQL", "A/B Testing"]}``
            - 重写一段工作经历：``{"work_experiences": [...更新后的完整列表...]}``
        state: 隐藏参数，注入当前 LangGraph 全局状态。工具会从这里读取
            ``resume_data``，并在后台完成深度合并。

    Returns:
        dict: 返回 ``{"resume_data": updated_resume}``，供图状态直接覆盖。
    """

    current_resume = ensure_resume_data(state.get("resume_data"))
    updated_resume = deep_merge(current_resume, updates if isinstance(updates, dict) else {})
    return {"resume_data": updated_resume}


RESUME_EDITOR_TOOLS: list[BaseTool] = [update_resume_content]


__all__ = [
    "RESUME_EDITOR_TOOLS",
    "deep_merge",
    "update_resume_content",
]
