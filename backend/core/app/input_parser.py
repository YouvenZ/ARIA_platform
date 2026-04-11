"""
app/input_parser.py — Multi-modal input parsing for ARIA workflows.

Supports:
  • text  — plain clinical text (direct pass-through)
  • pdf   — extract all text pages via pypdf
  • image — base64-encode + optional OCR description prompt hint
  • csv   — parse to list-of-dicts JSON
  • dicom — DICOM metadata extraction (header only, demo)

Usage:
  from app.input_parser import parse_upload_file

  result = await parse_upload_file(upload_file)
  # result: { "type": "pdf", "text": "...", "filename": "report.pdf", "pages": 5 }
"""

from __future__ import annotations

import base64
import csv
import io
import logging
from typing import Any

logger = logging.getLogger(__name__)

# ── Content-type mappings ─────────────────────────────────────────────────────

_PDF_TYPES   = {"application/pdf"}
_IMAGE_TYPES = {"image/png", "image/jpeg", "image/jpg", "image/gif",
                "image/webp", "image/bmp", "image/tiff", "image/dicom"}
_CSV_TYPES   = {"text/csv", "application/csv", "text/plain"}
_TEXT_TYPES  = {"text/plain", "text/markdown", "text/html"}

_PDF_EXTS    = {".pdf"}
_IMAGE_EXTS  = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tiff", ".dcm"}
_CSV_EXTS    = {".csv", ".tsv"}
_TEXT_EXTS   = {".txt", ".md", ".rst", ".html"}


# ── Helpers ───────────────────────────────────────────────────────────────────

def _infer_type(filename: str, content_type: str) -> str:
    """Return 'pdf' | 'image' | 'csv' | 'text' based on extension + MIME."""
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext in _PDF_EXTS or content_type in _PDF_TYPES:
        return "pdf"
    if ext in _IMAGE_EXTS or content_type in _IMAGE_TYPES:
        return "image"
    if ext in _CSV_EXTS or content_type in _CSV_TYPES:
        return "csv"
    return "text"


def _extract_pdf_text(data: bytes) -> tuple[str, int]:
    """Extract all pages of text from a PDF byte buffer. Returns (text, page_count)."""
    try:
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(data))
        pages = []
        for i, page in enumerate(reader.pages, start=1):
            page_text = page.extract_text() or ""
            if page_text.strip():
                pages.append(f"[Page {i}]\n{page_text.strip()}")
        return "\n\n".join(pages), len(reader.pages)
    except Exception as exc:
        logger.warning("pypdf extraction failed: %s", exc)
        return f"[PDF text extraction failed: {exc}]", 0


def _image_to_base64(data: bytes, content_type: str) -> str:
    """Return a base64 data-URI suitable for vision-capable LLMs."""
    mime = content_type if content_type in _IMAGE_TYPES else "image/png"
    b64 = base64.b64encode(data).decode("utf-8")
    return f"data:{mime};base64,{b64}"


def _parse_csv(data: bytes) -> tuple[list[dict], str]:
    """Parse CSV bytes → list of row dicts and a markdown-table preview."""
    try:
        text = data.decode("utf-8", errors="replace")
        reader = csv.DictReader(io.StringIO(text))
        rows = list(reader)
        if not rows:
            return [], "Empty CSV"
        headers = list(rows[0].keys())
        # Markdown preview (first 10 rows)
        header_row = " | ".join(headers)
        sep_row    = " | ".join(["---"] * len(headers))
        data_rows  = [" | ".join(str(r.get(h, "")) for h in headers) for r in rows[:10]]
        table = "\n".join([header_row, sep_row, *data_rows])
        if len(rows) > 10:
            table += f"\n... ({len(rows) - 10} more rows)"
        return rows, table
    except Exception as exc:
        logger.warning("CSV parse failed: %s", exc)
        return [], f"[CSV parse failed: {exc}]"


# ── Public API ────────────────────────────────────────────────────────────────

async def parse_upload_file(upload_file: Any) -> dict:
    """
    Parse an uploaded file (FastAPI UploadFile) into a structured dict.

    Returns dict with keys:
      type        "pdf" | "image" | "csv" | "text"
      filename    original filename
      size        file size in bytes
      text        extracted / decoded text  (pdf, csv, text)
      image_data  base64 data-URI           (only for image type)
      rows        list[dict]                (only for csv type)
      pages       int                       (only for pdf type)
      content_type   MIME type from upload
    """
    filename     = upload_file.filename or "unknown"
    content_type = upload_file.content_type or "application/octet-stream"
    raw_data     = await upload_file.read()
    file_type    = _infer_type(filename, content_type)
    size         = len(raw_data)

    result: dict[str, Any] = {
        "type": file_type,
        "filename": filename,
        "size": size,
        "content_type": content_type,
    }

    if file_type == "pdf":
        text, pages = _extract_pdf_text(raw_data)
        result["text"]  = text
        result["pages"] = pages

    elif file_type == "image":
        result["image_data"] = _image_to_base64(raw_data, content_type)
        result["text"]       = f"[Image: {filename} — {size} bytes. Use image_data for vision model input.]"

    elif file_type == "csv":
        rows, table = _parse_csv(raw_data)
        result["rows"]  = rows
        result["text"]  = table

    else:  # text
        result["text"] = raw_data.decode("utf-8", errors="replace")

    logger.info("Parsed upload: %s (%s) → type=%s size=%d", filename, content_type, file_type, size)
    return result


def parse_uploaded_content_for_workflow(parsed_files: list[dict]) -> dict[str, Any]:
    """
    Merge a list of parsed file results into a flat dict suitable for
    passing as workflow inputs alongside the regular text inputs.

    Keys added to inputs:
      uploaded_text        Combined text from all text/pdf uploads
      uploaded_images      List of base64 data-URIs from image uploads
      uploaded_tables      List of markdown tables from CSV uploads
      uploaded_rows        List of list-of-dicts from CSV uploads
      uploaded_file_names  List of original filenames
    """
    texts: list[str]  = []
    images: list[str] = []
    tables: list[str] = []
    rows_list: list   = []
    filenames: list   = []

    for f in parsed_files:
        filenames.append(f.get("filename", ""))
        ft = f.get("type")
        if ft in ("pdf", "text", "csv"):
            if f.get("text"):
                texts.append(f"=== {f['filename']} ===\n{f['text']}")
        if ft == "image" and f.get("image_data"):
            images.append(f["image_data"])
        if ft == "csv":
            if f.get("text"):
                tables.append(f.get("text", ""))
            if f.get("rows"):
                rows_list.extend(f["rows"])

    return {
        "uploaded_text":       "\n\n".join(texts) if texts else "",
        "uploaded_images":     images,
        "uploaded_tables":     tables,
        "uploaded_rows":       rows_list,
        "uploaded_file_names": filenames,
    }
