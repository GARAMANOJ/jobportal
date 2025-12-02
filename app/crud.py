from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app import models
from app.core.security import get_pass_hash, verify_password

async def create_user(db: AsyncSession, email: str, password: str, full_name: str | None, role: str):
    hashed = get_pass_hash(password)
    user = models.User(email=email, hashed_password=hashed, full_name=full_name, role=role)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

async def get_user_by_email(db: AsyncSession, email: str):
    q = select(models.User).where(models.User.email == email)
    res = await db.execute(q)
    return res.scalar_one_or_none()

async def get_user_by_id(db: AsyncSession, user_id: int):
    q = select(models.User).where(models.User.id == user_id)
    res = await db.execute(q)
    return res.scalar_one_or_none()

async def authenticate_user(db: AsyncSession, email: str, password: str):
    user = await get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user

# create company, job, list jobs with filters, create application:
async def create_company(db: AsyncSession, name: str, description: str, owner_id: int):
    comp = models.Company(name=name, description=description, owner_id=owner_id)
    db.add(comp)
    await db.commit()
    await db.refresh(comp)
    return comp

async def create_job(db: AsyncSession, job_in, company_id: int):
    job = models.Job(**job_in.dict(), company_id=company_id)
    db.add(job)
    await db.commit()
    await db.refresh(job)
    return job

async def list_jobs(db: AsyncSession, skip: int=0, limit: int=20, search: str|None=None):
    q = select(models.Job)
    if search:
        q = q.where(models.Job.title.ilike(f"%{search}%") | models.Job.description.ilike(f"%{search}%"))
    q = q.offset(skip).limit(limit)
    res = await db.execute(q)
    return res.scalars().all()
