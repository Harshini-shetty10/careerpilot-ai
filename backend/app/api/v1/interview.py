from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from datetime import datetime, timezone
from bson import ObjectId
from app.core.ids import object_id

from app.core.deps import get_current_user
from app.core.database import analyses_collection, interview_history_collection
from app.services.interview_service import generate_interview_questions

router = APIRouter(prefix="/interview", tags=["Interview Preparation"])


class InterviewRequest(BaseModel):
    analysis_id: str
    target_company: str | None = None
    categories: list[str] | None = None


@router.post("/generate")
async def generate_questions(payload: InterviewRequest, current_user: dict = Depends(get_current_user)):
    analysis = await analyses_collection.find_one(
        {"_id": object_id(payload.analysis_id), "user_id": current_user["_id"]}
    )
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    questions, source = await generate_interview_questions(
        matched_skills=analysis["matched_skills"],
        missing_skills=analysis["missing_skills"],
        target_company=payload.target_company,
        categories=payload.categories,
    )

    history_doc = {
        "user_id": current_user["_id"],
        "analysis_id": payload.analysis_id,
        "target_company": payload.target_company,
        "questions": questions,
        "source": source,
        "created_at": datetime.now(timezone.utc),
    }
    result = await interview_history_collection.insert_one(history_doc)

    return {"id": str(result.inserted_id), "questions": questions, "source": source}


@router.get("/history")
async def get_interview_history(current_user: dict = Depends(get_current_user)):
    cursor = interview_history_collection.find({"user_id": current_user["_id"]}).sort("created_at", -1)
    results = []
    async for doc in cursor:
        doc["id"] = str(doc.pop("_id"))
        results.append(doc)
    return results
