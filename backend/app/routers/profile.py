from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status

from backend.app.core.database import get_database
from backend.app.core.security import get_current_user
from backend.app.models.profile import ProfileCreate, ProfileOut, ProfileUpdate

router = APIRouter()


@router.post("/", response_model=ProfileOut)
async def create_profile(profile_in: ProfileCreate, current_user: dict = Depends(get_current_user)):
    db = get_database()
    profile_id = str(uuid4())
    profile = profile_in.dict()
    profile.update({"_id": profile_id, "user_id": current_user["_id"], "created_at": datetime.utcnow(), "updated_at": None})
    await db["profiles"].insert_one(profile)
    return ProfileOut(id=profile_id, user_id=current_user["_id"], **profile_in.dict())


@router.get("/me", response_model=ProfileOut)
async def read_profile(current_user: dict = Depends(get_current_user)):
    db = get_database()
    profile = await db["profiles"].find_one({"user_id": current_user["_id"]})
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found")
    return ProfileOut(id=profile["_id"], user_id=profile["user_id"], **profile)


@router.put("/me", response_model=ProfileOut)
async def update_profile(profile_in: ProfileUpdate, current_user: dict = Depends(get_current_user)):
    db = get_database()
    update_data = profile_in.dict(exclude_unset=True)
    if not update_data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No profile fields provided")
    update_data["updated_at"] = datetime.utcnow()
    result = await db["profiles"].find_one_and_update(
        {"user_id": current_user["_id"]}, {"$set": update_data}, return_document=True
    )
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found")
    return ProfileOut(id=result["_id"], user_id=result["user_id"], **result)


@router.delete("/me")
async def delete_profile(current_user: dict = Depends(get_current_user)):
    db = get_database()
    delete_result = await db["profiles"].delete_one({"user_id": current_user["_id"]})
    if delete_result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profile not found")
    return {"deleted": True}
