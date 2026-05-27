from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException

from backend.app.core.database import get_database
from backend.app.core.security import get_current_user
from backend.app.models.feedback import FeedbackCreate, FeedbackOut

router = APIRouter()


@router.post("/", response_model=FeedbackOut)
async def create_feedback(feedback_in: FeedbackCreate, current_user: dict = Depends(get_current_user)):
    db = get_database()
    feedback_id = str(uuid4())
    feedback = feedback_in.dict()
    feedback.update({"_id": feedback_id, "created_at": datetime.utcnow()})
    await db["feedback"].insert_one(feedback)
    return FeedbackOut(id=feedback_id, **feedback)


@router.get("/")
async def list_feedback(current_user: dict = Depends(get_current_user)):
    db = get_database()
    cursor = db["feedback"].find({"reviewer": current_user.get("email")})
    items = [item async for item in cursor]
    return {"feedback": [{"id": item["_id"], **item} for item in items]}


@router.get("/{feedback_id}", response_model=FeedbackOut)
async def get_feedback(feedback_id: str, current_user: dict = Depends(get_current_user)):
    db = get_database()
    feedback = await db["feedback"].find_one({"_id": feedback_id})
    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found")
    return FeedbackOut(id=feedback_id, **feedback)
