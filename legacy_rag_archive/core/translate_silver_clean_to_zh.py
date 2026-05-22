from __future__ import annotations

import argparse
import json
import os
import re
import time
from pathlib import Path
from typing import Any, Dict, List

from openai import OpenAI


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SILVER_DIR = PROJECT_ROOT / "RAG" / "data" / "silver_clean"
EN_WORD_RE = re.compile(r"[A-Za-z]+")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def load_simple_env(env_path: Path) -> None:
    """加载仓库根目录 .env，避免脚本依赖额外的 dotenv 包。"""
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def build_client() -> tuple[OpenAI, str]:
    """优先使用 OpenAI 兼容配置；若未配置则回退到 SF 环境变量。"""
    api_key = os.getenv("OPENAI_API_KEY", "").strip() or os.getenv("SF_API_KEY", "").strip()
    base_url = os.getenv("OPENAI_BASE_URL", "").strip() or os.getenv("SF_API_BASE", "").strip() or "https://api.openai.com/v1"
    model = os.getenv("OPENAI_MODEL_NAME", "").strip() or os.getenv("SF_LLM_MODEL", "").strip()

    if not api_key:
        raise RuntimeError("未找到 OPENAI_API_KEY 或 SF_API_KEY。")
    if not model:
        raise RuntimeError("未找到 OPENAI_MODEL_NAME 或 SF_LLM_MODEL。")

    return OpenAI(api_key=api_key, base_url=base_url, timeout=120.0), model


def needs_translation(text: str, field: str) -> bool:
    """
    判断文本是否“明显以英文为主”。

    设计原则：
    1. 只翻译英文主体内容。
    2. 像“什么是 Python”“CSS 盒子模型”这类已经是中文的问题，不纳入翻译。
    """
    content = str(text or "").strip()
    if not content:
        return False

    english_words = len(EN_WORD_RE.findall(content))
    cjk_chars = len(CJK_RE.findall(content))

    if field == "question":
        return english_words >= 4 and cjk_chars <= 6
    return english_words >= 20 and cjk_chars <= 12


def extract_json_object(raw_text: str) -> Dict[str, Any]:
    """从模型回复中提取 JSON 对象。"""
    content = raw_text.strip()
    if content.startswith("```"):
        content = re.sub(r"^```(?:json)?\s*", "", content)
        content = re.sub(r"\s*```$", "", content)

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        start = content.find("{")
        end = content.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise
        return json.loads(content[start : end + 1])


def translate_batch(client: OpenAI, model: str, batch: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    """
    调用大模型翻译一批条目。

    返回格式：
    [
      {"id": 1, "question": "...", "standard_answer": "..."},
      ...
    ]
    """
    system_prompt = (
        "你是一名资深中文技术编辑。"
        "请把输入中的英文技术面试问题和答案翻译为自然、准确、专业的中文。"
        "必须遵守以下规则："
        "1. 只做翻译，不补充新知识，不删减事实；"
        "2. 保留代码块、命令、类名、函数名、API 名称、协议名、缩写和技术专有名词；"
        "3. 必要时可以采用“中文解释 + 英文术语保留”的方式，例如 Prefix LM、Causal LM、MySQL；"
        "4. 返回严格 JSON 对象，格式为 {\"items\": [...]}，不要输出任何额外说明。"
    )
    user_prompt = (
        "请翻译下面这些题库条目中需要翻译的字段，并按原 id 原样返回。"
        "如果某个字段本身已经是中文，就原样返回。\n\n"
        f"{json.dumps({'items': batch}, ensure_ascii=False)}"
    )

    response = client.chat.completions.create(
        model=model,
        temperature=0.1,
        max_tokens=4000,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    raw_content = response.choices[0].message.content or ""
    payload = extract_json_object(raw_content)
    items = payload.get("items")
    if not isinstance(items, list):
        raise ValueError("模型返回的 JSON 中缺少 items 列表。")
    return items


def translate_file(client: OpenAI, model: str, file_path: Path, batch_size: int = 4) -> tuple[int, int]:
    """
    翻译单个 JSON 文件中明显为英文的 question / standard_answer。

    返回：
    - touched_items: 实际翻译的条目数
    - updated_fields: 实际更新的字段数
    """
    data = json.loads(file_path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError(f"{file_path} 顶层结构不是列表。")

    translation_targets: List[Dict[str, Any]] = []
    for idx, item in enumerate(data):
        if not isinstance(item, dict):
            continue
        question = str(item.get("question", ""))
        answer = str(item.get("standard_answer", "") or item.get("answer", ""))
        q_need = needs_translation(question, "question")
        a_need = needs_translation(answer, "answer")
        if not q_need and not a_need:
            continue
        translation_targets.append(
            {
                "id": idx,
                "question": question if q_need else question,
                "standard_answer": answer if a_need else answer,
            }
        )

    if not translation_targets:
        return 0, 0

    updated_fields = 0
    for start in range(0, len(translation_targets), batch_size):
        batch = translation_targets[start : start + batch_size]
        translated_items = translate_batch(client, model, batch)
        translated_by_id = {int(item["id"]): item for item in translated_items if "id" in item}

        for target in batch:
            item_id = int(target["id"])
            translated = translated_by_id.get(item_id)
            if not translated:
                continue

            original_item = data[item_id]
            original_question = str(original_item.get("question", ""))
            original_answer = str(original_item.get("standard_answer", "") or original_item.get("answer", ""))

            if needs_translation(original_question, "question"):
                new_question = str(translated.get("question", "")).strip()
                if new_question and new_question != original_question:
                    original_item["question"] = new_question
                    updated_fields += 1

            if needs_translation(original_answer, "answer"):
                new_answer = str(translated.get("standard_answer", "")).strip()
                if new_answer and new_answer != original_answer:
                    original_item["standard_answer"] = new_answer
                    updated_fields += 1

        file_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[{file_path.name}] translated {min(start + batch_size, len(translation_targets))}/{len(translation_targets)}")
        time.sleep(0.6)

    return len(translation_targets), updated_fields


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="将 silver_clean 题库中明显为英文的题目和答案翻译成中文。")
    parser.add_argument(
        "--files",
        nargs="*",
        help="要处理的 JSON 文件名；不传则默认处理 silver_clean 下全部 JSON。",
    )
    parser.add_argument("--batch-size", type=int, default=4, help="每批提交给模型的条目数，默认 4。")
    return parser.parse_args()


def main() -> None:
    load_simple_env(PROJECT_ROOT / ".env")
    args = parse_args()
    client, model = build_client()

    if args.files:
        target_files = [DEFAULT_SILVER_DIR / name for name in args.files]
    else:
        target_files = sorted(DEFAULT_SILVER_DIR.glob("*.json"))

    for file_path in target_files:
        if not file_path.exists():
            print(f"[SKIP] {file_path.name} 不存在。")
            continue
        touched_items, updated_fields = translate_file(
            client=client,
            model=model,
            file_path=file_path,
            batch_size=max(1, int(args.batch_size)),
        )
        print(f"[DONE] {file_path.name}: items={touched_items}, updated_fields={updated_fields}")


if __name__ == "__main__":
    main()
