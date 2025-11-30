from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.core.database import Base

class PasswordReset(Base):
    __tablename__ = "password_resets"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    reset_token = Column(String, unique=True, index=True)
    expires_at = Column(DateTime)
    used_at = Column(DateTime, nullable=True)
    
    # Relationship
    user = relationship("User", backref="password_resets")

class PasswordResetCreate(BaseModel):
    user_id: int
    reset_token: str
    expires_at: datetime

class PasswordResetUpdate(BaseModel):
    used_at: Optional[datetime] = None

class PasswordResetInDB(PasswordResetCreate):
    id: int
    used_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class PasswordResetResponse(PasswordResetCreate):
    id: int
    used_at: Optional[datetime] = None

    class Config:
        from_attributes = True