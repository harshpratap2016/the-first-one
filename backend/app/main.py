import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.app.core.config import settings
from backend.app.core.database import init_db
from backend.app.routers import auth, profile, jobs, applications, feedback

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting backend with settings: %s", settings.dict(exclude={"jwt_secret_key", "emergent_llm_key"}))
    await init_db()
    yield


app = FastAPI(title="Harsh Apply Backend", lifespan=lifespan)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(profile.router, prefix="/api/profiles", tags=["profiles"])
app.include_router(jobs.router, prefix="/api/jobs", tags=["jobs"])
app.include_router(applications.router, prefix="/api/applications", tags=["applications"])
app.include_router(feedback.router, prefix="/api/feedback", tags=["feedback"])


@app.get("/healthz")
async def healthz() -> dict:
    return {"status": "ok"}
