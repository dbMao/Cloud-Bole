from __future__ import annotations

"""
灏嗘湰鍦扮粨鏋勫寲闈㈣瘯棰樺簱鍚戦噺鍖栧苟鍐欏叆鏈湴 ChromaDB銆?
璁捐鐩爣锛?1. 鏀寔 Java / 缃戠粶瀹夊叏 涓ゅ棰樺簱鍒嗗埆鍐欏叆涓や釜 Collection銆?2. 浣跨敤鍏煎 OpenAI 鍗忚鐨?Embedding API锛岃€屼笉鏄?Chroma 榛樿鏈湴妯″瀷銆?3. 閫氳繃绋冲畾鍝堝笇 ID + collection.upsert() 淇濊瘉閲嶅鎵ц涓嶄細閲嶅鎻掑叆銆?4. 瀵瑰ぇ鎵归噺鏁版嵁鍋氬垎鎵瑰鐞嗭紝骞跺湪 Embedding 璋冪敤澶辫触鏃惰嚜鍔ㄩ噸璇?鎷嗘壒銆?5. 榛樿鍏煎涓ゅ杈撳叆鐩綍锛?   - 浣犺姹傜殑 ./clean_data/*.json
   - 褰撳墠浠撳簱閲岀殑 ./RAG/data/silver_clean/*.json
6. 鎵€鏈夊ぇ妯″瀷閰嶇疆缁熶竴浠庨」鐩牴鐩綍 `.env` 鎴栫郴缁熺幆澧冨彉閲忚鍙栵紝
   鑴氭湰鏈韩涓嶄繚瀛樼湡瀹炵殑 API Key / 妯″瀷鍚嶃€?
瀹夎渚濊禆绀轰緥锛?    pip install chromadb openai python-dotenv tqdm

杩愯绀轰緥锛?    python vector_ingestion.py
    python vector_ingestion.py --reset
"""

import argparse
import hashlib
import json
import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, List

import chromadb
from openai import OpenAI
from openai import APIStatusError
from dotenv import load_dotenv
from tqdm import tqdm

from RAG.core.chroma_telemetry import build_chroma_settings


SCRIPT_DIR = Path(__file__).resolve().parent
RAG_DIR = SCRIPT_DIR.parent
PROJECT_ROOT = RAG_DIR.parent
load_dotenv(PROJECT_ROOT / ".env", override=True)


