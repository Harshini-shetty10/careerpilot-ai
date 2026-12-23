from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from datetime import datetime, timezone
from bson import ObjectId
from app.core.ids import object_id
from starlette.concurrency import run_in_threadpool

from app.core.deps import get_current_user
from app.core.database import resumes_collection
from app.core.config import settings
from app.services.text_extraction import extract_text
from app.services.resume_parser import parse_resume
from app.services.career_advisor import resume_profile
from app.models.resume import ResumeOut, ParsedResume

router = APIRouter(prefix="/resumes", tags=["Resumes"])


@router.post("/upload", response_model=ResumeOut, status_code=201)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    if not any((file.filename or "").lower().endswith(ext) for ext in settings.ALLOWED_RESUME_EXTENSIONS):
        raise HTTPException(status_code=400, detail="Only .pdf and .docx files are supported")

    file_bytes = await file.read(5 * 1024 * 1024 + 1)
    if len(file_bytes) > 5 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Maximum upload size is 5 MB")
    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > settings.MAX_UPLOAD_SIZE_MB:
        raise HTTPException(status_code=400, detail=f"File exceeds {settings.MAX_UPLOAD_SIZE_MB}MB limit")

    try:
        raw_text = await run_in_threadpool(extract_text, file.filename or "", file_bytes)
        if len(raw_text) > 100_000:
            raise ValueError("Document text is too long.")
        if not raw_text.strip():
            raise ValueError("No readable text found.")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not raw_text.strip():
        raise HTTPException(status_code=422, detail="Could not extract text — file may be a scanned image.")

    parsed = await run_in_threadpool(parse_resume, raw_text)

    resume_doc = {
        "user_id": current_user["_id"],
        "filename": file.filename,
        "parsed_data": parsed,
        "uploaded_at": datetime.now(timezone.utc),
    }
    result = await resumes_collection.insert_one(resume_doc)

    return ResumeOut(
        id=str(result.inserted_id),
        user_id=current_user["_id"],
        filename=file.filename,
        parsed_data=ParsedResume(**parsed),
        uploaded_at=resume_doc["uploaded_at"],
    )


@router.get("", response_model=list[ResumeOut])
async def list_resumes(current_user: dict = Depends(get_current_user)):
    cursor = resumes_collection.find({"user_id": current_user["_id"]}).sort("uploaded_at", -1)
    resumes = []
    async for doc in cursor:
        resumes.append(
            ResumeOut(
                id=str(doc["_id"]),
                user_id=doc["user_id"],
                filename=doc["filename"],
                parsed_data=ParsedResume(**doc["parsed_data"]),
                uploaded_at=doc["uploaded_at"],
            )
        )
    return resumes


@router.get("/{resume_id}", response_model=ResumeOut)
async def get_resume(resume_id: str, current_user: dict = Depends(get_current_user)):
    doc = await resumes_collection.find_one({"_id": object_id(resume_id), "user_id": current_user["_id"]})
    if not doc:
        raise HTTPException(status_code=404, detail="Resume not found")
    return ResumeOut(
        id=str(doc["_id"]),
        user_id=doc["user_id"],
        filename=doc["filename"],
        parsed_data=ParsedResume(**doc["parsed_data"]),
        uploaded_at=doc["uploaded_at"],
    )


@router.get("/{resume_id}/profile")
async def get_profile(resume_id: str, current_user: dict = Depends(get_current_user)):
    doc = await resumes_collection.find_one({"_id": object_id(resume_id), "user_id": current_user["_id"]})
    if not doc:
        raise HTTPException(status_code=404, detail="Resume not found")
    return await run_in_threadpool(resume_profile, doc["parsed_data"]["raw_text"])
