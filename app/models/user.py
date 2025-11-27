from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship, backref
from pydantic import BaseModel
from typing import Optional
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
    
    # Relationship - using string reference to avoid circular imports
    # attendances relationship will be defined in attendance.py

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

class UserInDB(UserBase):
    id: int
    hashed_password: str
    disabled: bool

    class Config:
        from_attributes = True

class UserResponse(UserBase):
    id: int
    disabled: bool

    class Config:
        from_attributes = True