def _first_non_empty_env(*names: str, default: str = "") -> str:
    """鎸夐『搴忚鍙栫幆澧冨彉閲忥紝杩斿洖绗竴涓潪绌哄€笺€?""
    for name in names:
        value = os.getenv(name, "").strip()
        if value:
            return value
    return default


def _normalize_openai_base_url(base_url: str) -> str:
    """
    瑙勮寖鍖?OpenAI 鍏煎 base_url銆?
    寰堝缃戝叧鏂囨。閲屼細鎶婂畬鏁磋祫婧愯矾寰勫啓鎴愶細
    - .../api/v3/embedding
    - .../api/v3/embeddings

    浣?openai Python SDK 鍦ㄨ皟鐢?`client.embeddings.create(...)` 鏃讹紝浼氳嚜琛岃ˉ璧勬簮璺緞銆?    濡傛灉杩欓噷浼犲叆鐨勪笉鏄牴璺緞锛岃€屾槸宸茬粡甯︿簡 embedding 璧勬簮娈碉紝鏈€缁堣姹傚緢瀹规槗鎷兼垚閿欒鍦板潃骞惰Е鍙?404銆?    """
    normalized = base_url.strip().rstrip("/")
    for suffix in ("/embedding", "/embeddings"):
        if normalized.endswith(suffix):
            normalized = normalized[: -len(suffix)]
            break
    return normalized


# ------------------------------------------------------------------------------
# Embedding API 閰嶇疆
# ------------------------------------------------------------------------------
# 璇存槑锛?# - BASE_URL: 鍏煎 OpenAI 鏍煎紡鐨?Embedding 鏈嶅姟鍦板潃
# - API_KEY: 璁块棶瀵嗛挜
# - EMBEDDING_MODEL_NAME: Embedding 妯″瀷鍚嶇О
#
# 閲嶈锛?# - 杩欓噷鍙畾涔夆€滆鍙栬鍒欌€濓紝涓嶅湪鑴氭湰閲岀‖缂栫爜鐪熷疄閰嶇疆鍊笺€?# - 鎺ㄨ崘鍦ㄩ」鐩牴鐩綍 `.env` 涓樉寮忛厤缃細
#   EMBEDDING_BASE_URL / EMBEDDING_API_KEY / EMBEDDING_MODEL_NAME
# - 涓轰簡鍏煎褰撳墠椤圭洰锛屼篃浼氳嚜鍔ㄥ洖閫€鍒?SF_API_BASE / SF_API_KEY銆?# ------------------------------------------------------------------------------
DEFAULT_EMBEDDING_BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"

BASE_URL = _first_non_empty_env(
    "EMBEDDING_BASE_URL",
    "BASE_URL",
    "SF_API_BASE",
    default=DEFAULT_EMBEDDING_BASE_URL,
)
BASE_URL = _normalize_openai_base_url(BASE_URL)
API_KEY = _first_non_empty_env(
    "EMBEDDING_API_KEY",
    "API_KEY",
    "OPENAI_API_KEY",
    "SF_API_KEY",
)
EMBEDDING_MODEL_NAME = _first_non_empty_env(
    "EMBEDDING_MODEL_NAME",
    "SF_EMBEDDING_MODEL",
    "ARK_EMBEDDING_MODEL",
)


# ------------------------------------------------------------------------------
# ChromaDB 鎸佷箙鍖栫洰褰曚笌鎵瑰鐞嗗弬鏁?# ------------------------------------------------------------------------------
PERSIST_DIR_NAME = "chroma_db_storage"
DEFAULT_UPSERT_BATCH_SIZE = 100
DEFAULT_EMBED_BATCH_SIZE = 100
MAX_EMBED_RETRIES = 3
RETRY_BACKOFF_SECONDS = 1.5


DEFAULT_PERSIST_PATH = PROJECT_ROOT / "RAG" / "data" / "gold_chroma_db" / PERSIST_DIR_NAME
DEFAULT_SILVER_DIR = RAG_DIR / "data" / "silver_clean"


@dataclass(frozen=True)
class DatasetConfig:
    """鎻忚堪涓€濂楅搴撶殑杈撳叆鏉ユ簮涓庣洰鏍?Collection銆?""

    name: str
    collection_name: str
    path_candidates: tuple[Path, ...]


LEGACY_DATASET_CANDIDATES: dict[str, tuple[Path, ...]] = {
    "java": (
        RAG_DIR / "data" / "silver_clean" / "java_qa_database.json",
        PROJECT_ROOT / "clean_data" / "java_qa.json",
        SCRIPT_DIR / "clean_data" / "java_qa.json",
    ),
    "cybersec": (
        RAG_DIR / "data" / "silver_clean" / "cybersec_qa_database.json",
        PROJECT_ROOT / "clean_data" / "cybersec_qa.json",
        SCRIPT_DIR / "clean_data" / "cybersec_qa.json",
    ),
}

LEGACY_COLLECTION_NAMES: dict[str, str] = {
    "java": "java_interviews",
    "cybersec": "cybersec_interviews",
}

DATASET_LABELS: dict[str, str] = {
    "java": "Java 闈㈣瘯棰樺簱",
    "cybersec": "缃戠粶瀹夊叏闈㈣瘯棰樺簱",
    "frontend": "鍓嶇闈㈣瘯棰樺簱",
    "database": "鏁版嵁搴撻潰璇曢搴?,
    "devops": "DevOps 闈㈣瘯棰樺簱",
    "llm_algorithm": "澶фā鍨嬬畻娉曢潰璇曢搴?,
    "python": "Python 闈㈣瘯棰樺簱",
}


