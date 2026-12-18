import csv
import io
import os
import re
from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.support_request import SupportRequestInput
from app.services.bulk_import_service import MAX_IMPORT_BYTES, preview_bulk_changes
from app.services.support_request_service import ALLOWED_EXTENSIONS, MAX_ATTACHMENTS, MAX_ATTACHMENT_BYTES, create_support_request

router = APIRouter(prefix="/api/support-requests", tags=["support requests"])

def _matches_file_type(extension: str, content: bytes) -> bool:
    if extension == ".pdf": return content.startswith(b"%PDF-")
    if extension == ".png": return content.startswith(b"\x89PNG\r\n\x1a\n")
    if extension in {".jpg", ".jpeg"}: return content.startswith(b"\xff\xd8\xff")
    if extension == ".xlsx": return content.startswith(b"PK\x03\x04")
    if extension == ".csv":
        try: return b"\x00" not in content and content.decode("utf-8-sig") is not None
        except UnicodeDecodeError: return False
    return False

@router.get("/bulk-template.csv")
def bulk_template():
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(["User ID", "Field to change", "Current value", "Requested new value", "Reason / explanation"])
    writer.writerow(["U001", "Branch", "Phnom Penh", "Siem Reap", "Correct the branch recorded on the profile"])
    return StreamingResponse(iter([output.getvalue()]), media_type="text/csv",
        headers={"Content-Disposition":"attachment; filename=affected-users-template.csv"})

@router.get("/limits")
def request_limits():
    return {"max_attachments":MAX_ATTACHMENTS,"max_attachment_bytes":MAX_ATTACHMENT_BYTES,
        "max_total_attachment_bytes":int(os.getenv("SUPPORT_MAX_TOTAL_ATTACHMENT_BYTES", str(25 * 1024 * 1024))),
        "max_users":int(os.getenv("SUPPORT_MAX_AFFECTED_USERS", "1000")),"max_bulk_bytes":MAX_IMPORT_BYTES,
        "max_bulk_rows":int(os.getenv("SUPPORT_MAX_AFFECTED_USERS", "1000")),"allowed_extensions":sorted(ALLOWED_EXTENSIONS)}

@router.post("/bulk-preview")
async def bulk_preview(file: UploadFile = File(...)):
    filename = Path((file.filename or "upload.csv").replace("\\", "/")).name
    if Path(filename).suffix.casefold() not in {".csv", ".xlsx"}:
        raise HTTPException(400, "Upload a CSV or XLSX bulk file")
    content = await file.read(MAX_IMPORT_BYTES + 1)
    if len(content) > MAX_IMPORT_BYTES:
        raise HTTPException(413, "Bulk file is too large")
    try:
        return preview_bulk_changes(filename, content)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc

@router.post("")
async def submit_support_request(payload: str = Form(...), attachments: list[UploadFile] = File(default=[]), db: Session = Depends(get_db)):
    try:
        data = SupportRequestInput.model_validate_json(payload)
    except ValidationError as exc:
        raise HTTPException(422, detail=exc.errors(include_url=False)) from exc
    if len(attachments) > MAX_ATTACHMENTS:
        raise HTTPException(413, f"No more than {MAX_ATTACHMENTS} attachments are allowed")
    if not data.confirmed:
        raise HTTPException(400, "Explicit confirmation is required before submitting a support request")
    prepared = []
    total_bytes = 0
    for upload in attachments:
        filename = Path((upload.filename or "attachment").replace("\\", "/")).name
        filename = re.sub(r"[\x00-\x1f\x7f]", "_", filename).strip(" .") or "attachment"
        extension = Path(filename).suffix.casefold()
        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(415, f"File type is not allowed: {filename}")
        content = await upload.read(MAX_ATTACHMENT_BYTES + 1)
        if not content:
            raise HTTPException(422, f"Attachment is empty: {filename}")
        if len(content) > MAX_ATTACHMENT_BYTES:
            raise HTTPException(413, f"Attachment exceeds the {MAX_ATTACHMENT_BYTES // (1024*1024)} MB limit: {filename}")
        if not _matches_file_type(extension, content):
            raise HTTPException(415, f"File content does not match the selected type: {filename}")
        total_bytes += len(content)
        if total_bytes > int(os.getenv("SUPPORT_MAX_TOTAL_ATTACHMENT_BYTES", str(25 * 1024 * 1024))):
            raise HTTPException(413, "Combined attachments exceed the configured size limit")
        mime = upload.content_type or "application/octet-stream"
        prepared.append({"original_filename":filename[:255],"extension":extension,
            "content_type":mime[:150],"content":content})
    try:
        result = create_support_request(db, data, prepared)
        return result
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc
    except Exception as exc:
        db.rollback()
        raise HTTPException(500, "The support request could not be saved") from exc
