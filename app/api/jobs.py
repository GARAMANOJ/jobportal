from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.deps import get_db, get_current_user
from app import crud, schemas, models

router = APIRouter(prefix="/api/jobs", tags=["jobs"])

@router.post("/", response_model=schemas.JobOut)
async def create_job(
    job_in: schemas.JobCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user)
):

    if current_user.role != "employer":
        raise HTTPException(status_code=403, detail="Only employers can post jobs")

 
    result = await db.execute(
        select(models.Company).where(models.Company.owner_id == current_user.id)
    )
    company = result.scalar_one_or_none()

    # If company doesn't exist → create one
    if company is None:
        company = await crud.create_company(
            db,
            name=current_user.full_name or f"{current_user.email}'s company",
            description="",
            owner_id=current_user.id,
        )

    # Create job
    job = await crud.create_job(db, job_in, company_id=company.id)
    return job


@router.get("/", response_model=list[schemas.JobOut])
async def list_jobs(
    search: str | None = None,
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    return await crud.list_jobs(db, skip=skip, limit=limit, search=search)