def _dataset_slug_from_filename(file_name: str) -> str:
    stem = Path(file_name).stem.strip()
    for suffix in ("_qa_database", "_database"):
        if stem.endswith(suffix):
            return stem[: -len(suffix)]
    return stem


def _dataset_label(dataset_slug: str) -> str:
    return DATASET_LABELS.get(dataset_slug, f"{dataset_slug.replace('_', ' ').title()} 闈㈣瘯棰樺簱")


def _dataset_collection_name(dataset_slug: str) -> str:
    return LEGACY_COLLECTION_NAMES.get(dataset_slug, f"{dataset_slug}_interviews")


def discover_datasets(
    silver_dir: Path,
    selected_files: list[str] | None = None,
) -> tuple[DatasetConfig, ...]:
    """
    鑷姩鎵弿 silver_clean 鐩綍涓嬬殑 JSON 棰樺簱锛屽苟涓烘瘡涓枃浠剁敓鎴愪竴涓?collection銆?    Java / cybersec 淇濇寔鍘嗗彶 collection 鍚嶇О涓嶅彉锛岄伩鍏嶅奖鍝嶅凡鏈夋绱㈤摼璺€?    """
    if not silver_dir.exists():
        raise FileNotFoundError(f"silver_clean 鐩綍涓嶅瓨鍦細{silver_dir}")

    silver_files = sorted(path for path in silver_dir.glob("*.json") if path.is_file())
    selected_names = {Path(name).name for name in (selected_files or [])}
    available_names = {path.name for path in silver_files}

    if selected_names:
        missing_names = sorted(selected_names - available_names)
        if missing_names:
            raise FileNotFoundError(
                "浠ヤ笅鎸囧畾 JSON 涓嶅湪 silver_clean 鐩綍涓細\n"
                + "\n".join(f"  - {name}" for name in missing_names)
            )

    datasets: list[DatasetConfig] = []
    for path in silver_files:
        if selected_names and path.name not in selected_names:
            continue

        dataset_slug = _dataset_slug_from_filename(path.name)
        path_candidates = [path]
        for legacy_path in LEGACY_DATASET_CANDIDATES.get(dataset_slug, ()):
            if legacy_path not in path_candidates:
                path_candidates.append(legacy_path)

        datasets.append(
            DatasetConfig(
                name=_dataset_label(dataset_slug),
                collection_name=_dataset_collection_name(dataset_slug),
                path_candidates=tuple(path_candidates),
            )
        )

    return tuple(datasets)


