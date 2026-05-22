from __future__ import annotations

import json
import random
from copy import deepcopy
from enum import Enum
from pathlib import Path
from typing import Any, Dict


class ActionType(str, Enum):
    """面试官可触发的三种跳转动作。"""

    DEEP_DIVE = "DEEP_DIVE"
    PREREQUISITE = "PREREQUISITE"
    LATERAL_MOVE = "LATERAL_MOVE"


class SkillGraphManager:
    """
    轻量级内存认知图谱管理器。

    设计目标：
    1. 用 JSON 代替 Neo4j，作为 GraphRAG 的保底方案。
    2. 将整张技能图一次性加载进内存，面试过程中只做 O(1) 节点查询。
    3. 根据答题质量触发“深挖 / 回退 / 平移”三类路径跳转。
    """

    ACTION_TO_RELATION = {
        ActionType.DEEP_DIVE.value: "deep_dive",
        ActionType.PREREQUISITE.value: "prerequisite",
        ActionType.LATERAL_MOVE.value: "lateral_move",
    }

    REQUIRED_NODE_FIELDS = {
        "node_id",
        "concept_name",
        "difficulty",
        "standard_summary",
        "relations",
    }

    REQUIRED_RELATION_FIELDS = {
        "prerequisite",
        "deep_dive",
        "lateral_move",
    }

    def __init__(self, json_path: str | Path) -> None:
        """
        加载技能图谱 JSON，并完成基础结构校验。

        参数:
            json_path: 图谱文件路径。
        """
        self.json_path = Path(json_path).resolve()
        self.graph_name = ""
        self.topic = ""
        self.nodes: Dict[str, Dict[str, Any]] = {}
        self._load_graph()

    def _load_graph(self) -> None:
        """读取 JSON，解析节点，并验证边关系是否合法。"""
        if not self.json_path.exists():
            raise FileNotFoundError(f"图谱文件不存在: {self.json_path}")

        try:
            with self.json_path.open("r", encoding="utf-8") as file:
                payload = json.load(file)
        except json.JSONDecodeError as exc:
            raise ValueError(f"图谱 JSON 格式非法: {self.json_path}") from exc

        nodes = self._extract_nodes(payload)
        self.graph_name = str(payload.get("graph_name", "")).strip() if isinstance(payload, dict) else ""
        self.topic = str(payload.get("topic", "")).strip() if isinstance(payload, dict) else ""

        for node in nodes:
            self._validate_node_schema(node)
            node_id = str(node["node_id"]).strip()
            if node_id in self.nodes:
                raise ValueError(f"检测到重复 node_id: {node_id}")
            self.nodes[node_id] = node

        self._validate_relations()

    def _extract_nodes(self, payload: Any) -> list[Dict[str, Any]]:
        """兼容两种图谱格式：顶层 list，或顶层 dict + nodes。"""
        if isinstance(payload, list):
            nodes = payload
        elif isinstance(payload, dict) and isinstance(payload.get("nodes"), list):
            nodes = payload["nodes"]
        else:
            raise ValueError("图谱 JSON 必须是节点列表，或包含 nodes 列表的对象。")

        normalized_nodes = [node for node in nodes if isinstance(node, dict)]
        if not normalized_nodes:
            raise ValueError("图谱中没有可用节点。")
        return normalized_nodes

    def _validate_node_schema(self, node: Dict[str, Any]) -> None:
        """校验单个节点的字段完整性和基本类型。"""
        missing_fields = self.REQUIRED_NODE_FIELDS - set(node.keys())
        if missing_fields:
            raise ValueError(f"节点缺少必要字段: {sorted(missing_fields)}")

        node_id = str(node["node_id"]).strip()
        concept_name = str(node["concept_name"]).strip()
        standard_summary = str(node["standard_summary"]).strip()

        if not node_id:
            raise ValueError("节点 node_id 不能为空。")
        if not concept_name:
            raise ValueError(f"节点 {node_id} 的 concept_name 不能为空。")
        if not standard_summary:
            raise ValueError(f"节点 {node_id} 的 standard_summary 不能为空。")

        difficulty = node["difficulty"]
        if not isinstance(difficulty, int) or not 1 <= difficulty <= 5:
            raise ValueError(f"节点 {node_id} 的 difficulty 必须是 1 到 5 的整数。")

        relations = node["relations"]
        if not isinstance(relations, dict):
            raise ValueError(f"节点 {node_id} 的 relations 必须是字典。")

        missing_relation_fields = self.REQUIRED_RELATION_FIELDS - set(relations.keys())
        if missing_relation_fields:
            raise ValueError(f"节点 {node_id} 缺少关系字段: {sorted(missing_relation_fields)}")

        for relation_name in self.REQUIRED_RELATION_FIELDS:
            relation_value = relations.get(relation_name)
            if not isinstance(relation_value, list):
                raise ValueError(f"节点 {node_id} 的 relations.{relation_name} 必须是列表。")

            for related_node_id in relation_value:
                if not str(related_node_id).strip():
                    raise ValueError(f"节点 {node_id} 的 relations.{relation_name} 里存在空 node_id。")

    def _validate_relations(self) -> None:
        """校验所有边指向的目标节点在图中真实存在。"""
        for node_id, node in self.nodes.items():
            relations = node["relations"]
            for relation_name in self.REQUIRED_RELATION_FIELDS:
                for related_node_id in relations.get(relation_name, []):
                    if related_node_id not in self.nodes:
                        raise ValueError(
                            f"节点 {node_id} 的 relations.{relation_name} 指向了不存在的节点: {related_node_id}"
                        )

    def get_node_info(self, node_id: str) -> Dict[str, Any] | None:
        """
        返回指定节点的详细信息。

        返回副本而不是原始引用，避免外部代码误改内存图谱。
        """
        node = self.nodes.get(str(node_id).strip())
        return deepcopy(node) if node else None

    def get_next_node(self, current_node_id: str, action_type: str | ActionType) -> str | None:
        """
        根据动作类型，从当前节点的对应关系中随机选出下一个节点。

        规则:
        1. 优先从当前动作对应的关系列表中挑选。
        2. 如果目标列表为空，则自动退化为 lateral_move。
        3. 如果 lateral_move 也为空，则兜底扫描当前节点所有出边。
        4. 如果整个节点没有任何出边，则返回 None。
        """
        node = self.nodes.get(str(current_node_id).strip())
        if node is None:
            raise KeyError(f"当前节点不存在: {current_node_id}")

        normalized_action = self._normalize_action(action_type)
        relation_key = self.ACTION_TO_RELATION[normalized_action]

        candidate_ids = self._clean_candidates(node["relations"].get(relation_key, []), exclude=node["node_id"])
        if not candidate_ids and relation_key != "lateral_move":
            candidate_ids = self._clean_candidates(node["relations"].get("lateral_move", []), exclude=node["node_id"])

        if not candidate_ids:
            fallback_pool: list[str] = []
            for fallback_relation in self.REQUIRED_RELATION_FIELDS:
                fallback_pool.extend(node["relations"].get(fallback_relation, []))
            candidate_ids = self._clean_candidates(fallback_pool, exclude=node["node_id"])

        if not candidate_ids:
            return None

        return random.choice(candidate_ids)

    def _normalize_action(self, action_type: str | ActionType) -> str:
        """兼容字符串和枚举值输入，并统一校验动作是否合法。"""
        if isinstance(action_type, ActionType):
            action_value = action_type.value
        else:
            action_value = str(action_type).strip().upper()

        if action_value not in self.ACTION_TO_RELATION:
            valid_actions = ", ".join(self.ACTION_TO_RELATION.keys())
            raise ValueError(f"不支持的 action_type: {action_type}，可选值为: {valid_actions}")
        return action_value

    @staticmethod
    def _clean_candidates(candidate_ids: list[Any], exclude: str) -> list[str]:
        """清洗候选节点列表，去重并移除空值与自身节点。"""
        results: list[str] = []
        seen = set()

        for candidate in candidate_ids:
            candidate_text = str(candidate).strip()
            if not candidate_text or candidate_text == exclude or candidate_text in seen:
                continue
            seen.add(candidate_text)
            results.append(candidate_text)

        return results


