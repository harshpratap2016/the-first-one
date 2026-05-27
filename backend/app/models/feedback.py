from datetime import datetime
from pydantic import BaseModel, Field


class FeedbackBase(BaseModel):
    application_id: str
    job_id: str
    reviewer: str | None = None
    text: str
    rating: int | None = Field(None, ge=1, le=5)


class FeedbackCreate(FeedbackBase):
    pass


class FeedbackOut(FeedbackBase):
    id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        orm_mode = True
