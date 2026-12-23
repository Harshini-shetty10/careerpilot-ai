from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timezone
from bson import ObjectId
from app.core.ids import object_id
from starlette.concurrency import run_in_threadpool

from app.core.deps import get_current_user
from app.core.database import resumes_collection, job_descriptions_collection, analyses_collection
from app.services.ats_engine import analyze_resume_against_jd
from app.services.career_advisor import customize_resume, export_resume_docx
from app.services.resume_parser import parse_resume
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from app.models.resume import ATSAnalysisRequest, ATSAnalysisResult

router = APIRouter(prefix="/analysis", tags=["ATS Analysis"])


@router.post("/run", response_model=ATSAnalysisResult, status_code=201)
async def run_analysis(payload: ATSAnalysisRequest, current_user: dict = Depends(get_current_user)):
    resume = await resumes_collection.find_one(
        {"_id": object_id(payload.resume_id), "user_id": current_user["_id"]}
    )
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    jd = await job_descriptions_collection.find_one(
        {"_id": object_id(payload.job_description_id), "user_id": current_user["_id"]}
    )
    if not jd:
        raise HTTPException(status_code=404, detail="Job description not found")

    result = await run_in_threadpool(analyze_resume_against_jd, resume["parsed_data"], jd["raw_text"])

    analysis_doc = {
        "user_id": current_user["_id"],
        "resume_id": payload.resume_id,
        "job_title": jd.get("title"),
        "job_description_id": payload.job_description_id,
        **result,
        "created_at": datetime.now(timezone.utc),
    }
    inserted = await analyses_collection.insert_one(analysis_doc)

    return ATSAnalysisResult(
        id=str(inserted.inserted_id),
        job_title=jd.get("title"),
        resume_id=payload.resume_id,
        job_description_id=payload.job_description_id,
        overall_score=result["overall_score"],
        skill_match_score=result["skill_match_score"],
        keyword_match_score=result["keyword_match_score"],
        semantic_similarity_score=result["semantic_similarity_score"],
        education_match_score=result["education_match_score"],
        matched_skills=result["matched_skills"],
        missing_skills=result["missing_skills"],
        priority_skills=result["priority_skills"],
        weaknesses=result["weaknesses"],
        suggestions=result["suggestions"],
        created_at=analysis_doc["created_at"],
    )


@router.get("/history", response_model=list[ATSAnalysisResult])
async def get_analysis_history(current_user: dict = Depends(get_current_user)):
    cursor = analyses_collection.find({"user_id": current_user["_id"]}).sort("created_at", -1)
    results = []
    async for doc in cursor:
        results.append(
            ATSAnalysisResult(
                id=str(doc["_id"]),
                job_title=doc.get("job_title"),
                resume_id=doc["resume_id"],
                job_description_id=doc["job_description_id"],
                overall_score=doc["overall_score"],
                skill_match_score=doc["skill_match_score"],
                keyword_match_score=doc["keyword_match_score"],
                semantic_similarity_score=doc["semantic_similarity_score"],
                education_match_score=doc["education_match_score"],
                matched_skills=doc["matched_skills"],
                missing_skills=doc["missing_skills"],
                priority_skills=doc["priority_skills"],
                weaknesses=doc["weaknesses"],
                suggestions=doc["suggestions"],
                created_at=doc["created_at"],
            )
        )
    return results


@router.get("/{analysis_id}", response_model=ATSAnalysisResult)
async def get_analysis(analysis_id: str, current_user: dict = Depends(get_current_user)):
    doc = await analyses_collection.find_one({"_id": object_id(analysis_id), "user_id": current_user["_id"]})
    if not doc:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return ATSAnalysisResult(
        id=str(doc["_id"]),
        job_title=doc.get("job_title"),
        resume_id=doc["resume_id"],
        job_description_id=doc["job_description_id"],
        overall_score=doc["overall_score"],
        skill_match_score=doc["skill_match_score"],
        keyword_match_score=doc["keyword_match_score"],
        semantic_similarity_score=doc["semantic_similarity_score"],
        education_match_score=doc["education_match_score"],
        matched_skills=doc["matched_skills"],
        missing_skills=doc["missing_skills"],
        priority_skills=doc["priority_skills"],
        weaknesses=doc["weaknesses"],
        suggestions=doc["suggestions"],
        created_at=doc["created_at"],
    )


class ResumeDraft(BaseModel):
    text: str = Field(min_length=1, max_length=110000)

async def get_owned_analysis_data(analysis_id, user_id):
    analysis = await analyses_collection.find_one({"_id":object_id(analysis_id),"user_id":user_id})
    if not analysis:
        raise HTTPException(404, "Analysis not found")
    resume = await resumes_collection.find_one({"_id":object_id(analysis["resume_id"]),"user_id":user_id})
    jd = await job_descriptions_collection.find_one({"_id":object_id(analysis["job_description_id"]),"user_id":user_id})
    if not resume or not jd:
        raise HTTPException(404, "Resume or job description not found")
    return analysis, resume, jd

@router.get("/{analysis_id}/customize")
async def get_customized_resume(analysis_id: str, current_user: dict = Depends(get_current_user)):
    analysis, resume, jd = await get_owned_analysis_data(analysis_id,current_user["_id"])
    return await run_in_threadpool(customize_resume, resume["parsed_data"]["raw_text"], jd["raw_text"], jd.get("title"), analysis)

@router.post("/{analysis_id}/recheck")
async def recheck_draft(analysis_id: str, payload: ResumeDraft, current_user: dict = Depends(get_current_user)):
    analysis, resume, jd = await get_owned_analysis_data(analysis_id,current_user["_id"])
    parsed = await run_in_threadpool(parse_resume,payload.text)
    result = await run_in_threadpool(analyze_resume_against_jd,parsed,jd["raw_text"])
    original = await run_in_threadpool(analyze_resume_against_jd,resume["parsed_data"],jd["raw_text"])
    return {"original_score":original["overall_score"],"draft_score":result["overall_score"],"matched_skills":result["matched_skills"],"missing_skills":result["missing_skills"]}

@router.post("/{analysis_id}/export")
async def export_draft(analysis_id: str, payload: ResumeDraft, current_user: dict = Depends(get_current_user)):
    await get_owned_analysis_data(analysis_id,current_user["_id"])
    doc = await run_in_threadpool(export_resume_docx,payload.text)
    return StreamingResponse(doc, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",headers={"Content-Disposition":'attachment; filename="tailored-resume.docx"'})
