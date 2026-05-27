from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException

from backend.app.core.database import get_database
from backend.app.core.security import get_current_user
from backend.app.models.application import ApplicationCreate, ApplicationOut, ApplicationUpdate

router = APIRouter()


@router.post("/", response_model=ApplicationOut)
async def create_application(application_in: ApplicationCreate, current_user: dict = Depends(get_current_user)):
    db = get_database()
    application_id = str(uuid4())
    application = application_in.dict()
    application.update({"_id": application_id, "created_at": datetime.utcnow(), "updated_at": None})
    await db["applications"].insert_one(application)
    return ApplicationOut(id=application_id, **application)


@router.get("/")
async def list_applications(current_user: dict = Depends(get_current_user)):
    db = get_database()
    cursor = db["applications"].find({"user_id": current_user["_id"]})
    items = [application async for application in cursor]
    return {"applications": [{"id": item["_id"], **item} for item in items]}


@router.put("/{application_id}", response_model=ApplicationOut)
async def update_application(application_id: str, application_in: ApplicationUpdate, current_user: dict = Depends(get_current_user)):
    db = get_database()
    update_data = application_in.dict(exclude_unset=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No update fields provided")
    update_data["updated_at"] = datetime.utcnow()
    application = await db["applications"].find_one_and_update(
        {"_id": application_id, "user_id": current_user["_id"]},
        {"$set": update_data},
        return_document=True,
    )
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    return ApplicationOut(id=application_id, **application)
