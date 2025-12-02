from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
import os, uuid
import aiofiles  # ✅ IMPORTANT: You must import this!
from sqlalchemy.ext.asyncio import AsyncSession
from app.deps import get_db, get_current_user
from app import models
from app.core.config import settings

router = APIRouter(prefix="/api/applications", tags=["applications"])

@router.post("/apply/{job_id}")
async def apply_job(job_id: int, cover_letter: str | None = None, resume: UploadFile = File(...),
                    db: AsyncSession = Depends(get_db), current_user = Depends(get_current_user)):

    if current_user.role != "candidate":
        raise HTTPException(status_code=403, detail="Only candidates can apply")

    # Check if job exists
    job = await db.get(models.Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    # Save file
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    fname = f"{uuid.uuid4().hex}_{resume.filename}"
    path = os.path.join(settings.UPLOAD_DIR, fname)

    async with aiofiles.open(path, 'wb') as out:
        content = await resume.read()
        await out.write(content)

    app_record = models.Application(
        job_id=job_id,
        candidate_id=current_user.id,
        resume_path=path,
        cover_letter=cover_letter
    )

    db.add(app_record)
    await db.commit()
    await db.refresh(app_record)

    return {"status": "applied", "application_id": app_record.id}
