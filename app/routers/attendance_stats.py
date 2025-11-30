from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
from app.core.database import get_db
from app.schemas.attendance_stats import (
    AttendanceSummary, DailyAttendanceStats, UserAttendanceStats, 
    ClassAttendanceStats, AttendanceReport
)
from app.models.attendance import Attendance
from app.models.user import User
from app.models.class_session import ClassSession
from app.core.logging import get_logger

router = APIRouter(prefix="/attendance-stats", tags=["Attendance Statistics"])
logger = get_logger(__name__)

def calculate_attendance_summary(attendances: List[Attendance]) -> AttendanceSummary:
    """Calculate attendance summary statistics."""
    total = len(attendances)
    if total == 0:
        return AttendanceSummary(
            total_attendance=0,
            present_count=0,
            absent_count=0,
            late_count=0,
            excused_count=0,
            present_percentage=0.0,
            absent_percentage=0.0,
            late_percentage=0.0,
            excused_percentage=0.0
        )
    
    present_count = sum(1 for a in attendances if a.status == "present")
    absent_count = sum(1 for a in attendances if a.status == "absent")
    late_count = sum(1 for a in attendances if a.status == "late")
    excused_count = sum(1 for a in attendances if a.status == "excused")
    
    return AttendanceSummary(
        total_attendance=total,
        present_count=present_count,
        absent_count=absent_count,
        late_count=late_count,
        excused_count=excused_count,
        present_percentage=(present_count / total) * 100,
        absent_percentage=(absent_count / total) * 100,
        late_percentage=(late_count / total) * 100,
        excused_percentage=(excused_count / total) * 100
    )

def get_daily_stats(db: Session, start_date: datetime, end_date: datetime) -> List[DailyAttendanceStats]:
    """Get daily attendance statistics."""
    daily_stats = []
    
    # Group attendances by date
    attendances = db.query(Attendance).filter(
        Attendance.date >= start_date,
        Attendance.date <= end_date
    ).all()
    
    # Group by date
    date_groups = {}
    for att in attendances:
        date_key = att.date.date()
        if date_key not in date_groups:
            date_groups[date_key] = []
        date_groups[date_key].append(att)
    
    # Calculate stats for each day
    for date_key, att_list in date_groups.items():
        present_count = sum(1 for a in att_list if a.status == "present")
        absent_count = sum(1 for a in att_list if a.status == "absent")
        late_count = sum(1 for a in att_list if a.status == "late")
        excused_count = sum(1 for a in att_list if a.status == "excused")
        
        daily_stats.append(DailyAttendanceStats(
            date=datetime.combine(date_key, datetime.min.time()),
            present_count=present_count,
            absent_count=absent_count,
            late_count=late_count,
            excused_count=excused_count
        ))
    
    return daily_stats

def get_user_stats(db: Session, start_date: datetime, end_date: datetime) -> List[UserAttendanceStats]:
    """Get user-level attendance statistics."""
    user_stats = []
    
    # Get all users
    users = db.query(User).all()
    
    for user in users:
        # Get user's attendances in the period
        attendances = db.query(Attendance).filter(
            Attendance.user_id == user.id,
            Attendance.date >= start_date,
            Attendance.date <= end_date
        ).all()
        
        total = len(attendances)
        if total == 0:
            continue
            
        present_count = sum(1 for a in attendances if a.status == "present")
        
        user_stats.append(UserAttendanceStats(
            user_id=user.id,
            username=user.username,
            full_name=user.full_name,
            total_attendance=total,
            present_count=present_count,
            absent_count=sum(1 for a in attendances if a.status == "absent"),
            late_count=sum(1 for a in attendances if a.status == "late"),
            excused_count=sum(1 for a in attendances if a.status == "excused"),
            present_percentage=(present_count / total) * 100 if total > 0 else 0.0
        ))
    
    return user_stats

