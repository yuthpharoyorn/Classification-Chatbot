from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import re
import json
from app.database import get_db, ChatMessage, ChatSession, SupportTicket
from app.schemas.chat import ChatRequest
from app.services.chatbot_service import respond

router = APIRouter(prefix="/api/chat", tags=["chat"])

@router.post("")
def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    return respond(db, payload.session_id, payload.message.strip(), payload.language)

@router.get("/history/{session_id}")
def history(session_id: str, db: Session = Depends(get_db)):
    if len(session_id) > 100:
        raise HTTPException(400, "Invalid session id")
    rows = db.query(ChatMessage).filter_by(session_id=session_id).order_by(ChatMessage.id.asc()).all()
    session = db.get(ChatSession, session_id)
    workflow_data = json.loads(session.workflow_data or "{}") if session and session.workflow else {}
    active_step = workflow_data.get("step")
    history = []
    for row in rows:
        ticket = None
        match = re.search(r"SUP-\d{6,}", row.response) if row.status == "ticket_created" else None
        if match:
            saved_ticket = db.query(SupportTicket).filter_by(session_id=session_id, ticket_reference=match.group(0)).first()
            if saved_ticket:
                ticket = {"reference":saved_ticket.ticket_reference,"status":saved_ticket.status,
                    "issue_category":saved_ticket.issue_category,"module_name":saved_ticket.module_name,
                    "description":saved_ticket.description,"created_at":saved_ticket.created_at}
        history.append({"id":row.id,"message":row.message,"intent":row.predicted_intent,
            "confidence":row.confidence,"response":row.response,"language":row.language,"status":row.status,
            "created_at":row.created_at,"ticket":ticket,
            "workflow_step":active_step if row is rows[-1] and session and session.workflow == "support" else None})
    return {"session_id": session_id, "messages": history}
