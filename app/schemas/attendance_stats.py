from pydantic import BaseModel
from typing import Dict, List, Optional
from datetime import datetime

class AttendanceSummary(BaseModel):
    total_attendance: int
    present_count: int
    absent_count: int
    late_count: int
    excused_count: int
    present_percentage: float
    absent_percentage: float
    late_percentage: float
    excused_percentage: float

class DailyAttendanceStats(BaseModel):
    date: datetime
    present_count: int
    absent_count: int
    late_count: int
    excused_count: int

class UserAttendanceStats(BaseModel):
    user_id: int
    username: str
    full_name: Optional[str] = None
    total_attendance: int
    present_count: int
    absent_count: int
    late_count: int
    excused_count: int
    present_percentage: float

class ClassAttendanceStats(BaseModel):
    class_session_id: int
    class_name: str
    total_students: int
    present_count: int
    absent_count: int
    late_count: int
    excused_count: int
    present_percentage: float

class AttendanceReport(BaseModel):
    period_start: datetime
    period_end: datetime
    overall_summary: AttendanceSummary
    daily_stats: List[DailyAttendanceStats]
    user_stats: List[UserAttendanceStats]
    class_stats: List[ClassAttendanceStats]