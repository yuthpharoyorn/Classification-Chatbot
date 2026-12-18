from pydantic import BaseModel, Field

class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=4000)
    language: str | None = None

class FeedbackRequest(BaseModel):
    message_id: int
    is_helpful: bool
    comment: str | None = Field(default=None, max_length=2000)

class TicketRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=100)
    issue_category: str = Field(min_length=1, max_length=100)
    module_name: str = Field(min_length=1, max_length=150)
    description: str = Field(min_length=1, max_length=2000)
    confirmed: bool = False
