from __future__ import annotations

import base64
import io
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Tuple
from xml.etree import ElementTree

from .interview_prediction_types import ResumeAnalysisInput, normalize_multiline_text
from .resume_ocr_provider import ResumeOcrProvider

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover
    PdfReader = None  # type: ignore[assignment]

try:
    import fitz
except ImportError:  # pragma: no cover
    fitz = None  # type: ignore[assignment]


SUPPORTED_LOCAL_RESUME_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


def _decode_uploaded_text(raw_bytes: bytes) -> str:
    for encoding in ("utf-8", "utf-8-sig", "gbk", "gb2312", "big5", "latin-1"):
        try:
            return raw_bytes.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError("无法识别文本文件编码，请尝试转成 UTF-8 编码后重新上传。")


def _normalize_uploaded_document_text(text: str) -> str:
    return normalize_multiline_text(text).replace("\n\n\n", "\n\n")


def _extract_docx_text(raw_bytes: bytes) -> str:
    text_parts: list[str] = []
    with zipfile.ZipFile(io.BytesIO(raw_bytes)) as archive:
        xml_names = [name for name in archive.namelist() if name == "word/document.xml" or name.startswith("word/footer") or name.startswith("word/header")]
        if not xml_names:
            raise ValueError("DOCX 文件里没有可读取的正文内容。")

        for name in xml_names:
            try:
                root = ElementTree.fromstring(archive.read(name))
            except ElementTree.ParseError:
                continue

            for element in root.iter():
                local_name = element.tag.rsplit("}", 1)[-1]
                if local_name == "t" and element.text:
                    text_parts.append(element.text)
                elif local_name in {"tab"}:
                    text_parts.append("\t")
                elif local_name in {"br", "cr"}:
                    text_parts.append("\n")
                elif local_name == "p":
                    text_parts.append("\n")

            text_parts.append("\n")

    parsed_text = "".join(text_parts)
    if not parsed_text.strip():
        raise ValueError("DOCX 文件中没有识别到可读文本。")
    return parsed_text


def _extract_pdf_text(raw_bytes: bytes) -> Tuple[str, int]:
    page_count = 0
    text_parts: list[str] = []

    if PdfReader is not None:
        try:
            reader = PdfReader(io.BytesIO(raw_bytes))
            page_count = len(reader.pages)
            for page in reader.pages:
                page_text = page.extract_text() or ""
                if page_text.strip():
                    text_parts.append(page_text)
        except Exception:
            text_parts = []

    if not text_parts and fitz is not None:
        try:
            with fitz.open(stream=raw_bytes, filetype="pdf") as document:
                page_count = page_count or document.page_count
                for page in document:
                    page_text = page.get_text("text") or ""
                    if page_text.strip():
                        text_parts.append(page_text)
        except Exception:
            text_parts = []

    return "\n\n".join(text_parts).strip(), page_count


def _render_pdf_pages(raw_bytes: bytes, *, max_pages: int = 8) -> list[str]:
    if fitz is None:
        return []
    encoded_images: list[str] = []
    try:
        with fitz.open(stream=raw_bytes, filetype="pdf") as document:
            for page_index, page in enumerate(document):
                if page_index >= max_pages:
                    break
                pixmap = page.get_pixmap(matrix=fitz.Matrix(1.6, 1.6), alpha=False)
                encoded_images.append(base64.b64encode(pixmap.tobytes("png")).decode("ascii"))
    except Exception:
        return []
    return encoded_images


async def build_resume_analysis_input_from_upload(
    *,
    file_name: str,
    content_type: str,
    file_bytes: bytes,
    ocr_provider: ResumeOcrProvider,
) -> ResumeAnalysisInput:
    suffix = Path(file_name or "resume").suffix.lower()
    if suffix not in SUPPORTED_LOCAL_RESUME_EXTENSIONS:
        raise ValueError("当前只支持 PDF / DOCX / TXT / MD 简历文件。")
    if not file_bytes:
        raise ValueError("上传文件为空，请重新选择。")

    text = ""
    pages = 0

    if suffix in {".txt", ".md"}:
        text = _decode_uploaded_text(file_bytes)
    elif suffix == ".docx":
        text = _extract_docx_text(file_bytes)
    elif suffix == ".pdf":
        text, pages = _extract_pdf_text(file_bytes)
        if not _normalize_uploaded_document_text(text):
            page_images = _render_pdf_pages(file_bytes)
            if not page_images:
                raise ValueError("PDF 没有提取到足够文本，且当前无法渲染页面做 OCR。")
            ocr_result = await ocr_provider.extract_resume_text(
                file_name=file_name,
                content_type=content_type,
                file_bytes=file_bytes,
                page_images=page_images,
            )
            text = str(ocr_result.get("text") or "").strip()
            pages = int(ocr_result.get("pages") or pages or len(page_images))

    normalized_text = _normalize_uploaded_document_text(text)
    if not normalized_text:
        raise ValueError(f"无法从 {file_name} 中提取到可读的简历文本。")

    return {
        "source": "local_upload",
        "resumeTitle": Path(file_name).stem or "本地简历",
        "rawText": normalized_text,
        "metadata": {
            "filename": file_name,
            "uploadedAt": datetime.now(timezone.utc).isoformat(),
            "contentType": content_type,
            "pages": pages or None,  # type: ignore[typeddict-item]
        },
        "targetRole": "",
        "structuredResume": {
            "basicInfo": {},
            "education": [],
            "internships": [],
            "workExperiences": [],
            "projects": [],
            "campusExperiences": [],
            "honors": [],
            "skills": [],
        },
    }
