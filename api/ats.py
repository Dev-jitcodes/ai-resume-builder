from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import re

router = APIRouter()

class ResumeInput(BaseModel):
    text: str

@router.post("/ats-score")
async def ats_score(resume: ResumeInput):
    text = resume.text.lower()

    # Basic keyword check
    required_keywords = ["python", "project", "experience", "team", "skills", "education", "responsibilities"]
    found_keywords = [kw for kw in required_keywords if kw in text]

    # Section detection
    sections = {
        "education": bool(re.search(r"education", text)),
        "experience": bool(re.search(r"experience", text)),
        "skills": bool(re.search(r"skills", text)),
    }

    # Scoring logic
    score = 60
    score += len(found_keywords) * 5  # +5 for each keyword
    score += sum(sections.values()) * 5  # +5 for each section present
    score = min(score, 100)

    # Tips
    missing_keywords = [kw for kw in required_keywords if kw not in text]
    missing_sections = [sec for sec, present in sections.items() if not present]
    tips = []

    if missing_keywords:
        tips.append(f"Consider adding keywords: {', '.join(missing_keywords)}.")
    if missing_sections:
        tips.append(f"Missing sections: {', '.join(missing_sections).title()}.")

    if not tips:
        tips.append("Great job! Your resume seems ATS-friendly.")

    return {
        "score": score,
        "tips": tips,
        "keywords_found": found_keywords
    }
