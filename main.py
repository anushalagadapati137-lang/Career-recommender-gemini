"""
app/main.py  ── FIXED (Render-ready)
"""

import os
import tempfile
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# ✅ FIXED IMPORTS (NO sys.path)
from utils.resume_parser import parse_resume
from utils.job_scraper import fetch_jobs
from utils.rag_engine import JobVectorStore, build_resume_query
from utils.gemini_ai import (
    get_career_summary,
    get_interview_tips,
    get_skill_advice,
    get_cover_letter_snippet,
    gemini_available,
)
from models.ml_models import (
    analyze_skill_gap,
    classify_roles,
    predict_salary,
    generate_roadmap,
)

app = FastAPI(
    title="Career Path Recommender API (Gemini Powered)",
    description="Upload resume → get Gemini AI career recommendations, skill gap, salary & roadmap.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Schemas ─────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    version: str
    gemini_enabled: bool


class JobItem(BaseModel):
    title: str
    company: str
    location: str
    description: str
    score: float = 0.0


class SkillGapResult(BaseModel):
    matched_skills: list[str]
    missing_skills: list[str]
    match_score: float


class RoleMatch(BaseModel):
    role: str
    match_pct: float
    matched_skills: list[str]
    missing_skills: list[str]


class SalaryRange(BaseModel):
    min: float
    mid: float
    max: float
    currency: str


class RoadmapItem(BaseModel):
    skill: str
    resource: str
    months: int
    priority: str


class GeminiInsights(BaseModel):
    career_summary: str
    interview_tips: str
    skill_advice: str
    cover_letter_snippet: str


class AnalysisResponse(BaseModel):
    parsed_resume: dict
    top_roles: list[RoleMatch]
    matched_jobs: list[JobItem]
    skill_gap: SkillGapResult
    salary_range: SalaryRange
    roadmap: list[RoadmapItem]
    gemini_insights: GeminiInsights


# ── Routes ─────────────────────────────────────────

@app.get("/", tags=["System"])
def root():
    return {
        "message": "Career Path Recommender API v2.0 is running!",
        "docs": "/docs",
        "gemini": gemini_available(),
    }


@app.get("/health", response_model=HealthResponse, tags=["System"])
def health_check():
    return {"status": "ok", "version": "2.0.0", "gemini_enabled": gemini_available()}


@app.get("/jobs", tags=["Jobs"])
def get_jobs(
    query: str = Query(default="Data Scientist"),
    location: str = Query(default="India"),
):
    jobs = fetch_jobs(query=query, location=location)
    if not jobs:
        raise HTTPException(status_code=404, detail="No jobs found.")
    return {"query": query, "location": location, "count": len(jobs), "jobs": jobs}


@app.post("/analyze", response_model=AnalysisResponse, tags=["Analysis"])
async def analyze_resume(
    file: UploadFile = File(...),
    job_query: str = Query(default="Data Scientist"),
    location: str = Query(default="India"),
):
    filename = file.filename or "resume.pdf"
    ext = Path(filename).suffix.lower()

    if ext not in {".pdf", ".docx", ".doc"}:
        ct = (file.content_type or "").lower()
        if "pdf" in ct:
            ext = ".pdf"
        elif "word" in ct:
            ext = ".docx"
        else:
            ext = ".pdf"

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file uploaded.")

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            tmp.write(content)
            tmp_path = tmp.name

        # Parse resume
        parsed = parse_resume(tmp_path)

        if not parsed.get("skills"):
            raise HTTPException(
                status_code=422,
                detail="No skills detected. Use a proper text PDF/DOCX.",
            )

        # Jobs
        jobs = fetch_jobs(query=job_query, location=location)

        # RAG
        store = JobVectorStore(jobs)
        resume_query = build_resume_query(parsed)
        matched_jobs = store.search(resume_query, top_k=5)

        # ML
        best_jd = matched_jobs[0]["description"] if matched_jobs else ""
        gap = analyze_skill_gap(parsed["skills"], best_jd)
        top_roles = classify_roles(parsed["skills"], top_n=3)

        best_role = top_roles[0]["role"] if top_roles else "Data Scientist"
        salary = predict_salary(best_role, parsed["skills"], parsed["experience_years"])

        all_missing = list({s for r in top_roles for s in r["missing_skills"]})
        roadmap = generate_roadmap(all_missing[:10])

        # Gemini
        best_company = matched_jobs[0]["company"] if matched_jobs else "a company"
        gemini_insights = GeminiInsights(
            career_summary=get_career_summary(parsed["skills"], parsed["experience_years"], best_role),
            interview_tips=get_interview_tips(best_role, gap["missing_skills"]),
            skill_advice=get_skill_advice(gap["missing_skills"], best_role),
            cover_letter_snippet=get_cover_letter_snippet(
                parsed.get("email", ""), best_role, best_company, parsed["skills"]
            ),
        )

        return AnalysisResponse(
            parsed_resume=parsed,
            top_roles=[RoleMatch(**r) for r in top_roles],
            matched_jobs=[JobItem(**j) for j in matched_jobs],
            skill_gap=SkillGapResult(**gap),
            salary_range=SalaryRange(**salary),
            roadmap=[RoadmapItem(**r) for r in roadmap],
            gemini_insights=gemini_insights,
        )

    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)