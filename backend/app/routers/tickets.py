from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db, SupportTicket
from app.schemas.chat import TicketRequest
from app.services.support_ticket_service import create_ticket

router = APIRouter(prefix="/api/support-tickets", tags=["support tickets"])

@router.post("")
def create(payload: TicketRequest, db: Session = Depends(get_db)):
    if not payload.confirmed:
        raise HTTPException(400, "Explicit confirmation is required before creating a ticket")
    ticket = create_ticket(db, payload.session_id, payload.issue_category, payload.module_name, payload.description)
    return {"ticket_reference":ticket.ticket_reference,"status":ticket.status,"created_at":ticket.created_at}

@router.get("/{reference}")
def get_ticket(reference: str, session_id: str = Query(min_length=1, max_length=100), db: Session = Depends(get_db)):
    ticket = db.query(SupportTicket).filter_by(ticket_reference=reference.upper(), session_id=session_id).first()
    if not ticket:
        raise HTTPException(404, "Support ticket not found")
    return {"ticket_reference":ticket.ticket_reference,"issue_category":ticket.issue_category,
            "module_name":ticket.module_name,"description":ticket.description,"status":ticket.status,
            "created_at":ticket.created_at}
