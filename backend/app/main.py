"""
CareerPilot AI — FastAPI entrypoint.
Run locally: uvicorn app.main:app --reload
"""
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pymongo.errors import PyMongoError
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import ping_database, users_collection
from app.api.v1 import auth, resumes, job_descriptions, analysis, interview, dashboard

@asynccontextmanager
async def lifespan(app):
    if settings.ENV == "production" and (len(settings.SECRET_KEY) < 32 or settings.SECRET_KEY == "change-this-in-production"):
        raise RuntimeError("Configure a unique SECRET_KEY of at least 32 characters")
    await users_collection.create_index("email", unique=True)
    yield

app = FastAPI(
    lifespan=lifespan,
    title=settings.APP_NAME,
    description="AI Resume Screening • ATS Analyzer • Interview Preparation",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix=settings.API_V1_PREFIX)
app.include_router(resumes.router, prefix=settings.API_V1_PREFIX)
app.include_router(job_descriptions.router, prefix=settings.API_V1_PREFIX)
app.include_router(analysis.router, prefix=settings.API_V1_PREFIX)
app.include_router(interview.router, prefix=settings.API_V1_PREFIX)
app.include_router(dashboard.router, prefix=settings.API_V1_PREFIX)


@app.exception_handler(PyMongoError)
async def database_error(request, exc):
    return JSONResponse(status_code=503, content={"detail": "Database is temporarily unavailable."})

@app.get("/health")
async def health_check():
    try:
        await ping_database()
        return {"status": "ok", "database": "connected"}
    except Exception:
        return JSONResponse(status_code=503, content={"status": "unavailable", "database": "disconnected"})

static_dir = Path(__file__).resolve().parent / "static"
if (static_dir / "index.html").is_file():
    app.mount("/assets", StaticFiles(directory=static_dir / "assets"), name="assets")

@app.get("/{path:path}", include_in_schema=False)
async def frontend(path: str):
    if path.startswith("api/"):
        raise HTTPException(404, "API endpoint not found")
    if (static_dir / "index.html").is_file():
        return FileResponse(static_dir / "index.html")
    if not path:
        return {"message": "CareerPilot AI API is running", "docs": "/docs"}
    raise HTTPException(404, "Not found")
