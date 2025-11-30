from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.core.database import Base

class ClassSession(Base):
    __tablename__ = "class_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String, nullable=True)
    teacher_id = Column(Integer, ForeignKey("users.id"))
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    location = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Geolocation constraints for attendance validation
    center_latitude = Column(Float, nullable=True)
    center_longitude = Column(Float, nullable=True)
    max_radius_km = Column(Float, nullable=True)  # Maximum allowed distance in kilometers
    
    # Relationship
    teacher = relationship("User", backref="class_sessions")

class ClassSessionBase(BaseModel):
    name: str
    description: Optional[str] = None
    teacher_id: int
    start_time: datetime
    end_time: datetime
    location: Optional[str] = None
    center_latitude: Optional[float] = None
    center_longitude: Optional[float] = None
    max_radius_km: Optional[float] = None

class ClassSessionCreate(ClassSessionBase):
    pass

class ClassSessionUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    teacher_id: Optional[int] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    location: Optional[str] = None
    center_latitude: Optional[float] = None
    center_longitude: Optional[float] = None
    max_radius_km: Optional[float] = None

class ClassSessionInDB(ClassSessionBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class ClassSessionResponse(ClassSessionBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True