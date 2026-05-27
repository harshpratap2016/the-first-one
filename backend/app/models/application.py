from datetime import datetime
from pydantic import BaseModel, Field


class ApplicationBase(BaseModel):
    job_id: str
    user_id: str
    status: str = "saved"
    notes: str | None = None


class ApplicationCreate(ApplicationBase):
    pass


class ApplicationUpdate(BaseModel):
    status: str | None = None
    notes: str | None = None


class ApplicationOut(ApplicationBase):
    id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime | None = None

    class Config:
        orm_mode = True