class OpenAICompatibleEmbedder:
    """
    涓€涓交閲忕殑 Embedding 灏佽鍣ㄣ€?
    杩欓噷娌℃湁寮轰緷璧?Chroma 鐨?EmbeddingFunction 鎺ュ彛锛岃€屾槸鎵嬪姩鐢熸垚 embeddings 鍚?    浼犵粰 collection.upsert()銆傝繖鏍峰仛鐨勫ソ澶勬槸锛?    1. 閬垮厤涓嶅悓 Chroma 鐗堟湰鎺ュ彛宸紓瀵艰嚧鐨勫吋瀹归棶棰樸€?    2. 鏇村鏄撳疄鐜伴噸璇曘€佹媶鎵广€侀檺娴佸拰寮傚父鎭㈠銆?    """

    def __init__(
        self,
        base_url: str,
        api_key: str,
        model_name: str,
        max_retries: int = MAX_EMBED_RETRIES,
        retry_backoff_seconds: float = RETRY_BACKOFF_SECONDS,
    ) -> None:
        self.base_url = base_url.strip()
        self.api_key = api_key.strip()
        self.model_name = model_name.strip()
        self.max_retries = max(1, int(max_retries))
        self.retry_backoff_seconds = max(0.5, float(retry_backoff_seconds))

        if not self.api_key:
            raise ValueError(
                "鏈娴嬪埌鏈夋晥鐨?Embedding API Key銆?
                " 璇烽厤缃?EMBEDDING_API_KEY锛屾垨鍏煎浣跨敤 API_KEY / OPENAI_API_KEY / SF_API_KEY銆?
            )
        if not self.model_name:
            raise ValueError(
                "鏈娴嬪埌鏈夋晥鐨?Embedding 妯″瀷鍚嶇О銆?
                " 璇峰湪 .env 涓厤缃?EMBEDDING_MODEL_NAME锛?
                " 鎴栦娇鐢?SF_EMBEDDING_MODEL / ARK_EMBEDDING_MODEL銆?
                " 娉ㄦ剰锛歋F_LLM_MODEL 鏄亰澶╂ā鍨嬮厤缃紝涓嶈兘鐩存帴褰?Embedding 妯″瀷浣跨敤銆?
            )

        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
        )

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        鎵归噺鐢熸垚鍚戦噺銆?
        鐗瑰埆澶勭悊锛?        - 濡傛灉涓€鏁翠釜鎵规澶辫触锛屽厛鍋氭湁闄愰噸璇曘€?        - 濡傛灉浠嶇劧澶辫触涓旀壒娆￠噷鏈夊鏉℃枃鏈紝鍒欒嚜鍔ㄦ媶鎴愪袱鍗婄户缁皾璇曘€?        - 杩欐牱鍙互鍏奸【鍚炲悙涓庨瞾妫掓€э紝甯歌浜庣涓夋柟缃戝叧瀵硅姹備綋澶у皬鏈夐檺鍒剁殑鍦烘櫙銆?        """
        cleaned_texts = [self._normalize_text(text) for text in texts]
        if not cleaned_texts:
            return []

        try:
            return self._embed_batch_with_retry(cleaned_texts)
        except Exception:
            if len(cleaned_texts) == 1:
                raise

            midpoint = len(cleaned_texts) // 2
            left = self.embed_texts(cleaned_texts[:midpoint])
            right = self.embed_texts(cleaned_texts[midpoint:])
            return left + right

    def _embed_batch_with_retry(self, texts: List[str]) -> List[List[float]]:
        last_error: Exception | None = None

        for attempt in range(1, self.max_retries + 1):
            try:
                response = self.client.embeddings.create(
                    model=self.model_name,
                    input=texts,
                )
                # 涓€浜涘吋瀹圭綉鍏充細杩斿洖鏃犲簭 data锛岃繖閲屾寜 index 鎺掑簭鍚庡啀鍙?embedding銆?                data = sorted(response.data, key=lambda item: item.index)
                embeddings = [item.embedding for item in data]

                if len(embeddings) != len(texts):
                    raise RuntimeError(
                        f"Embedding 杩斿洖鏁伴噺寮傚父锛氭湡鏈?{len(texts)} 鏉★紝瀹為檯 {len(embeddings)} 鏉°€?
                    )
                return embeddings
            except Exception as exc:  # noqa: BLE001 - 杩欓噷闇€瑕佸厹浣忕涓夋柟缃戝叧鐨勫悇绉嶅紓甯?                last_error = exc
                status_code = getattr(exc, "status_code", None)
                if isinstance(exc, APIStatusError) and status_code in {400, 401, 403, 404, 422}:
                    detail_text = str(exc)

                    if status_code == 404 and (
                        "InvalidEndpointOrModel.NotFound" in detail_text
                        or "does not exist or you do not have access" in detail_text
                    ):
                        raise RuntimeError(
                            "Embedding 妯″瀷鎴栨帴鍏ョ偣涓嶅瓨鍦紝鎴栬€呭綋鍓嶈处鍙锋棤鏉冭闂€?
                            " 瀵圭伀灞辨柟鑸?Ark 鏉ヨ锛岃繖閫氬父璇存槑涓嶈兘鐩存帴浣跨敤鍏叡妯″瀷鍒悕锛?
                            " 鑰屾槸闇€瑕佸湪鎺у埗鍙板垱寤?纭涓€涓彲鐢ㄧ殑 Embedding 鎺ㄧ悊鎺ュ叆鐐癸紝"
                            " 鐒跺悗鎶?.env 閲岀殑 EMBEDDING_MODEL_NAME 鏀规垚瀵瑰簲鐨?Endpoint ID锛堜緥濡?ep-xxxxxx锛夈€?
                            f" status_code={status_code}, detail={exc}"
                        ) from exc

                    if status_code == 400 and (
                        "InvalidParameter" in detail_text
                        or "does not support this api" in detail_text
                    ):
                        if "embedding-vision" in detail_text.lower():
                            raise RuntimeError(
                                "褰撳墠鎺ュ叆鐐圭粦瀹氱殑鏄?embedding-vision 瑙嗚/澶氭ā鎬佸悜閲忔ā鍨嬶紝"
                                "鑰屾湰鑴氭湰璧扮殑鏄爣鍑嗘枃鏈?embeddings 鎺ュ彛锛岃緭鍏ヤ篃鏄函鏂囨湰棰樺簱銆?
                                " 杩欎袱鑰呭湪鐏北鏂硅垷閲屼笉鏄悓涓€鏉¤皟鐢ㄩ摼锛屾墍浠ヤ細琚湇鍔＄鐩存帴鎷掔粷銆?
                                " 澶勭悊鏂瑰紡鏄敼鐢ㄦ枃鏈悜閲忓寲妯″瀷瀵瑰簲鐨勬帴鍏ョ偣"
                                "锛堜緥濡傛枃鏈?Embedding Endpoint ID / doubao-embedding-large 绫绘ā鍨嬶級锛?
                                " 鑰屼笉鏄户缁敤 embedding-vision 鐨?ep銆?
                                f" status_code={status_code}, detail={exc}"
                            ) from exc

                        raise RuntimeError(
                            "Embedding 妯″瀷鍙傛暟鏃犳晥锛屾垨鑰呰妯″瀷涓嶆敮鎸?embeddings 鎺ュ彛銆?
                            " 璇风‘璁?.env 涓殑 EMBEDDING_MODEL_NAME 鎸囧悜鐨勬槸鏂囨湰鍚戦噺鍖栨ā鍨?
                            " 鎴栧搴旂殑 Embedding Endpoint ID锛岃€屼笉鏄亰澶?瑙嗚妯″瀷銆?
                            f" status_code={status_code}, detail={exc}"
                        ) from exc

                    raise RuntimeError(
                        "Embedding 璇锋眰琚湇鍔＄鐩存帴鎷掔粷锛岄€氬父涓嶆槸閲嶈瘯鑳借В鍐崇殑闂銆?
                        f" status_code={status_code}, detail={exc}"
                    ) from exc
                if attempt >= self.max_retries:
                    break

                sleep_seconds = self.retry_backoff_seconds * (2 ** (attempt - 1))
                print(
                    f"[WARN] Embedding 绗?{attempt}/{self.max_retries} 娆¤皟鐢ㄥけ璐ワ細{exc}銆?
                    f" {sleep_seconds:.1f}s 鍚庤嚜鍔ㄩ噸璇曘€?
                )
                time.sleep(sleep_seconds)

        raise RuntimeError(f"Embedding 璋冪敤澶辫触锛歿last_error}") from last_error

    @staticmethod
    def _normalize_text(text: str) -> str:
        return " ".join(str(text).replace("\r", " ").replace("\n", " \n ").split()).strip()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="灏嗙粨鏋勫寲 JSON 棰樺簱鍚戦噺鍖栧悗鍐欏叆鏈湴 ChromaDB銆?,
    )
    parser.add_argument(
        "--silver-dir",
        type=Path,
        default=DEFAULT_SILVER_DIR,
        help=f"silver_clean 棰樺簱鐩綍锛岄粯璁わ細{DEFAULT_SILVER_DIR}",
    )
    parser.add_argument(
        "--files",
        nargs="*",
        help="鍙€夛紝鍙鐞嗘寚瀹氱殑 JSON 鏂囦欢鍚嶏紝渚嬪 python_qa_database.json",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="鍐欏叆鍓嶅厛鍒犻櫎鏃х殑 collection锛屽啀閲嶆柊鍒涘缓銆傛祴璇曢樁娈靛缓璁紑鍚€?,
    )
    parser.add_argument(
        "--persist-dir",
        type=Path,
        default=DEFAULT_PERSIST_PATH,
        help=f"ChromaDB 鎸佷箙鍖栫洰褰曪紝榛樿锛歿DEFAULT_PERSIST_PATH}",
    )
    parser.add_argument(
        "--upsert-batch-size",
        type=int,
        default=DEFAULT_UPSERT_BATCH_SIZE,
        help=f"鍐欏叆 ChromaDB 鐨勬壒娆″ぇ灏忥紝榛樿锛歿DEFAULT_UPSERT_BATCH_SIZE}",
    )
    parser.add_argument(
        "--embed-batch-size",
        type=int,
        default=DEFAULT_EMBED_BATCH_SIZE,
        help=f"璋冪敤 Embedding API 鐨勬壒娆″ぇ灏忥紝榛樿锛歿DEFAULT_EMBED_BATCH_SIZE}",
    )
    return parser.parse_args()


def resolve_input_path(candidates: Iterable[Path]) -> Path:
    """
    渚濇灏濊瘯澶氫釜鍊欓€夎矾寰勶紝鎵惧埌绗竴浠藉瓨鍦ㄧ殑杈撳叆鏂囦欢銆?
    杩欐牱鏃㈡弧瓒充綘鎸囧畾鐨?clean_data 璺緞绾﹀畾锛屼篃鍏煎褰撳墠浠撳簱閲岀殑 silver_clean 瀹為檯璺緞銆?    """
    for path in candidates:
        if path.exists() and path.is_file():
            return path

    searched = "\n".join(f"  - {path}" for path in candidates)
    raise FileNotFoundError(f"鏈壘鍒板彲鐢ㄧ殑杈撳叆 JSON 鏂囦欢锛屽凡妫€鏌ワ細\n{searched}")


def load_records(json_path: Path) -> list[dict[str, Any]]:
    """
    鍔犺浇骞舵牎楠?JSON 鏁扮粍鏁版嵁銆?
    瑕佹眰姣忔潯璁板綍鑷冲皯鍖呭惈锛?    - question
    - standard_answer

    tags 瀛楁鍏佽涓嶅瓨鍦ㄣ€佷负瀛楃涓层€佹垨涓哄瓧绗︿覆鏁扮粍銆?    """
    try:
        with json_path.open("r", encoding="utf-8") as file:
            payload = json.load(file)
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON 鏍煎紡闈炴硶锛歿json_path}") from exc

    if not isinstance(payload, list):
        raise ValueError(f"杈撳叆鏂囦欢蹇呴』鏄?JSON 鏁扮粍锛歿json_path}")

    valid_records: list[dict[str, Any]] = []
    skipped_count = 0

    for index, item in enumerate(payload):
        if not isinstance(item, dict):
            skipped_count += 1
            continue

        question = str(item.get("question", "")).strip()
        standard_answer = str(item.get("standard_answer", "")).strip()
        tags = normalize_tags(item.get("tags", []))

        if not question or not standard_answer:
            skipped_count += 1
            continue

        valid_records.append(
            {
                "question": question,
                "standard_answer": standard_answer,
                "tags": tags,
                "_raw_item": item,
                "_record_index": index,
            }
        )

    print(
        f"[INFO] 宸插姞杞?{json_path.name}锛氬師濮?{len(payload)} 鏉★紝"
        f"鏈夋晥 {len(valid_records)} 鏉★紝璺宠繃 {skipped_count} 鏉°€?
    )
    return valid_records


def normalize_tags(raw_tags: Any) -> list[str]:
    """灏?tags 缁熶竴娓呮礂鎴愬瓧绗︿覆鏁扮粍銆?""
    if isinstance(raw_tags, list):
        return [str(tag).strip() for tag in raw_tags if str(tag).strip()]
    if isinstance(raw_tags, str):
        cleaned = raw_tags.strip()
        return [cleaned] if cleaned else []
    return []


