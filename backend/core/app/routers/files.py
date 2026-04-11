"""
app/routers/files.py — Multi-modal file upload endpoint.

POST /api/files/upload
  Accepts one or more files (multipart/form-data).
  Returns parsed content ready to merge into execution inputs.
  Supports: PDF, images (PNG/JPEG/DICOM), CSV, plain text.

POST /api/files/upload-and-run
  Upload files + specify workflow_id; executes the workflow with
  file content merged into inputs.
"""

import logging
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from app.auth import get_current_user
from app.database import get_db
from app.models import User, Workflow, Execution, ExecutionStatus
from app.input_parser import parse_upload_file, parse_uploaded_content_for_workflow
from app.pipeline_executor import execute_pipeline
from datetime import datetime
import json

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/files", tags=["files"])

# Max file size: 50 MB
MAX_FILE_SIZE = 50 * 1024 * 1024


@router.post("/upload")
async def upload_files(
    files: list[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
):
    """
    Parse one or more uploaded files and return their extracted content.
    
    Supported input types:
    - **PDF** (.pdf) — Full text extraction from all pages
    - **Images** (.png, .jpg, .jpeg, .gif, .webp, .bmp, .tiff, .dcm) — Base64-encoded for vision models
    - **CSV / TSV** (.csv, .tsv) — Parsed rows as JSON + Markdown table preview
    - **Text** (.txt, .md, .html) — Plain UTF-8 text
    
    The returned `merged` field can be passed directly as workflow execution inputs.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")

    parsed = []
    for f in files:
        # Size check
        content = await f.read()
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File '{f.filename}' exceeds 50 MB limit"
            )
        # Rewind and re-wrap so parse_upload_file can read it
        f.file.seek(0)
        result = await parse_upload_file(f)
        parsed.append(result)

    merged = parse_uploaded_content_for_workflow(parsed)

    return {
        "files": [
            {
                "filename":     p["filename"],
                "type":         p["type"],
                "size":         p["size"],
                "content_type": p["content_type"],
                "pages":        p.get("pages"),
                "text_preview": (p.get("text") or "")[:500],
                "has_image":    bool(p.get("image_data")),
                "row_count":    len(p.get("rows") or []),
            }
            for p in parsed
        ],
        "merged": merged,
    }


@router.post("/upload-and-run", status_code=201)
async def upload_and_run(
    files: list[UploadFile] = File(...),
    workflow_id: str = Form(...),
    extra_inputs: str = Form(default="{}"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Upload files and immediately run a workflow with the parsed content merged
    into the execution inputs.

    - **files**: One or more files (PDF, image, CSV, text)
    - **workflow_id**: UUID of the workflow to execute
    - **extra_inputs**: Optional JSON string with additional text inputs
    
    The workflow receives these merged inputs:
    - `uploaded_text` — extracted text from PDF/text/CSV files  
    - `uploaded_images` — list of base64-encoded image data-URIs
    - `uploaded_tables` — markdown table previews from CSV files
    - `uploaded_rows` — raw CSV rows as list-of-dicts
    - Plus any fields from `extra_inputs`
    """
    # Validate workflow
    result = await db.execute(select(Workflow).where(Workflow.id == workflow_id))
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")

    # Parse files
    parsed = []
    for f in files:
        content = await f.read()
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(status_code=413, detail=f"File '{f.filename}' exceeds 50 MB limit")
        f.file.seek(0)
        parsed_file = await parse_upload_file(f)
        parsed.append(parsed_file)

    # Merge with extra inputs
    try:
        base_inputs = json.loads(extra_inputs)
    except json.JSONDecodeError:
        base_inputs = {}
    
    file_inputs = parse_uploaded_content_for_workflow(parsed)
    merged_inputs = {**base_inputs, **file_inputs}
    # Add file summary to inputs for LLM context
    if file_inputs.get("uploaded_text"):
        merged_inputs["clinical_note"] = merged_inputs.get("clinical_note", "") + "\n\n" + file_inputs["uploaded_text"]
    if file_inputs.get("uploaded_images"):
        merged_inputs["image_count"] = len(file_inputs["uploaded_images"])

    # Create execution record
    execution = Execution(
        workflow_id=workflow_id,
        triggered_by=current_user.id,
        status=ExecutionStatus.QUEUED,
        inputs=merged_inputs,
    )
    db.add(execution)
    workflow.execution_count = (workflow.execution_count or 0) + 1
    await db.flush()
    await db.refresh(execution)

    execution.status = ExecutionStatus.RUNNING
    execution.started_at = datetime.utcnow()
    await db.flush()

    try:
        pipeline_result = await execute_pipeline(workflow.definition or {}, merged_inputs)
        execution.status = ExecutionStatus.SUCCESS
        execution.outputs = pipeline_result
        execution.logs = pipeline_result.get("execution_log", [])
    except Exception as exc:
        logger.exception("Pipeline failed for execution %s", execution.id)
        execution.status = ExecutionStatus.FAILED
        execution.outputs = {"error": str(exc)}
        execution.logs = [str(exc)]

    execution.completed_at = datetime.utcnow()
    if execution.started_at:
        execution.duration_seconds = (
            execution.completed_at - execution.started_at
        ).total_seconds()

    await db.commit()
    await db.refresh(execution)

    return {
        "execution_id": str(execution.id),
        "status": execution.status.value,
        "workflow_id": workflow_id,
        "files_processed": [
            {"filename": p["filename"], "type": p["type"], "size": p["size"]}
            for p in parsed
        ],
        "inputs_merged": list(merged_inputs.keys()),
        "outputs": execution.outputs,
        "duration_seconds": execution.duration_seconds,
    }
