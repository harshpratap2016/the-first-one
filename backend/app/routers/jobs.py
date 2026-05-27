from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException

from backend.app.core.database import get_database
from backend.app.core.security import get_current_user
from backend.app.models.job import JobCreate, JobOut, JobUpdate
from backend.app.services.ai_service import AIService

router = APIRouter()
service = AIService()


@router.post("/", response_model=JobOut)
async def create_job(job_in: JobCreate, current_user: dict = Depends(get_current_user)):
    db = get_database()
    job_id = str(uuid4())
    job = job_in.dict()
    job.update({"_id": job_id, "created_at": datetime.utcnow(), "updated_at": None, "owner_id": current_user["_id"]})
    await db["jobs"].insert_one(job)
    return JobOut(id=job_id, **job_in.dict())


@router.get("/{job_id}", response_model=JobOut)
async def get_job(job_id: str, current_user: dict = Depends(get_current_user)):
    db = get_database()
    job = await db["jobs"].find_one({"_id": job_id, "owner_id": current_user["_id"]})
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobOut(id=job_id, **job)


@router.put("/{job_id}", response_model=JobOut)
async def update_job(job_id: str, job_in: JobUpdate, current_user: dict = Depends(get_current_user)):
    db = get_database()
    update_data = job_in.dict(exclude_unset=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No update data provided")
    update_data["updated_at"] = datetime.utcnow()
    job = await db["jobs"].find_one_and_update(
        {"_id": job_id, "owner_id": current_user["_id"]},
        {"$set": update_data},
        return_document=True,
    )
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobOut(id=job_id, **job)


@router.delete("/{job_id}")
async def delete_job(job_id: str, current_user: dict = Depends(get_current_user)):
    db = get_database()
    result = await db["jobs"].delete_one({"_id": job_id, "owner_id": current_user["_id"]})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Job not found")
    return {"deleted": True}


@router.post("/analyze")
async def analyze_job(job: dict, current_user: dict = Depends(get_current_user)):
    profile = await get_database()["profiles"].find_one({"user_id": current_user["_id"]})
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    result = await service.analyze_job(profile, job)
    return result
