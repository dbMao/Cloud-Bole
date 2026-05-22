from __future__ import annotations

"""
RAG 妫€绱㈡牳蹇冩ā鍧楋細杩炴帴鏈湴 ChromaDB锛屼娇鐢ㄤ笌鐏屽簱闃舵瀹屽叏涓€鑷寸殑绾枃鏈?Embedding 妯″瀷锛?灏嗙敤鎴锋煡璇㈠悜閲忓寲鍚庯紝浠庢寚瀹?Collection 涓彫鍥?Top-K 闈㈣瘯棰樹笂涓嬫枃銆?
璁捐鐩爣锛?1. 鏋佸害骞插噣锛氬彧淇濈暀鈥滃悜閲忓寲 -> 鏌ュ簱 -> 鎻愮函缁撴灉鈥濅笁娈垫牳蹇冭亴璐ｃ€?2. 鏋佸害瑙ｈ€︼細閰嶇疆鍔犺浇銆丒mbedding銆佽繃婊ゃ€佺粨鏋滆В鍖呭垎鍒媶鎴愮嫭绔嬬鏈夋柟娉曘€?3. 鏋佸害鍋ュ．锛氬妯″瀷閰嶇疆閿欒銆侀泦鍚堜笉瀛樺湪銆佸悜閲忓寲澶辫触銆佽繃婊ゅけ璐ラ兘缁欏嚭娓呮櫚閿欒銆?
渚濊禆锛?    pip install chromadb openai

閲嶈鎻愰啋锛?    EMBEDDING_MODEL_NAME 蹇呴』涓庘€滅亴搴撻樁娈碘€濅娇鐢ㄧ殑閭ｄ釜绾枃鏈?Embedding 妯″瀷 / Endpoint ID 瀹屽叏涓€鑷淬€?    濡傛灉浣犲湪鐏北鏂硅垷 Ark 涓婁娇鐢ㄧ殑鏄?Endpoint ID锛坋p-xxxxxx锛夛紝杩欓噷涔熷繀椤诲～鍐欏悓涓€涓€滅函鏂囨湰鍚戦噺鍖栤€?    鎺ュ叆鐐癸紝鑰屼笉鑳借濉亰澶╂ā鍨嬫垨 embedding-vision 澶氭ā鎬佹帴鍏ョ偣銆?"""

import json
import math
import os
import sqlite3
import argparse
from array import array
from pathlib import Path
from typing import Any, Dict, List, Optional

import chromadb
from openai import APIConnectionError, APIStatusError, OpenAI

from RAG.core.chroma_telemetry import build_chroma_settings


