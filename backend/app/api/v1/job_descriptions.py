from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Form
from datetime import datetime, timezone
from bson import ObjectId
from starlette.concurrency import run_in_threadpool
from typing import Optional

from app.core.deps import get_current_user
from app.core.database import job_descriptions_collection
from app.services.text_extraction import extract_text
from app.services.skills_taxonomy import extract_skills_from_text
from app.models.resume import JobDescriptionOut

router = APIRouter(prefix="/job-descriptions", tags=["Job Descriptions"])


@router.post("/text", response_model=JobDescriptionOut, status_code=201)
async def submit_jd_text(
    raw_text: str = Form(...),
    title: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user),
):
    if len(raw_text) > 100_000:
        raise HTTPException(status_code=400, detail="Job description is too long")
    if not raw_text.strip():
        raise HTTPException(status_code=400, detail="Job description text cannot be empty")

    doc = {
        "user_id": current_user["_id"],
        "title": title,
        "raw_text": raw_text,
        "extracted_skills": extract_skills_from_text(raw_text),
        "created_at": datetime.now(timezone.utc),
    }
    result = await job_descriptions_collection.insert_one(doc)
    return JobDescriptionOut(id=str(result.inserted_id), **{**doc, "user_id": current_user["_id"]})


@router.post("/upload", response_model=JobDescriptionOut, status_code=201)
async def upload_jd_file(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user),
):
    file_bytes = await file.read(5 * 1024 * 1024 + 1)
    if len(file_bytes) > 5 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Maximum upload size is 5 MB")
    try:
        raw_text = await run_in_threadpool(extract_text, file.filename or "", file_bytes)
        if len(raw_text) > 100_000:
            raise ValueError("Document text is too long.")
        if not raw_text.strip():
            raise ValueError("No readable text found.")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    doc = {
        "user_id": current_user["_id"],
        "title": title,
        "raw_text": raw_text,
        "extracted_skills": extract_skills_from_text(raw_text),
        "created_at": datetime.now(timezone.utc),
    }
    result = await job_descriptions_collection.insert_one(doc)
    return JobDescriptionOut(id=str(result.inserted_id), **{**doc, "user_id": current_user["_id"]})


@router.get("", response_model=list[JobDescriptionOut])
async def list_job_descriptions(current_user: dict = Depends(get_current_user)):
    cursor = job_descriptions_collection.find({"user_id": current_user["_id"]}).sort("created_at", -1)
    results = []
    async for doc in cursor:
        results.append(JobDescriptionOut(id=str(doc["_id"]), **{k: v for k, v in doc.items() if k != "_id"}))
    return results
