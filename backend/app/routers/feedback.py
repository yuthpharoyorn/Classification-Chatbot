from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db, ChatMessage, UserFeedback
from app.schemas.chat import FeedbackRequest

router = APIRouter(prefix="/api/feedback", tags=["feedback"])

@router.post("")
def feedback(payload: FeedbackRequest, db: Session = Depends(get_db)):
    if not db.get(ChatMessage, payload.message_id):
        raise HTTPException(404, "Chat message not found")
    row = UserFeedback(message_id=payload.message_id, is_helpful=payload.is_helpful, comment=payload.comment)
    db.add(row); db.commit()
    return {"saved": True}