class InterviewRetriever:
    """
    AI 闈㈣瘯绯荤粺鐨?RAG 妫€绱㈡牳蹇冪被銆?
    鐢ㄦ硶锛?        retriever = InterviewRetriever()
        hits = retriever.search("鎴戠煡閬?Redis 鏈?RDB 鍜?AOF 涓ょ鎸佷箙鍖栨柟寮?)
    """

    # ------------------------------------------------------------------
    # 璺緞閰嶇疆
    # ------------------------------------------------------------------
    SCRIPT_DIR = Path(__file__).resolve().parent
    PROJECT_ROOT = SCRIPT_DIR.parent.parent
    DEFAULT_PERSIST_DIR = PROJECT_ROOT / "RAG" / "data" / "gold_chroma_db" / "chroma_db_storage"
    PERSIST_DIR_CANDIDATES = (
        PROJECT_ROOT / "RAG" / "data" / "gold_chroma_db" / "chroma_db_storage",
        PROJECT_ROOT / "rag bases" / "data" / "chroma_db",
        SCRIPT_DIR / "chroma_db_storage",
    )

    # ------------------------------------------------------------------
    # Embedding 閰嶇疆
    # ------------------------------------------------------------------
    # Default embedding settings. Override with .env or constructor args.
    BASE_URL = ""
    API_KEY = ""
    EMBEDDING_MODEL_NAME = ""

    # Tag metadata key written by vector_ingestion.py.
    TAG_METADATA_KEY = "tags_joined"

    def __init__(
        self,
        persist_dir: Optional[str | Path] = None,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        embedding_model_name: Optional[str] = None,
    ) -> None:
        """
        鍒濆鍖?ChromaDB 瀹㈡埛绔笌 OpenAI 鍏煎 Embedding 瀹㈡埛绔€?
        鍙傛暟浼樺厛绾э細
        1. 鏋勯€犲嚱鏁版樉寮忎紶鍙?        2. 椤圭洰鏍圭洰褰?.env
        3. 绯荤粺鐜鍙橀噺
        4. 绫诲ご閮ㄥ父閲?        """
        self._load_env_file(self.PROJECT_ROOT / ".env")

        persist_dir_override = self._first_non_empty(
            str(persist_dir) if persist_dir is not None else "",
            os.getenv("CHROMA_PERSIST_DIR"),
            os.getenv("CHROMA_DB_DIR"),
        )
        self.persist_dir = self._resolve_persist_dir(persist_dir_override)
        self.sqlite_path = self.persist_dir / "chroma.sqlite3"
        self.base_url = self._normalize_base_url(
            self._first_non_empty(
                base_url,
                os.getenv("EMBEDDING_BASE_URL"),
                os.getenv("BASE_URL"),
                os.getenv("SF_API_BASE"),
                self.BASE_URL,
                "https://ark.cn-beijing.volces.com/api/v3",
            )
        )
        self.api_key = self._first_non_empty(
            api_key,
            os.getenv("EMBEDDING_API_KEY"),
            os.getenv("API_KEY"),
            os.getenv("OPENAI_API_KEY"),
            os.getenv("SF_API_KEY"),
            self.API_KEY,
        )
        self.embedding_model_name = self._first_non_empty(
            embedding_model_name,
            os.getenv("EMBEDDING_MODEL_NAME"),
            os.getenv("SF_EMBEDDING_MODEL"),
            os.getenv("ARK_EMBEDDING_MODEL"),
            self.EMBEDDING_MODEL_NAME,
        )

        self._validate_config()

        self.chroma_client = chromadb.PersistentClient(
            path=str(self.persist_dir),
            settings=build_chroma_settings(),
        )
        self.openai_client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
        )

    def search(
        self,
        query: str,
        collection_name: str = "java_interviews",
        top_k: int = 3,
        tag_filter: str = None,
    ) -> list:
        """
        瀵硅嚜鐒惰瑷€鏌ヨ鎵ц鍚戦噺妫€绱紝骞惰繑鍥炴彁绾悗鐨勭粨鏋滃垪琛ㄣ€?
        鍙傛暟锛?            query:
                鐢ㄦ埛鐨勮嚜鐒惰瑷€闂鎴栧€欓€変汉鍥炵瓟銆?            collection_name:
                瑕佹绱㈢殑 Chroma Collection 鍚嶇О銆?                榛樿妫€绱?Java 棰樺簱锛歫ava_interviews銆?            top_k:
                杩斿洖鍓?K 鏉＄粨鏋溿€?            tag_filter:
                鍙€夋爣绛捐繃婊わ紝渚嬪 "Spring"銆?Redis"銆?                濡傛灉浼犲叆锛屼細浼樺厛灏濊瘯鍦?collection.query() 涓娇鐢?where 杩涜鐗╃悊杩囨护銆?
        杩斿洖鏍煎紡锛?            [
                {
                    "question": "...",
                    "answer": "...",
                    "distance": 0.12,
                    "tags": ["Redis", "缂撳瓨"],
                    "collection_name": "java_interviews",
                    "document": "Q: ...\nA: ..."
                }
            ]
        """
        normalized_query = str(query or "").strip()
        if not normalized_query:
            raise ValueError("query cannot be empty.")

        if top_k <= 0:
            raise ValueError("top_k must be greater than 0.")

        collection = self._get_collection(collection_name)
        query_embedding = self._embed_query(normalized_query)

        includes = ["documents", "metadatas", "distances"]
        query_payload: Dict[str, Any] = {
            "query_embeddings": [query_embedding],
            "n_results": int(top_k),
            "include": includes,
        }

        normalized_tag = str(tag_filter).strip() if tag_filter else ""
        if normalized_tag:
            where_clause = self._build_tag_where_clause(normalized_tag)
            if where_clause:
                query_payload["where"] = where_clause

        try:
            raw_result = collection.query(**query_payload)
            cleaned = self._unpack_query_result(raw_result, collection_name=collection_name)
        except Exception as exc:
            if self._is_broken_vector_index_error(exc):
                cleaned = self._search_by_full_scan(
                    collection=collection,
                    query_embedding=query_embedding,
                    collection_name=collection_name,
                    top_k=int(top_k),
                    tag_filter=normalized_tag or None,
                )
                return cleaned[: int(top_k)]

            if not normalized_tag:
                raise RuntimeError(f"ChromaDB 妫€绱㈠け璐ワ細{exc}") from exc

            # Fall back to client-side tag filtering if server-side filtering fails.
            fallback_payload = {
                "query_embeddings": [query_embedding],
                "n_results": max(int(top_k) * 8, 20),
                "include": includes,
            }
            try:
                raw_result = collection.query(**fallback_payload)
                cleaned = self._unpack_query_result(raw_result, collection_name=collection_name)
                cleaned = self._filter_hits_by_tag(cleaned, normalized_tag)
            except Exception as fallback_exc:
                if self._is_broken_vector_index_error(fallback_exc):
                    cleaned = self._search_by_full_scan(
                        collection=collection,
                        query_embedding=query_embedding,
                        collection_name=collection_name,
                        top_k=max(int(top_k) * 8, 20),
                        tag_filter=normalized_tag,
                    )
                else:
                    raise RuntimeError(f"ChromaDB 妫€绱㈠け璐ワ細{fallback_exc}") from fallback_exc

        if normalized_tag:
            cleaned = self._filter_hits_by_tag(cleaned, normalized_tag)

        return cleaned[: int(top_k)]

    def _embed_query(self, query: str) -> List[float]:
        """
        璋冪敤 Embedding API锛屾妸鐢ㄦ埛鏌ヨ杞崲涓哄悜閲忋€?        """
        try:
            response = self.openai_client.embeddings.create(
                model=self.embedding_model_name,
                input=[query],
            )
            if not response.data:
                raise RuntimeError("Embedding API returned no data.")
            return list(response.data[0].embedding)
        except APIConnectionError as exc:
            raise RuntimeError(
                "Embedding service connection failed. Check network access and endpoint availability."
            ) from exc
        except APIStatusError as exc:
            raise RuntimeError(
                "Embedding service returned an unexpected status."
                f" status_code={getattr(exc, 'status_code', 'unknown')}, detail={exc}"
            ) from exc
        except Exception as exc:  # noqa: BLE001
            raise RuntimeError(f"鏌ヨ鍚戦噺鍖栧け璐ワ細{exc}") from exc

    def _get_collection(self, collection_name: str):
        """
        鑾峰彇鎸囧畾 Collection銆?        涓嶅瓨鍦ㄦ椂缁欏嚭鏄庣‘鎻愮ず锛岄伩鍏嶇敤鎴疯浠ヤ负鏄绱㈢粨鏋滀负绌恒€?        """
        try:
            return self.chroma_client.get_collection(name=collection_name)
        except Exception as exc:  # noqa: BLE001
            raise RuntimeError(
                f"Collection not found in ChromaDB: {collection_name}"
                " Run ingestion first and confirm the collection name is correct."
            ) from exc

    def _build_tag_where_clause(self, tag_filter: str) -> dict[str, Any]:
        """
        鏋勯€?Chroma 鐨?where 杩囨护鏉′欢銆?
        璇存槑锛?        - 浣犵粰鐨勭悊鎯冲啓娉曟槸 where={"tags": {"$contains": tag_filter}}銆?        - 浣嗗綋鍓嶉」鐩殑 vector_ingestion.py 瀹為檯灏嗘爣绛句繚瀛樹负 tags_joined / tags_json銆?        - 鍥犳杩欓噷浼樺厛閽堝鈥滃綋鍓嶇湡瀹炶惤搴撳瓧娈碘€濇瀯閫犺繃婊ゆ潯浠讹紝淇濊瘉鍙洿鎺ョ敤銆?        """
        return {self.TAG_METADATA_KEY: {"$contains": tag_filter}}

    def _unpack_query_result(
        self,
        raw_result: Dict[str, Any],
        collection_name: str,
    ) -> List[Dict[str, Any]]:
        """
        灏?Chroma 榛樿鐨勫灞傚祵濂楃粨鏋勶紝瑙ｅ寘涓哄共鍑€鐨?List[Dict]銆?        """
        documents = (raw_result.get("documents") or [[]])[0]
        metadatas = (raw_result.get("metadatas") or [[]])[0]
        distances = (raw_result.get("distances") or [[]])[0]
        ids = (raw_result.get("ids") or [[]])[0]

        cleaned_hits: List[Dict[str, Any]] = []

        for index, document in enumerate(documents):
            metadata = metadatas[index] if index < len(metadatas) else {}
            distance = distances[index] if index < len(distances) else None
            item_id = ids[index] if index < len(ids) else None
            metadata = metadata or {}

            raw_item = self._safe_json_loads(metadata.get("raw_item_json", "{}"))
            question = (
                metadata.get("question")
                or raw_item.get("question")
                or self._extract_question_from_document(document)
            )
            answer = (
                metadata.get("standard_answer")
                or raw_item.get("standard_answer")
                or self._extract_answer_from_document(document)
            )
            tags = self._extract_tags(metadata, raw_item)

            cleaned_hits.append(
                {
                    "id": str(item_id or ""),
                    "question": question,
                    "answer": answer,
                    "distance": float(distance) if distance is not None else None,
                    "tags": tags,
                    "collection_name": collection_name,
                    "document": document,
                    "source": str(metadata.get("source_file") or metadata.get("dataset_name") or ""),
                }
            )

        return cleaned_hits

    def _search_by_full_scan(
        self,
        collection,
        query_embedding: List[float],
        collection_name: str,
        top_k: int,
        tag_filter: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        褰?Chroma 鐨勬湰鍦?HNSW 绱㈠紩鎹熷潖鎴栫己鏂囦欢鏃讹紝閫€鍖栦负鍏ㄩ噺鎵弿銆?
        鍘熺悊锛?        1. 鐩存帴浠?Collection 璇诲彇鍏ㄩ儴 embeddings / documents / metadatas銆?        2. 鍦?Python 鍐呭瓨閲岃绠椾綑寮﹁窛绂汇€?        3. 鎸夎窛绂讳粠灏忓埌澶ф帓搴忥紝杩斿洖 Top-K銆?
        瀵瑰綋鍓?2000 鏉￠噺绾х殑闈㈣瘯棰樺簱鏉ヨ锛岃繖涓柟妗堝畬鍏ㄥ彲鎺ュ彈锛?        鑳藉湪绱㈠紩鎹熷潖鏃朵繚璇佺郴缁熶粛鐒跺彲鐢ㄣ€?        """
        ranked_hits: List[Dict[str, Any]] = []
        normalized_tag = str(tag_filter or "").strip().lower()

        for row in self._load_vectors_from_sqlite(collection_name):
            item_id = row["id"]
            embedding = row["embedding"]
            metadata = row["metadata"]
            document = str(metadata.get("chroma:document", ""))
            raw_item = self._safe_json_loads(metadata.get("raw_item_json", "{}"))
            question = (
                metadata.get("question")
                or raw_item.get("question")
                or self._extract_question_from_document(document)
            )
            answer = (
                metadata.get("standard_answer")
                or raw_item.get("standard_answer")
                or self._extract_answer_from_document(document)
            )
            tags = self._extract_tags(metadata, raw_item)

            if normalized_tag and not self._has_tag_match(tags, normalized_tag):
                continue

            distance = self._cosine_distance(query_embedding, embedding)
            ranked_hits.append(
                {
                    "id": item_id,
                    "question": question,
                    "answer": answer,
                    "distance": distance,
                    "tags": tags,
                    "collection_name": collection_name,
                    "document": document,
                    "source": str(metadata.get("source_file") or metadata.get("dataset_name") or ""),
                }
            )

        ranked_hits.sort(key=lambda item: item["distance"] if item["distance"] is not None else float("inf"))
        return ranked_hits[:top_k]

    def _load_vectors_from_sqlite(self, collection_name: str) -> List[Dict[str, Any]]:
        """
        浠?chroma.sqlite3 鐨?embeddings_queue 涓鍙栨煇涓?collection 鏈€鏂扮殑鍚戦噺璁板綍銆?
        杩欎箞鍋氱殑鍘熷洜鏄細
        褰撳墠 java_interviews 鐨?HNSW 绱㈠紩鏂囦欢宸茬粡鎹熷潖锛岃蛋 Chroma 鐨?vector segment 浼氱洿鎺ユ姤
        `Cannot open header file`銆備絾鍘熷鍚戦噺鍜?metadata 浠嶇劧淇濆瓨鍦?sqlite 涓紝浠嶅彲鐢ㄤ簬鍏滃簳妫€绱€?        """
        collection_id = self._get_collection_id_from_sqlite(collection_name)
        topic = f"persistent://default/default/{collection_id}"

        sql = """
        SELECT current.id, current.vector, current.encoding, current.metadata
        FROM embeddings_queue AS current
        INNER JOIN (
            SELECT id, MAX(seq_id) AS max_seq_id
            FROM embeddings_queue
            WHERE topic = ?
            GROUP BY id
        ) AS latest
            ON current.id = latest.id
           AND current.seq_id = latest.max_seq_id
        WHERE current.topic = ?
          AND current.vector IS NOT NULL
        """

        with sqlite3.connect(str(self.sqlite_path)) as conn:
            rows = conn.execute(sql, (topic, topic)).fetchall()

        parsed_rows: List[Dict[str, Any]] = []
        for item_id, vector_blob, encoding, metadata_json in rows:
            if not vector_blob:
                continue

            metadata = self._safe_json_loads(metadata_json or "{}")
            parsed_rows.append(
                {
                    "id": item_id,
                    "embedding": self._decode_vector_blob(vector_blob, encoding),
                    "metadata": metadata,
                }
            )

        return parsed_rows

    def _get_collection_id_from_sqlite(self, collection_name: str) -> str:
        """
        浠?sqlite 鍏冩暟鎹腑瑙ｆ瀽 collection ID銆?        """
        sql = "SELECT id FROM collections WHERE name = ? LIMIT 1"
        with sqlite3.connect(str(self.sqlite_path)) as conn:
            row = conn.execute(sql, (collection_name,)).fetchone()

        if not row or not row[0]:
            raise RuntimeError(f"Collection metadata was not found in sqlite: {collection_name}")

        return str(row[0])

    def _filter_hits_by_tag(
        self,
        hits: List[Dict[str, Any]],
        tag_filter: str,
    ) -> List[Dict[str, Any]]:
        """
        鏈湴鍏滃簳杩囨护銆?        褰撴湇鍔＄ where 杩囨护鑳藉姏鍙楅檺锛屾垨鑰佺増鏈?Chroma 涓嶆敮鎸?contains 鏃朵粛鐒跺彲鐢ㄣ€?        """
        normalized_tag = tag_filter.strip().lower()
        filtered: List[Dict[str, Any]] = []

        for hit in hits:
            if self._has_tag_match(hit.get("tags", []), normalized_tag):
                filtered.append(hit)

        return filtered

    @staticmethod
    def _is_broken_vector_index_error(exc: Exception) -> bool:
        """
        鍒ゆ柇鏄惁涓?Chroma / HNSW 鏈湴绱㈠紩鎹熷潖鎴栫己鏂囦欢瀵艰嚧鐨勬绱㈠け璐ャ€?        """
        message = str(exc).lower()
        markers = (
            "cannot open header file",
            "cannot read header",
            "index file is corrupted",
            "hnsw",
            "no such file or directory",
        )
        return any(marker in message for marker in markers)

    @staticmethod
    def _cosine_distance(vec_a: List[float], vec_b: List[float]) -> float:
        """
        璁＄畻浣欏鸡璺濈銆?
        杩斿洖鍊艰秺灏忚秺鐩镐技锛?            cosine_distance = 1 - cosine_similarity
        """
        if not vec_a or not vec_b or len(vec_a) != len(vec_b):
            return 1.0

        dot_product = sum(float(a) * float(b) for a, b in zip(vec_a, vec_b))
        norm_a = math.sqrt(sum(float(a) * float(a) for a in vec_a))
        norm_b = math.sqrt(sum(float(b) * float(b) for b in vec_b))

        if norm_a == 0.0 or norm_b == 0.0:
            return 1.0

        cosine_similarity = dot_product / (norm_a * norm_b)
        cosine_similarity = max(min(cosine_similarity, 1.0), -1.0)
        return 1.0 - cosine_similarity

    @staticmethod
    def _decode_vector_blob(vector_blob: bytes, encoding: Optional[str]) -> List[float]:
        """
        灏?sqlite 涓繚瀛樼殑鍚戦噺浜岃繘鍒惰繕鍘熶负 float 鍚戦噺銆?        褰撳墠椤圭洰瀹為檯鍐欏叆鐨勬槸 FLOAT32銆?        """
        normalized_encoding = str(encoding or "").upper()
        if normalized_encoding and normalized_encoding != "FLOAT32":
            raise RuntimeError(f"鏆備笉鏀寔鐨勫悜閲忕紪鐮佹牸寮忥細{encoding}")

        values = array("f")
        values.frombytes(vector_blob)
        return list(values)

    def _extract_tags(
        self,
        metadata: Dict[str, Any],
        raw_item: Dict[str, Any],
    ) -> List[str]:
        """
        缁熶竴浠?metadata / raw_item 涓В鏋愭爣绛撅紝灏介噺鍏煎涓嶅悓鐏屽簱鏍煎紡銆?        """
        if "tags" in metadata:
            return self._normalize_tags(metadata.get("tags"))

        if metadata.get("tags_json"):
            parsed = self._safe_json_loads(metadata.get("tags_json", "[]"))
            normalized = self._normalize_tags(parsed)
            if normalized:
                return normalized

        if metadata.get("tags_joined"):
            joined = str(metadata.get("tags_joined", "")).strip()
            if joined:
                return [tag.strip() for tag in joined.split("|") if tag.strip()]

        return self._normalize_tags(raw_item.get("tags", []))

    @staticmethod
    def _normalize_tags(raw_tags: Any) -> List[str]:
        """
        灏嗘爣绛剧粺涓€杞崲涓哄瓧绗︿覆鏁扮粍銆?        """
        if isinstance(raw_tags, list):
            return [str(tag).strip() for tag in raw_tags if str(tag).strip()]

        if isinstance(raw_tags, str):
            cleaned = raw_tags.strip()
            if not cleaned:
                return []
            if "|" in cleaned:
                return [part.strip() for part in cleaned.split("|") if part.strip()]
            return [cleaned]

        return []

    @staticmethod
    def _has_tag_match(tags: Any, normalized_tag: str) -> bool:
        """
        涓ユ牸鎸夋爣绛惧尮閰嶃€?
        tag_filter 鐨勮涔夊簲璇ユ槸鈥滄爣绛鹃殧绂烩€濓紝鍥犳杩欓噷涓嶅啀鏀惧鍒?question / answer / document
        鏂囨湰鍖呭惈鍒ゆ柇锛岄伩鍏?Redis 杩欑被鍏抽敭璇嶆妸鈥滅瓟妗堥噷鎻愬埌 Redis 浣嗘爣绛惧苟闈?Redis鈥濈殑棰樹篃娣疯繘鏉ャ€?        """
        normalized_tags = [str(tag).strip().lower() for tag in InterviewRetriever._normalize_tags(tags)]
        return any(normalized_tag in tag for tag in normalized_tags)

    @staticmethod
    def _safe_json_loads(payload: str) -> Dict[str, Any]:
        """
        瀹夊叏瑙ｆ瀽 JSON 瀛楃涓诧紝澶辫触鏃惰繑鍥炵┖瀛楀吀銆?        """
        try:
            data = json.loads(payload)
            return data if isinstance(data, dict) else {}
        except Exception:  # noqa: BLE001
            return {}

    @staticmethod
    def _extract_question_from_document(document: str) -> str:
        """
        浠?Q/A 鎷兼帴鏂囨。涓洖閫€鎻愬彇 question銆?        """
        text = str(document or "")
        if text.startswith("Q: ") and "\nA: " in text:
            return text.split("\nA: ", 1)[0].replace("Q: ", "", 1).strip()
        return text.strip()

    @staticmethod
    def _extract_answer_from_document(document: str) -> str:
        """
        浠?Q/A 鎷兼帴鏂囨。涓洖閫€鎻愬彇 answer銆?        """
        text = str(document or "")
        if "\nA: " in text:
            return text.split("\nA: ", 1)[1].strip()
        return ""

    @staticmethod
    def _first_non_empty(*values: Optional[str]) -> str:
        """
        杩斿洖绗竴涓潪绌哄瓧绗︿覆銆?        """
        for value in values:
            if value is None:
                continue
            cleaned = str(value).strip()
            if cleaned:
                return cleaned
        return ""

    @staticmethod
    def _normalize_base_url(base_url: str) -> str:
        """
        灏?base_url 瑙勮寖鎴?OpenAI SDK 闇€瑕佺殑鏍硅矾寰勩€?        """
        normalized = str(base_url or "").strip().rstrip("/")
        for suffix in ("/embedding", "/embeddings"):
            if normalized.endswith(suffix):
                normalized = normalized[: -len(suffix)]
                break
        return normalized

    def _validate_config(self) -> None:
        """
        鏍￠獙鏍稿績閰嶇疆鏄惁榻愬叏銆?        """
        if not self.base_url:
            raise ValueError("BASE_URL cannot be empty. Set the embedding service base URL.")

        if not self.api_key:
            raise ValueError("API_KEY cannot be empty. Set the embedding service API key.")

        if not self.embedding_model_name:
            raise ValueError(
                "EMBEDDING_MODEL_NAME cannot be empty."
                " Use the same text embedding model or endpoint that was used during ingestion."
            )

        if "vision" in self.embedding_model_name.lower():
            raise ValueError(
                "EMBEDDING_MODEL_NAME looks like a vision or multimodal model."
                " This retriever requires the same text embedding model used during ingestion."
            )

        if not self.persist_dir.exists():
            raise ValueError(
                f"ChromaDB persist directory does not exist: {self.persist_dir}"
                " Run the ingestion script first so the local vector store is created."
            )

        if not self.sqlite_path.exists():
            raise ValueError(
                f"Chroma sqlite file was not found under the persist directory: {self.sqlite_path}"
                " Confirm this path points to the ChromaDB persist root."
            )

    def _resolve_persist_dir(self, persist_dir_override: str) -> Path:
        """
        鑷姩瑙ｆ瀽 ChromaDB 鎸佷箙鍖栫洰褰曘€?
        浼樺厛绾э細
        1. 鏄惧紡浼犲叆 persist_dir
        2. 鐜鍙橀噺 CHROMA_PERSIST_DIR / CHROMA_DB_DIR
        3. 浠撳簱鍐呭凡鐭ュ€欓€夌洰褰曚腑绗竴涓湡瀹炲瓨鍦ㄤ笖鍖呭惈 chroma.sqlite3 鐨勮矾寰?        """
        if persist_dir_override:
            return Path(persist_dir_override).resolve()

        for candidate in self.PERSIST_DIR_CANDIDATES:
            resolved = candidate.resolve()
            if resolved.exists() and (resolved / "chroma.sqlite3").exists():
                return resolved

        return self.DEFAULT_PERSIST_DIR.resolve()

    @staticmethod
    def _load_env_file(env_path: Path) -> None:
        """
        杞婚噺鍔犺浇 .env 鏂囦欢锛屼笉渚濊禆 python-dotenv銆?        濡傛灉鐜鍙橀噺宸插瓨鍦紝杩欓噷浼氱敤 .env 瑕嗙洊锛岀‘淇濋」鐩唴閰嶇疆鍞竴銆?        """
        if not env_path.exists():
            return

        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key:
                os.environ[key] = InterviewRetriever._expand_env_value(value)

    @staticmethod
    def _expand_env_value(value: str) -> str:
        """
        鏀寔鏈€甯歌鐨?.env 寮曠敤鍐欐硶锛屼緥濡傦細
            EMBEDDING_API_KEY=${SF_API_KEY}
        """
        expanded = str(value)
        for env_key, env_value in os.environ.items():
            expanded = expanded.replace(f"${{{env_key}}}", env_value)
        return expanded

    def list_collection_names(self) -> List[str]:
        names: List[str] = []
        for collection in self.chroma_client.list_collections():
            if isinstance(collection, str):
                names.append(collection)
                continue
            name = getattr(collection, "name", "")
            if name:
                names.append(str(name))
        return names


def _build_cli_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="RAG vector search CLI")
    parser.add_argument("--collection", default="java_interviews", help="Collection name")
    parser.add_argument("--query", default="", help="Query text for one-shot search")
    parser.add_argument("--topk", type=int, default=3, help="Number of results to return")
    parser.add_argument("--tag", default="", help="Optional tag filter")
    parser.add_argument("--json", action="store_true", help="Print one-shot results as JSON")
    parser.add_argument("--list-collections", action="store_true", help="List available collections")
    parser.add_argument("--interactive", action="store_true", help="Start interactive mode")
    parser.add_argument("--persist-dir", default="", help="Override the Chroma persist directory")
    parser.add_argument("--base-url", default="", help="Override the embedding base URL")
    parser.add_argument("--api-key", default="", help="Override the embedding API key")
    parser.add_argument("--model", default="", help="Override the embedding model name")
    return parser


def _print_cli_results(query_text: str, results: List[Dict[str, Any]]) -> None:
    print("=" * 100)
    print("RAG search results")
    print("=" * 100)
    print(f"Query: {query_text}")
    print(f"Hits: {len(results)}")

    if not results:
        print("No matching results.")
        return

    for idx, item in enumerate(results, start=1):
        print("-" * 100)
        print(f"Top {idx}")
        print(f"ID: {item.get("id", "")}")
        print(f"Distance: {item.get("distance")}")
        print(f"Source: {item.get("source", "") or "unknown"}")
        print(f"Tags: {', '.join(item.get("tags", [])) if item.get("tags") else "none"}")
        print(f"Question: {item.get("question", "")}")
        print("Answer:")
        print(item.get("answer", ""))


def _run_interactive_cli(retriever: InterviewRetriever) -> None:
    available_collections = retriever.list_collection_names()
    current_collection = "java_interviews"
    if current_collection not in available_collections and available_collections:
        current_collection = available_collections[0]
    current_top_k = 3
    current_tag_filter: Optional[str] = None

    def print_help() -> None:
        print("=" * 100)
        print("Interactive commands")
        print("=" * 100)
        print("/help                  Show help")
        print("/show                  Show current search settings")
        print("/collection NAME       Switch collection")
        print("/topk NUMBER           Set result count")
        print("/tag VALUE             Set or clear the tag filter")
        print("/exit                  Exit interactive mode")

    def print_state() -> None:
        print("-" * 100)
        print(f"Collection: {current_collection}")
        print(f"Top-K: {current_top_k}")
        print(f"Tag filter: {current_tag_filter or "none"}")

    print("=" * 100)
    print("RAG interactive search")
    print("=" * 100)
    print(f"Chroma path: {retriever.persist_dir}")
    print(f"Collections: {available_collections}")
    print(f"Embedding base URL: {retriever.base_url}")
    print(f"Embedding model: {retriever.embedding_model_name}")
    print_help()
    print_state()

    while True:
        raw_input_text = input("\nQuery or command> ").strip()
        if not raw_input_text:
            continue

        if raw_input_text == "/exit":
            print("Interactive mode closed.")
            break

        if raw_input_text == "/help":
            print_help()
            continue

        if raw_input_text == "/show":
            print_state()
            continue

        if raw_input_text.startswith("/collection"):
            parts = raw_input_text.split(maxsplit=1)
            if len(parts) < 2:
                print("Usage: /collection java_interviews")
                continue
            candidate = parts[1].strip()
            if candidate not in available_collections:
                print(f"Unknown collection: {candidate}. Available: {available_collections}")
                continue
            current_collection = candidate
            print_state()
            continue

        if raw_input_text.startswith("/topk"):
            parts = raw_input_text.split(maxsplit=1)
            if len(parts) < 2:
                print("Usage: /topk 5")
                continue
            try:
                current_top_k = max(1, int(parts[1].strip()))
            except ValueError:
                print("top_k must be a positive integer.")
                continue
            print_state()
            continue

        if raw_input_text.startswith("/tag"):
            parts = raw_input_text.split(maxsplit=1)
            current_tag_filter = parts[1].strip() if len(parts) > 1 and parts[1].strip() else None
            print_state()
            continue

        try:
            results = retriever.search(
                query=raw_input_text,
                collection_name=current_collection,
                top_k=current_top_k,
                tag_filter=current_tag_filter,
            )
            _print_cli_results(raw_input_text, results)
        except Exception as query_exc:  # noqa: BLE001
            print("=" * 100)
            print("Search failed")
            print("=" * 100)
            print(f"Error type: {type(query_exc).__name__}")
            print(f"Error: {query_exc}")


if __name__ == "__main__":
    retriever = None

    try:
        args = _build_cli_parser().parse_args()
        retriever = InterviewRetriever(
            persist_dir=args.persist_dir or None,
            base_url=args.base_url or None,
            api_key=args.api_key or None,
            embedding_model_name=args.model or None,
        )

        if args.list_collections:
            print(json.dumps(retriever.list_collection_names(), ensure_ascii=False, indent=2))
        elif args.query and not args.interactive:
            results = retriever.search(
                query=args.query,
                collection_name=args.collection,
                top_k=max(1, args.topk),
                tag_filter=args.tag or None,
            )
            if args.json:
                print(json.dumps(results, ensure_ascii=False, indent=2))
            else:
                _print_cli_results(args.query, results)
        else:
            _run_interactive_cli(retriever)
    except Exception as exc:  # noqa: BLE001
        print("=" * 100)
        print("RAG search failed")
        print("=" * 100)
        print(f"Error type: {type(exc).__name__}")
        print(f"Error: {exc}")

        if retriever is not None:
            print(f"Chroma path: {retriever.persist_dir}")
            print(f"Embedding base URL: {retriever.base_url}")
            print(f"Embedding model: {retriever.embedding_model_name}")

