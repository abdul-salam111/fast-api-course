from pydantic import BaseModel, EmailStr
from datetime import datetime


# ─── Post Schemas ────────────────────────────────────────────────────────────

class PostBase(BaseModel):
    title: str
    content: str
    published: bool = True

class PostCreate(PostBase):
    pass

class PostResponse(PostBase):
    id: int
    created_at: datetime
    model_config = {"from_attributes": True}


# ─── User Schemas ─────────────────────────────────────────────────────────────

class UserBase(BaseModel):
    email: EmailStr
    username: str
    name: str

class UserCreate(UserBase):
    password: str
    
class UserLogin(BaseModel):
    email:EmailStr
    password:str

class UserUpdate(BaseModel):
    name: str | None = None
    bio: str | None = None
    profile_picture: str | None = None
    location: str | None = None
    website: str | None = None

class PasswordUpdate(BaseModel):
    old_password: str
    new_password: str

class UserResponse(UserBase):
    id: int
    bio: str | None
    profile_picture: str | None
    location: str | None
    website: str | None
    is_active: bool
    is_verified: bool
    created_at: datetime

    model_config = {"from_attributes": True}
