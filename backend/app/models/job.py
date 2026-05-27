from datetime import datetime
from pydantic import BaseModel, Field


class JobBase(BaseModel):
    title: str
    company: str
    location: str | None = None
    description: str | None = None
    requirements: list[str] = Field(default_factory=list)
    remote: bool = False
    salary_range: str | None = None


class JobCreate(JobBase):
    pass


class JobUpdate(JobBase):
    pass


class JobOut(JobBase):
    id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime | None = None

    class Config:
        orm_mode = True
