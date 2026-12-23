from fastapi import APIRouter, Depends
from app.core.deps import get_current_user
from app.core.database import resumes_collection, analyses_collection, interview_history_collection

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary")
async def get_dashboard_summary(current_user: dict = Depends(get_current_user)):
    user_id = current_user["_id"]

    resume_count = await resumes_collection.count_documents({"user_id": user_id})
    analysis_count = await analyses_collection.count_documents({"user_id": user_id})
    interview_session_count = await interview_history_collection.count_documents({"user_id": user_id})

    latest_analysis = await analyses_collection.find_one(
        {"user_id": user_id}, sort=[("created_at", -1)]
    )

    # Score trend for chart (last 10 analyses, oldest first)
    cursor = analyses_collection.find({"user_id": user_id}).sort("created_at", -1).limit(10)
    trend = []
    async for doc in cursor:
        trend.append({
            "date": doc["created_at"].isoformat(),
            "overall_score": doc["overall_score"],
        })
    trend.reverse()

    return {
        "resume_count": resume_count,
        "analysis_count": analysis_count,
        "interview_session_count": interview_session_count,
        "latest_score": latest_analysis["overall_score"] if latest_analysis else None,
        "score_trend": trend,
    }
