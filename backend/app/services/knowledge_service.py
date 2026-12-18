from sqlalchemy.orm import Session
from app.database import SupportKnowledge, SupportIntent

def get_answer(db: Session, intent_code: str, language: str) -> str | None:
    row = (db.query(SupportKnowledge).join(SupportIntent)
           .filter(SupportIntent.intent_code == intent_code, SupportKnowledge.language == language).first())
    if not row and language != "en":
        row = (db.query(SupportKnowledge).join(SupportIntent)
               .filter(SupportIntent.intent_code == intent_code, SupportKnowledge.language == "en").first())
    return row.answer if row else None
