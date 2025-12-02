import uvicorn
from fastapi import FastAPI
from app.api import auth, jobs, applications
from app.models import Base
from app.db.session import engine_async
from app.core.config import settings

app = FastAPI(title="Job Portal API")

# Routers
app.include_router(auth.router)
app.include_router(jobs.router)
app.include_router(applications.router)

# Create tables on startup (DEV ONLY)
@app.on_event("startup")
async def startup():
    async with engine_async.begin() as conn:     # <-- FIXED HERE
        await conn.run_sync(Base.metadata.create_all)

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="127.0.0.1", port=7000, reload=True)
