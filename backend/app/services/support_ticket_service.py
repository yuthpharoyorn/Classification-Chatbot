from sqlalchemy.orm import Session
from app.database import SupportTicket

def create_ticket(db: Session, session_id: str, category: str, module: str, description: str) -> SupportTicket:
    ticket = SupportTicket(ticket_reference=None, session_id=session_id,
        issue_category=category[:100], module_name=module[:150], description=description[:2000], status="OPEN")
    db.add(ticket)
    db.flush()
    ticket.ticket_reference = f"SUP-{ticket.id:06d}"
    db.commit()
    db.refresh(ticket)
    return ticket