def get_class_stats(db: Session, start_date: datetime, end_date: datetime) -> List[ClassAttendanceStats]:
    """Get class/session-level attendance statistics."""
    class_stats = []
    
    # Get all class sessions
    classes = db.query(ClassSession).all()
    
    for cls in classes:
        # Get attendances for this class in the period
        attendances = db.query(Attendance).filter(
            Attendance.class_session_id == cls.id,
            Attendance.date >= start_date,
            Attendance.date <= end_date
        ).all()
        
        total = len(attendances)
        if total == 0:
            continue
            
        present_count = sum(1 for a in attendances if a.status == "present")
        
        class_stats.append(ClassAttendanceStats(
            class_session_id=cls.id,
            class_name=cls.name,
            total_students=len(set(a.user_id for a in attendances)),
            present_count=present_count,
            absent_count=sum(1 for a in attendances if a.status == "absent"),
            late_count=sum(1 for a in attendances if a.status == "late"),
            excused_count=sum(1 for a in attendances if a.status == "excused"),
            present_percentage=(present_count / total) * 100 if total > 0 else 0.0
        ))
    
    return class_stats

@router.get("/summary", response_model=AttendanceSummary)
def get_attendance_summary(
    days: int = Query(30, description="Number of days to include in summary"),
    db: Session = Depends(get_db)
):
    """Get overall attendance summary for the specified period."""
    logger.info(f"Generating attendance summary for last {days} days")
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    attendances = db.query(Attendance).filter(
        Attendance.date >= start_date,
        Attendance.date <= end_date
    ).all()
    
    summary = calculate_attendance_summary(attendances)
    logger.info(f"Generated attendance summary: {summary}")
    return summary

@router.get("/daily", response_model=List[DailyAttendanceStats])
def get_daily_attendance_stats(
    days: int = Query(30, description="Number of days to include in report"),
    db: Session = Depends(get_db)
):
    """Get daily attendance statistics for the specified period."""
    logger.info(f"Generating daily attendance stats for last {days} days")
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    daily_stats = get_daily_stats(db, start_date, end_date)
    logger.info(f"Generated {len(daily_stats)} daily stats entries")
    return daily_stats

@router.get("/users", response_model=List[UserAttendanceStats])
def get_user_attendance_stats(
    days: int = Query(30, description="Number of days to include in report"),
    db: Session = Depends(get_db)
):
    """Get user-level attendance statistics for the specified period."""
    logger.info(f"Generating user attendance stats for last {days} days")
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    user_stats = get_user_stats(db, start_date, end_date)
    logger.info(f"Generated stats for {len(user_stats)} users")
    return user_stats

@router.get("/classes", response_model=List[ClassAttendanceStats])
def get_class_attendance_stats(
    days: int = Query(30, description="Number of days to include in report"),
    db: Session = Depends(get_db)
):
    """Get class/session-level attendance statistics for the specified period."""
    logger.info(f"Generating class attendance stats for last {days} days")
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    class_stats = get_class_stats(db, start_date, end_date)
    logger.info(f"Generated stats for {len(class_stats)} classes")
    return class_stats

@router.get("/report", response_model=AttendanceReport)
def get_attendance_report(
    days: int = Query(30, description="Number of days to include in report"),
    db: Session = Depends(get_db)
):
    """Generate a comprehensive attendance report for the specified period."""
    logger.info(f"Generating comprehensive attendance report for last {days} days")
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    # Get all attendances in the period
    attendances = db.query(Attendance).filter(
        Attendance.date >= start_date,
        Attendance.date <= end_date
    ).all()
    
    # Generate report components
    overall_summary = calculate_attendance_summary(attendances)
    daily_stats = get_daily_stats(db, start_date, end_date)
    user_stats = get_user_stats(db, start_date, end_date)
    class_stats = get_class_stats(db, start_date, end_date)
    
    report = AttendanceReport(
        period_start=start_date,
        period_end=end_date,
        overall_summary=overall_summary,
        daily_stats=daily_stats,
        user_stats=user_stats,
        class_stats=class_stats
    )
    
    logger.info(f"Generated comprehensive report with {len(daily_stats)} daily entries, {len(user_stats)} users, {len(class_stats)} classes")
    return report