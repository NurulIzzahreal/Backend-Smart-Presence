from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.core.database import get_db
from app.core.crud import get_attendance, get_attendances, get_attendances_by_user, create_attendance, update_attendance, delete_attendance, get_user
from app.models.attendance import AttendanceCreate, AttendanceUpdate, AttendanceResponse
from app.models.user import User

router = APIRouter(prefix="/attendance", tags=["Attendance"])

@router.post("/", response_model=AttendanceResponse, status_code=status.HTTP_201_CREATED)
def create_attendance_record(attendance: AttendanceCreate, db: Session = Depends(get_db)):
    # Verify user exists
    db_user = get_user(db, user_id=attendance.user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Set check-in time to now if not provided
    if attendance.check_in_time is None:
        attendance.check_in_time = datetime.utcnow()
    
    return create_attendance(db=db, attendance=attendance)

@router.get("/", response_model=List[AttendanceResponse])
def read_attendances(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    attendances = get_attendances(db, skip=skip, limit=limit)
    return attendances

@router.get("/{attendance_id}", response_model=AttendanceResponse)
def read_attendance(attendance_id: int, db: Session = Depends(get_db)):
    db_attendance = get_attendance(db, attendance_id=attendance_id)
    if db_attendance is None:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    return db_attendance

@router.get("/user/{user_id}", response_model=List[AttendanceResponse])
def read_user_attendances(user_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    # Verify user exists
    db_user = get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    attendances = get_attendances_by_user(db, user_id=user_id, skip=skip, limit=limit)
    return attendances

@router.put("/{attendance_id}", response_model=AttendanceResponse)
def update_attendance_record(attendance_id: int, attendance_update: AttendanceUpdate, db: Session = Depends(get_db)):
    db_attendance = get_attendance(db, attendance_id=attendance_id)
    if db_attendance is None:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    return update_attendance(db=db, attendance_id=attendance_id, attendance_update=attendance_update)

@router.delete("/{attendance_id}", response_model=AttendanceResponse)
def delete_attendance_record(attendance_id: int, db: Session = Depends(get_db)):
    db_attendance = get_attendance(db, attendance_id=attendance_id)
    if db_attendance is None:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    return delete_attendance(db=db, attendance_id=attendance_id)

@router.post("/{attendance_id}/checkout", response_model=AttendanceResponse)
def checkout_attendance(attendance_id: int, db: Session = Depends(get_db)):
    db_attendance = get_attendance(db, attendance_id=attendance_id)
    if db_attendance is None:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    
    # Update checkout time
    attendance_update = AttendanceUpdate(check_out_time=datetime.utcnow())
    return update_attendance(db=db, attendance_id=attendance_id, attendance_update=attendance_update)