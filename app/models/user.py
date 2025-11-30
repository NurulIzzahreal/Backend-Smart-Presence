from sqlalchemy import Column, Integer, String, Boolean, DateTime, LargeBinary
from sqlalchemy.orm import relationship, backref
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.core.database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True, nullable=True)
    full_name = Column(String, nullable=True)
    hashed_password = Column(String)
    role = Column(String)  # "student" or "teacher"
    disabled = Column(Boolean, default=False)
    
    # Email verification fields
    is_verified = Column(Boolean, default=False)
    verification_token = Column(String, nullable=True)
    verified_at = Column(DateTime, nullable=True)
    
    # AI Face recognition fields
    face_encoding = Column(LargeBinary, nullable=True)  # Store face encoding as binary data

class UserBase(BaseModel):
    username: str
    email: Optional[str] = None
    full_name: Optional[str] = None
    role: str  # "student" or "teacher"

class UserCreate(UserBase):
    password: str

class UserUpdate(UserBase):
    password: Optional[str] = None
    disabled: Optional[bool] = None
    is_verified: Optional[bool] = None
    verified_at: Optional[datetime] = None
    face_encoding: Optional[bytes] = None

class UserInDB(UserBase):
    id: int
    hashed_password: str
    disabled: bool
    is_verified: bool
    verified_at: Optional[datetime] = None
    face_encoding: Optional[bytes] = None

    class Config:
        from_attributes = True

class UserResponse(UserBase):
    id: int
    disabled: bool
    is_verified: bool
    face_encoding: Optional[bytes] = None

    class Config:
        from_attributes = True