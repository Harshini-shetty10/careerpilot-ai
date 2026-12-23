from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ParsedResume(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    education: list[str] = []
    skills: list[str] = []
    experience: list[str] = []
    projects: list[str] = []
    certifications: list[str] = []
    languages: list[str] = []
    links: list[str] = []
    raw_text: str = ""


class ResumeOut(BaseModel):
    id: str
    user_id: str
    filename: str
    parsed_data: ParsedResume
    uploaded_at: datetime


class JobDescriptionIn(BaseModel):
    title: Optional[str] = None
    raw_text: str


class JobDescriptionOut(BaseModel):
    id: str
    user_id: str
    title: Optional[str]
    raw_text: str
    extracted_skills: list[str] = []
    created_at: datetime


class ATSAnalysisRequest(BaseModel):
    resume_id: str
    job_description_id: str


class ATSAnalysisResult(BaseModel):
    id: str
    job_title: str | None = None
    resume_id: str
    job_description_id: str
    overall_score: float
    skill_match_score: float | None
    keyword_match_score: float
    semantic_similarity_score: float | None
    education_match_score: float | None
    matched_skills: list[str]
    missing_skills: list[str]
    priority_skills: list[str]
    weaknesses: list[str]
    suggestions: list[str]
    created_at: datetime
