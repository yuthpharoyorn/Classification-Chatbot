from typing import Literal
from pydantic import BaseModel, Field, model_validator

SupportCategory = Literal["workflow_request", "direct_user_modification", "system_access", "technical_issue"]

class AffectedUserInput(BaseModel):
    user_identifier: str = Field(min_length=1, max_length=150)
    display_name: str | None = Field(default=None, max_length=200)
    source: Literal["manual", "imported"] = "manual"

class RequestedChangeInput(BaseModel):
    field_name: str = Field(min_length=1, max_length=200)
    current_value: str | None = Field(default=None, max_length=4000)
    requested_value: str | None = Field(default=None, max_length=4000)
    applies_to_all: bool = False
    affected_user_ids: list[str] = Field(default_factory=list, max_length=10000)
    reason: str | None = Field(default=None, max_length=4000)

    @model_validator(mode="after")
    def change_has_detail(self):
        if not (self.requested_value or "").strip() and not (self.reason or "").strip():
            raise ValueError("Each requested change needs a new value or an explanation")
        if not self.applies_to_all and not self.affected_user_ids:
            raise ValueError("Select affected users for each change")
        return self

class SupportRequestInput(BaseModel):
    idempotency_key: str = Field(min_length=8, max_length=100)
    session_id: str = Field(min_length=1, max_length=100)
    confirmed: bool = False
    category: SupportCategory
    workflow_request_id: str | None = Field(default=None, max_length=150)
    summary: str = Field(min_length=3, max_length=250)
    description: str = Field(min_length=5, max_length=10000)
    priority: str | None = Field(default=None, max_length=50)
    remarks: str | None = Field(default=None, max_length=5000)
    affected_users: list[AffectedUserInput] = Field(default_factory=list, max_length=10000)
    requested_changes: list[RequestedChangeInput] = Field(default_factory=list, max_length=10000)

    @model_validator(mode="after")
    def validate_request_scope(self):
        if self.category == "workflow_request" and not (self.workflow_request_id or "").strip():
            raise ValueError("A workflow request ID is required for workflow request changes")
        if self.category in {"workflow_request", "direct_user_modification"} and not self.affected_users:
            raise ValueError("Add at least one affected user")
        if self.category != "technical_issue" and not self.requested_changes:
            raise ValueError("Add at least one requested change")
        identifiers = [u.user_identifier.strip() for u in self.affected_users]
        if len(set(identifiers)) != len(identifiers):
            raise ValueError("Affected user IDs must be unique")
        known = set(identifiers)
        for change in self.requested_changes:
            if not change.applies_to_all and not set(change.affected_user_ids).issubset(known):
                raise ValueError("A change references a user who is not in the affected-user list")
        return self

class BulkChangeRow(BaseModel):
    user_identifier: str = Field(min_length=1, max_length=150)
    field_name: str = Field(min_length=1, max_length=200)
    current_value: str | None = Field(default=None, max_length=4000)
    requested_value: str | None = Field(default=None, max_length=4000)