def _default_graph_path() -> Path:
    """返回仓库内置的示例图谱路径，便于脚本单独运行调试。"""
    project_root = Path(__file__).resolve().parents[2]
    return project_root / "interview_system" / "knowledge_base" / "retrieval_index" / "mock_skill_tree.json"


def _print_node(prefix: str, node: Dict[str, Any]) -> None:
    """统一打印节点信息，方便本地观察跳转过程。"""
    print("=" * 72)
    print(prefix)
    print(f"node_id        : {node['node_id']}")
    print(f"concept_name   : {node['concept_name']}")
    print(f"difficulty     : {node['difficulty']}")
    print(f"standard_answer: {node['standard_summary']}")


if __name__ == "__main__":
    """
    简单测试流：
    1. 从 Redis 基础题起步。
    2. 模拟“回答好 -> 深挖”、“回答弱 -> 回退”、“话题耗尽 -> 平移”。
    3. 打印每次跳转后的节点信息。
    """
    random.seed(42)

    graph_path = _default_graph_path()
    manager = SkillGraphManager(graph_path)

    current_node_id = "redis_basic_data_types"
    current_node = manager.get_node_info(current_node_id)
    if current_node is None:
        raise RuntimeError(f"测试起点不存在: {current_node_id}")

    print(f"已加载图谱: {manager.graph_name or 'mock_skill_tree'}")
    print(f"主题: {manager.topic or '未命名主题'}")
    _print_node("起始节点", current_node)

    action_scenarios = [
        (ActionType.DEEP_DIVE, "候选人回答比较扎实，开始往下深挖。"),
        (ActionType.DEEP_DIVE, "候选人继续答得不错，进一步施压。"),
        (ActionType.PREREQUISITE, "候选人开始答虚了，回退到前置知识确认基础。"),
        (ActionType.LATERAL_MOVE, "当前话题接近问尽，切到平级知识点继续面。"),
        (ActionType.DEEP_DIVE, "在新话题上再次追问更难的问题。"),
    ]

    for round_index, (action, narration) in enumerate(action_scenarios, start=1):
        print("\n" + "-" * 72)
        print(f"第 {round_index} 轮动作: {action.value}")
        print(f"场景说明: {narration}")

        next_node_id = manager.get_next_node(current_node_id, action)
        if next_node_id is None:
            print("当前节点没有可跳转的后继节点，模拟结束。")
            break

        next_node = manager.get_node_info(next_node_id)
        if next_node is None:
            raise RuntimeError(f"跳转目标不存在: {next_node_id}")

        _print_node("跳转结果", next_node)
        current_node_id = next_node_id
