from services.resume_parser import parse_resume
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from auth.users import current_active_user
from auth.database import get_async_session
from auth.models import User
from models.resume import Resume
from sqlalchemy import select
from fastapi import Path
from auth.users import fastapi_users
from uuid import UUID
from pydantic import BaseModel
from auth.schemas import ResumeRead
from api.ai import generate_suggestions
from api.ai import generate_cover_letter
from api.ats import ats_score, ResumeInput 



router = APIRouter()
current_active_superuser = fastapi_users.current_user(active=True, superuser=True)

class ResumeIn(BaseModel):
    filename: str
    content: str

@router.post("/upload")
async def upload_resume(file: UploadFile = File(...),
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session)):
    if file.content_type not in ["application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")
    
    content = await file.read()
    parsed = parse_resume(file.filename, content)

     # Call AI suggestion
    suggestion_response = await generate_suggestions(parsed["text_snippet"])

    
    resume = Resume(
        filename=file.filename,
        content=parsed["text_snippet"],
        ai_suggestion=suggestion_response["suggestion"],
        user_id=user.id,
    )
    session.add(resume)
    await session.commit()
    await session.refresh(resume)
    return {"message": "Resume uploaded successfully", "resume_id": str(resume.id), "parsed_data": parsed}

@router.get("/my")
async def get_my_resumes(
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session)
):
    result = await session.execute(
        select(Resume).where(Resume.user_id == user.id)
    )
    resumes = result.scalars().all()
    return [{"filename": r.filename, "id": str(r.id)} for r in resumes]

@router.delete("/{resume_id}")
async def delete_resume(
    resume_id: str = Path(...),
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session)
):
    result = await session.execute(
        select(Resume).where(Resume.id == resume_id, Resume.user_id == user.id)
    )
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    await session.delete(resume)
    await session.commit()
    return {"message": "Resume deleted successfully"}

@router.get("/admin/all")
async def admin_get_all_resumes(
    user: User = Depends(current_active_superuser),
    session: AsyncSession = Depends(get_async_session)
):
    result = await session.execute(select(Resume))
    resumes = result.scalars().all()
    return [
        {
            "id": str(r.id),
            "filename": r.filename,
            "user_id": str(r.user_id)
        }
        for r in resumes
    ]

@router.post("/save-resume")
async def save_resume(
    resume: ResumeIn,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_active_user),
):
    new_resume = Resume(
        user_id=str(user.id),
        filename=resume.filename,
        content=resume.content,
    )
    session.add(new_resume)
    await session.commit()
    await session.refresh(new_resume)
    return {"id": new_resume.id, "message": "Resume saved"}

@router.get("/resume/{resume_id}")
async def get_resume(
    resume_id: str,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_active_user),
):
    result = await session.execute(select(Resume).where(Resume.id == resume_id, Resume.user_id == str(user.id)))
    resume = result.scalars().first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return {
        "id": resume.id,
        "filename": resume.filename,
        "content": resume.content,
        "created_at": resume.created_at,
    }

@router.post("/{resume_id}/generate-cover-letter")
async def generate_cover_letter_from_resume(
    resume_id: UUID,
    session: AsyncSession = Depends(get_async_session),
    user: User = Depends(current_active_user)
):
    # Fetch resume by user
    result = await session.execute(
        select(Resume).where(Resume.id == resume_id, Resume.user_id == user.id)
    )
    resume = result.scalar_one_or_none()

    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    if not resume.raw_text:
        raise HTTPException(status_code=400, detail="No parsed text found for this resume")

    # Generate cover letter
    ai_response = await generate_cover_letter(resume.raw_text)
    cover_letter = ai_response["suggestion"]

    # Save to DB
    resume.cover_letter = cover_letter
    session.add(resume)
    await session.commit()
    await session.refresh(resume)

    return {
        "message": "Cover letter generated",
        "cover_letter": cover_letter
    }

@router.get("/resume/{id}", response_model=ResumeRead)
async def get_resume(id: UUID, user: User = Depends(current_active_user), session: AsyncSession = Depends(get_async_session)):
    result = await session.execute(select(Resume).where(Resume.id == id, Resume.user_id == user.id))
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume

@router.post("/upload")
async def upload_resume(file: UploadFile = File(...)):
    if file.content_type not in ["application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are supported")
    
    content = await file.read()
    parsed = parse_resume(file.filename, content)

    # Call ATS score logic with parsed text
    ats_result = await ats_score(ResumeInput(text=parsed["text_snippet"]))

    return {
        "parsed": parsed,
        "ats_score": ats_result
    }