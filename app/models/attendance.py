from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.core.database import Base

class Attendance(Base):
    __tablename__ = "attendances"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    class_session_id = Column(Integer, ForeignKey("class_sessions.id"), nullable=True)
    date = Column(DateTime, default=datetime.utcnow)
    status = Column(String)  # "present", "absent", "late", "excused"
    check_in_time = Column(DateTime, nullable=True)
    check_out_time = Column(DateTime, nullable=True)
    location = Column(String, nullable=True)  # GPS coordinates or location name
    latitude = Column(String, nullable=True)  # Latitude coordinate
    longitude = Column(String, nullable=True)  # Longitude coordinate
    
    # Relationships
    user = relationship("User", backref="attendances")
    class_session = relationship("ClassSession", backref="attendances")

class AttendanceBase(BaseModel):
    user_id: int
    class_session_id: Optional[int] = None
    status: str  # "present", "absent", "late", "excused"
    location: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None

class AttendanceCreate(AttendanceBase):
    check_in_time: Optional[datetime] = None

class AttendanceUpdate(BaseModel):
    status: Optional[str] = None
    check_out_time: Optional[datetime] = None
    location: Optional[str] = None
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    class_session_id: Optional[int] = None

class AttendanceInDB(AttendanceBase):
    id: int
    date: datetime
    check_in_time: Optional[datetime] = None
    check_out_time: Optional[datetime] = None

    class Config:
        from_attributes = True

class AttendanceResponse(AttendanceBase):
    id: int
    date: datetime
    check_in_time: Optional[datetime] = None
    check_out_time: Optional[datetime] = None

    class Config:
        from_attributes = True