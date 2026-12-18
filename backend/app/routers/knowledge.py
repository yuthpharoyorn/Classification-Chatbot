from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db, SupportKnowledge, SupportIntent

router = APIRouter(prefix="/api/knowledge", tags=["knowledge"])

@router.get("")
def list_knowledge(db: Session = Depends(get_db)):
    rows = db.query(SupportKnowledge, SupportIntent.intent_code).join(SupportIntent).order_by(SupportIntent.intent_code, SupportKnowledge.language).all()
    return [{"intent_code": intent, "language": row.language, "category": row.category, "answer": row.answer} for row, intent in rows]