def build_document(question: str, standard_answer: str) -> str:
    """灏嗛棶绛旀嫾鎴愪竴涓畬鏁?document锛屼緵鍚戦噺妫€绱㈡椂鍙洖銆?""
    return f"Q: {question}\nA: {standard_answer}"


def build_metadata(
    item: dict[str, Any],
    source_file: Path,
    dataset_name: str,
) -> dict[str, Any]:
    """
    鏋勯€犻€傚悎 Chroma 鐨?metadata銆?
    閲嶈璇存槑锛?    Chroma metadata 涓嶉€傚悎鐩存帴鏀?list/dict 绛夊鏉傜粨鏋勶紝鍚﹀垯缁忓父浼氭姤绫诲瀷閿欒銆?    鍥犳杩欓噷鍋氫袱灞傚瓨鍌細
    1. 甯哥敤瀛楁鎷嗗钩锛屾柟渚胯繃婊や笌鏌ョ湅銆?    2. 鍘熷 JSON 瀵硅薄瀹屾暣搴忓垪鍖栦负 raw_item_json锛岄伩鍏嶄俊鎭涪澶便€?    """
    raw_item = dict(item.get("_raw_item", {}))
    tags = normalize_tags(raw_item.get("tags", item.get("tags", [])))

    return {
        "dataset_name": dataset_name,
        "source_file": source_file.name,
        "record_index": int(item.get("_record_index", -1)),
        "question": str(item["question"]),
        "standard_answer": str(item["standard_answer"]),
        "tags_joined": " | ".join(tags),
        "tags_json": json.dumps(tags, ensure_ascii=False),
        "raw_item_json": json.dumps(raw_item, ensure_ascii=False),
    }


def build_stable_id(item: dict[str, Any], collection_name: str) -> str:
    """
    鍩轰簬鍐呭鐢熸垚绋冲畾鍞竴 ID銆?
    濂藉锛?    - 鍚屼竴鏉℃暟鎹噸澶嶅啓鍏ユ椂锛孖D 涓嶅彉銆?    - 閰嶅悎 collection.upsert() 鍙互鍋氬埌骞傜瓑鏇存柊锛屼笉浼氶噸澶嶆彃鍏ャ€?    """
    raw_for_hash = {
        "collection": collection_name,
        "question": item["question"],
        "standard_answer": item["standard_answer"],
        "tags": item["tags"],
    }
    content = json.dumps(raw_for_hash, ensure_ascii=False, sort_keys=True)
    digest = hashlib.sha1(content.encode("utf-8")).hexdigest()
    return f"{collection_name}_{digest}"


def iter_chunks(items: list[Any], batch_size: int) -> Iterable[list[Any]]:
    if batch_size <= 0:
        raise ValueError("batch_size 蹇呴』澶т簬 0銆?)
    for start in range(0, len(items), batch_size):
        yield items[start : start + batch_size]


def build_or_reset_collection(
    client: chromadb.PersistentClient,
    collection_name: str,
    reset: bool,
):
    """
    鑾峰彇鎴栭噸寤?collection銆?
    reset=True 鏃讹紝浼氬厛鍒犻櫎鏃ч泦鍚堝啀鍒涘缓锛岄€傚悎娴嬭瘯闃舵鍙嶅閲嶇亴銆?    reset=False 鏃讹紝鐩存帴 get_or_create_collection锛屽苟鐢?upsert 瀹炵幇骞傜瓑鍐欏叆銆?    """
    if reset:
        try:
            client.delete_collection(collection_name)
            print(f"[INFO] 宸插垹闄ゆ棫 collection锛歿collection_name}")
        except Exception:
            # 鏃?collection 涓嶅瓨鍦ㄦ椂鏃犻渶鎶ラ敊銆?            pass

    return client.get_or_create_collection(
        name=collection_name,
        metadata={"hnsw:space": "cosine"},
    )


def ingest_dataset(
    client: chromadb.PersistentClient,
    embedder: OpenAICompatibleEmbedder,
    dataset: DatasetConfig,
    reset: bool,
    upsert_batch_size: int,
    embed_batch_size: int,
) -> None:
    source_path = resolve_input_path(dataset.path_candidates)
    records = load_records(source_path)
    if not records:
        print(f"[WARN] {dataset.name} 娌℃湁鍙啓鍏ョ殑鏈夋晥鏁版嵁锛岃烦杩囥€?)
        return

    collection = build_or_reset_collection(
        client=client,
        collection_name=dataset.collection_name,
        reset=reset,
    )

    print(
        f"[INFO] 寮€濮嬪啓鍏?{dataset.name} -> collection={dataset.collection_name}锛?
        f"鏁版嵁婧愶細{source_path}"
    )

    progress = tqdm(
        total=len(records),
        desc=f"鍐欏叆 {dataset.collection_name}",
        unit="鏉?,
        dynamic_ncols=True,
    )

    for write_batch in iter_chunks(records, upsert_batch_size):
        ids: list[str] = []
        documents: list[str] = []
        metadatas: list[dict[str, Any]] = []

        for item in write_batch:
            ids.append(build_stable_id(item, dataset.collection_name))
            documents.append(build_document(item["question"], item["standard_answer"]))
            metadatas.append(build_metadata(item, source_path, dataset.name))

        embeddings: list[list[float]] = []
        for embed_batch in iter_chunks(documents, embed_batch_size):
            embeddings.extend(embedder.embed_texts(embed_batch))

        if not (
            len(ids)
            == len(documents)
            == len(metadatas)
            == len(embeddings)
        ):
            raise RuntimeError(
                "鏈壒娆″啓鍏ユ暟鎹暱搴︿笉涓€鑷达細"
                f"ids={len(ids)}, documents={len(documents)}, "
                f"metadatas={len(metadatas)}, embeddings={len(embeddings)}"
            )

        collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas,
            embeddings=embeddings,
        )
        progress.update(len(write_batch))

    progress.close()

    print(
        f"[INFO] {dataset.collection_name} 鍐欏叆瀹屾垚锛屽綋鍓?collection 鍐呰褰曟暟锛歿collection.count()}"
    )


def main() -> None:
    args = parse_args()

    persist_dir = Path(args.persist_dir).resolve()
    silver_dir = Path(args.silver_dir).resolve()
    persist_dir.mkdir(parents=True, exist_ok=True)
    datasets = discover_datasets(silver_dir=silver_dir, selected_files=args.files)

    if not datasets:
        raise RuntimeError(f"鍦?{silver_dir} 涓嬫湭鍙戠幇鍙亴搴撶殑 JSON 鏂囦欢銆?)

    print("[INFO] 鍚戦噺鐏屽簱鑴氭湰鍚姩")
    print(f"[INFO] BASE_URL = {BASE_URL}")
    print(f"[INFO] EMBEDDING_MODEL_NAME = {EMBEDDING_MODEL_NAME}")
    print(f"[INFO] ChromaDB 鎸佷箙鍖栫洰褰?= {persist_dir}")
    print(f"[INFO] silver_clean 鐩綍 = {silver_dir}")
    print(f"[INFO] reset 妯″紡 = {args.reset}")
    print(
        "[INFO] 鏈灏嗗鐞嗕互涓?collection锛?
        + ", ".join(dataset.collection_name for dataset in datasets)
    )

    embedder = OpenAICompatibleEmbedder(
        base_url=BASE_URL,
        api_key=API_KEY,
        model_name=EMBEDDING_MODEL_NAME,
    )
    client = chromadb.PersistentClient(
        path=str(persist_dir),
        settings=build_chroma_settings(),
    )

    for dataset in datasets:
        ingest_dataset(
            client=client,
            embedder=embedder,
            dataset=dataset,
            reset=args.reset,
            upsert_batch_size=max(1, int(args.upsert_batch_size)),
            embed_batch_size=max(1, int(args.embed_batch_size)),
        )

    print("[DONE] 鍏ㄩ儴棰樺簱鍚戦噺鍖栧苟鍐欏叆瀹屾垚銆?)


if __name__ == "__main__":
    main()


