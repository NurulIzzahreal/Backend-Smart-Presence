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
    date = Column(DateTime, default=datetime.utcnow)
    status = Column(String)  # "present", "absent", "late", "excused"
    check_in_time = Column(DateTime, nullable=True)
    check_out_time = Column(DateTime, nullable=True)
    location = Column(String, nullable=True)  # GPS coordinates or location name
    
    # Relationship
    user = relationship("User", backref="attendances")

class AttendanceBase(BaseModel):
    user_id: int
    status: str  # "present", "absent", "late", "excused"
    location: Optional[str] = None

class AttendanceCreate(AttendanceBase):
    check_in_time: Optional[datetime] = None

class AttendanceUpdate(BaseModel):
    status: Optional[str] = None
    check_out_time: Optional[datetime] = None
    location: Optional[str] = None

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