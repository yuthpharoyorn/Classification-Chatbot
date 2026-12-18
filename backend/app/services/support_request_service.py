import os
import uuid
from pathlib import Path
from sqlalchemy.orm import Session
from app.database import (SupportRequest, SupportRequestUser, SupportRequestChange,
    SupportRequestChangeUser, SupportRequestAttachment, SupportRequestEvent)
from app.schemas.support_request import SupportRequestInput
from app.services.support_email_service import send_support_notification

UPLOAD_DIR = Path(os.getenv("SUPPORT_UPLOAD_DIR", "/app/private_uploads"))
MAX_ATTACHMENT_BYTES = int(os.getenv("SUPPORT_ATTACHMENT_MAX_BYTES", str(10 * 1024 * 1024)))
MAX_ATTACHMENTS = int(os.getenv("SUPPORT_MAX_ATTACHMENTS", "5"))
ALLOWED_EXTENSIONS = {x.strip().casefold() for x in os.getenv("SUPPORT_ALLOWED_EXTENSIONS", ".pdf,.png,.jpg,.jpeg,.csv,.xlsx").split(",")}

def _result(request, duplicate=False):
    email_message = "Support team notified." if request.notification_status == "SENT" else (
        "Request saved, but the support-team email notification failed. The support team was not notified." if request.notification_status == "FAILED" else "Request saved; email notification is pending.")
    return {"saved":True,"duplicate":duplicate,"support_reference":request.support_reference,
        "status":request.status,"notification_status":request.notification_status,
        "notification_error":request.notification_error,"message":email_message,
        "created_at":request.created_at}

def create_support_request(db: Session, payload: SupportRequestInput, uploaded_files: list[dict]):
    existing = db.query(SupportRequest).filter_by(idempotency_key=payload.idempotency_key).first()
    if existing:
        if existing.session_id != payload.session_id:
            raise ValueError("Idempotency key already belongs to another session")
        return _result(existing, duplicate=True)
    if len(uploaded_files) > MAX_ATTACHMENTS:
        raise ValueError(f"No more than {MAX_ATTACHMENTS} attachments are allowed")
    if len(payload.affected_users) > int(os.getenv("SUPPORT_MAX_AFFECTED_USERS", "1000")):
        raise ValueError("Too many affected users")

    request = SupportRequest(idempotency_key=payload.idempotency_key, session_id=payload.session_id,
        category=payload.category, workflow_request_id=payload.workflow_request_id,
        summary=payload.summary.strip(), description=payload.description.strip(), priority=payload.priority,
        remarks=payload.remarks, status="SUBMITTED", notification_status="PENDING")
    db.add(request)
    written_paths = []
    try:
        db.flush()
        request.support_reference = f"SR-{request.id:06d}"
        users_by_identifier = {}
        saved_users = []
        for user_input in payload.affected_users:
            user = SupportRequestUser(support_request_id=request.id,
                user_identifier=user_input.user_identifier.strip(), display_name=user_input.display_name,
                source=user_input.source)
            db.add(user); db.flush()
            users_by_identifier[user.user_identifier] = user
            saved_users.append({"user_identifier":user.user_identifier,"display_name":user.display_name})
        email_changes = []
        for item in payload.requested_changes:
            change = SupportRequestChange(support_request_id=request.id, field_name=item.field_name.strip(),
                current_value=item.current_value, requested_value=item.requested_value,
                applies_to_all=item.applies_to_all, reason=item.reason)
            db.add(change); db.flush()
            affected = list(users_by_identifier.values()) if item.applies_to_all else [users_by_identifier[x] for x in item.affected_user_ids]
            for user in affected:
                db.add(SupportRequestChangeUser(change_id=change.id, affected_user_id=user.id))
            email_changes.append({"field_name":item.field_name,"current_value":item.current_value,
                "requested_value":item.requested_value,"applies_to_all":item.applies_to_all,
                "affected_user_ids":[u.user_identifier for u in affected],"reason":item.reason})
        attachment_summaries = []
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        for uploaded in uploaded_files:
            file_id = f"{uuid.uuid4().hex}{uploaded['extension']}"
            target = UPLOAD_DIR / file_id
            target.write_bytes(uploaded["content"]); written_paths.append(target)
            db.add(SupportRequestAttachment(support_request_id=request.id,
                original_filename=uploaded["original_filename"], stored_file_id=file_id,
                content_type=uploaded["content_type"], size_bytes=len(uploaded["content"])))
            attachment_summaries.append({"original_filename":uploaded["original_filename"]})
        db.add(SupportRequestEvent(support_request_id=request.id,event_type="SUBMITTED",event_details="Support request saved"))
        db.commit()
    except Exception:
        db.rollback()
        for path in written_paths:
            path.unlink(missing_ok=True)
        raise

    try:
        send_support_notification(request,
            [{**u,"user_identifier":u["user_identifier"]} for u in saved_users], email_changes, attachment_summaries)
        request.notification_status, request.notification_error = "SENT", None
        db.add(SupportRequestEvent(support_request_id=request.id,event_type="EMAIL_SENT",event_details="Notification sent to configured support recipient"))
    except Exception as exc:
        request.notification_status = "FAILED"
        request.notification_error = str(exc)[:1000]
        db.add(SupportRequestEvent(support_request_id=request.id,event_type="EMAIL_FAILED",event_details=request.notification_error))
    db.commit(); db.refresh(request)
    return _result(request)
