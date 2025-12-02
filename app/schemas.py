from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenPayload(BaseModel):
    sub: Optional[int] = None
    role: Optional[str] = None

from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
import re

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=32)
    full_name: Optional[str]
    role: str

    @validator("password")
    def validate_password(cls, v):
        """
        Password validation:
        - At least 8 characters
        - At least one uppercase letter
        - At least one lowercase letter
        - At least one number
        - At least one special character
        """
        regex = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,32}$"
        if not re.match(regex, v):
            raise ValueError(
                "Password must contain upper, lower, number, special character and be 8–32 chars long"
            )
        return v

    @validator("role")
    def validate_role(cls, v):
        allowed_roles = {"candidate", "company", "admin"}
        if v not in allowed_roles:
            raise ValueError(f"Role must be one of: {allowed_roles}")
        return v


class UserOut(BaseModel):
    id: int
    email: EmailStr
    full_name: Optional[str]
    role: str
    class Config:
        orm_mode = True

class CompanyCreate(BaseModel):
    name: str
    description: Optional[str]

class JobCreate(BaseModel):
    title: str
    description: str
    location: Optional[str]
    salary: Optional[str]

class JobOut(BaseModel):
    id: int
    title: str
    description: str
    location: Optional[str]
    salary: Optional[str]
    posted_at: datetime
    company_id: int
    class Config:
        orm_mode = True

class ApplicationCreate(BaseModel):
    cover_letter: Optional[str]
