from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import numpy as np
from app.core.database import get_db
from app.core.crud import get_attendance, get_attendances, get_attendances_by_user, create_attendance, update_attendance, delete_attendance, get_user, get_attendances_by_class_session
from app.models.attendance import AttendanceCreate, AttendanceUpdate, AttendanceResponse, Attendance
from app.models.user import User
from app.models.class_session import ClassSession
from app.utils.validation import validate_geolocation, sanitize_geolocation, validate_geolocation_with_radius
from app.utils.face_recognition import verify_student_identity, encode_face
from app.core.logging import get_logger

router = APIRouter(prefix="/attendance", tags=["Attendance"])

# Create logger for this module
logger = get_logger(__name__)

@router.post("/", response_model=AttendanceResponse, status_code=status.HTTP_201_CREATED)
async def create_attendance_record(
    attendance: AttendanceCreate, 
    face_image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    logger.info(f"Creating attendance record for user_id: {attendance.user_id}")
    
    # Verify user exists
    db_user = get_user(db, user_id=attendance.user_id)
    if db_user is None:
        logger.warning(f"User not found with id: {attendance.user_id}")
        raise HTTPException(status_code=404, detail="User not found")
    
    # If face image is provided, verify student identity
    if face_image is not None:
        if db_user.face_encoding is None:
            logger.warning(f"User {attendance.user_id} has not registered a face for verification")
            raise HTTPException(status_code=400, detail="User has not registered a face for verification")
        
        try:
            # Read image file
            image_bytes = await face_image.read()
            
            # Verify identity
            is_verified = verify_student_identity(db_user.face_encoding, image_bytes)
            if not is_verified:
                logger.warning(f"Face verification failed for user_id: {attendance.user_id}")
                raise HTTPException(status_code=401, detail="Face verification failed")
        except Exception as e:
            logger.error(f"Error during face verification for user_id {attendance.user_id}: {e}")
            raise HTTPException(status_code=500, detail="Error processing face verification")
    
    # Verify class session exists if provided
    if attendance.class_session_id is not None:
        db_class_session = db.query(ClassSession).filter(ClassSession.id == attendance.class_session_id).first()
        if db_class_session is None:
            logger.warning(f"Class session not found with id: {attendance.class_session_id}")
            raise HTTPException(status_code=404, detail="Class session not found")
        
        # If class session has geolocation constraints, validate attendance coordinates
        if (db_class_session.center_latitude is not None and 
            db_class_session.center_longitude is not None and 
            db_class_session.max_radius_km is not None):
            
            if not validate_geolocation_with_radius(
                attendance.latitude, attendance.longitude,
                db_class_session.center_latitude, 
                db_class_session.center_longitude, 
                db_class_session.max_radius_km
            ):
                logger.warning(f"Geolocation not within allowed radius for class session {attendance.class_session_id}")
                raise HTTPException(
                    status_code=400, 
                    detail=f"Attendance location must be within {db_class_session.max_radius_km} km of the class location"
                )
    else:
        # Validate basic geolocation if no class session
        if not validate_geolocation(attendance.latitude, attendance.longitude):
            logger.warning(f"Invalid geolocation coordinates for user_id: {attendance.user_id}")
            raise HTTPException(status_code=400, detail="Invalid geolocation coordinates")
    
    # Sanitize geolocation
    attendance.latitude, attendance.longitude = sanitize_geolocation(attendance.latitude, attendance.longitude)
    
    # Set check-in time to now if not provided
    if attendance.check_in_time is None:
        attendance.check_in_time = datetime.utcnow()
    
    created_attendance = create_attendance(db=db, attendance=attendance)
    logger.info(f"Successfully created attendance record with id: {created_attendance.id}")
    return created_attendance

@router.post("/ai-verify", response_model=AttendanceResponse, status_code=status.HTTP_201_CREATED)
async def create_attendance_with_ai_verification(
    user_id: int,
    class_session_id: Optional[int] = None,
    status: str = "present",
    location: Optional[str] = None,
    latitude: Optional[str] = None,
    longitude: Optional[str] = None,
    face_image: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Create attendance record with mandatory AI face verification.
    
    Args:
        user_id: ID of the user creating attendance
        class_session_id: Optional class session ID
        status: Attendance status (default: "present")
        location: Location name
        latitude: GPS latitude
        longitude: GPS longitude
        face_image: Uploaded image for face verification
        
    Returns:
        Created attendance record
    """
    logger.info(f"Creating AI-verified attendance record for user_id: {user_id}")
    
    # Verify user exists
    db_user = get_user(db, user_id=user_id)
    if db_user is None:
        logger.warning(f"User not found with id: {user_id}")
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if user has registered face
    if db_user.face_encoding is None:
        logger.warning(f"User {user_id} has not registered a face")
        raise HTTPException(status_code=400, detail="User has not registered a face")
    
    try:
        # Read image file
        image_bytes = await face_image.read()
        
        # Verify identity
        is_verified = verify_student_identity(db_user.face_encoding, image_bytes)
        if not is_verified:
            logger.warning(f"AI face verification failed for user_id: {user_id}")
            raise HTTPException(status_code=401, detail="Face verification failed")
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Error during AI face verification for user_id {user_id}: {e}")
        raise HTTPException(status_code=500, detail="Error processing face verification")
    
    # Verify class session exists if provided
    if class_session_id is not None:
        db_class_session = db.query(ClassSession).filter(ClassSession.id == class_session_id).first()
        if db_class_session is None:
            logger.warning(f"Class session not found with id: {class_session_id}")
            raise HTTPException(status_code=404, detail="Class session not found")
        
        # If class session has geolocation constraints, validate attendance coordinates
        if (db_class_session.center_latitude is not None and 
            db_class_session.center_longitude is not None and 
            db_class_session.max_radius_km is not None):
            
            if not validate_geolocation_with_radius(
                latitude, longitude,
                db_class_session.center_latitude, 
                db_class_session.center_longitude, 
                db_class_session.max_radius_km
            ):
                logger.warning(f"Geolocation not within allowed radius for class session {class_session_id}")
                raise HTTPException(
                    status_code=400, 
                    detail=f"Attendance location must be within {db_class_session.max_radius_km} km of the class location"
                )
    else:
        # Validate basic geolocation if no class session
        if not validate_geolocation(latitude, longitude):
            logger.warning(f"Invalid geolocation coordinates for user_id: {user_id}")
            raise HTTPException(status_code=400, detail="Invalid geolocation coordinates")
    
    # Sanitize geolocation
    latitude, longitude = sanitize_geolocation(latitude, longitude)
    
    # Create attendance object
    attendance_data = AttendanceCreate(
        user_id=user_id,
        class_session_id=class_session_id,
        status=status,
        location=location,
        latitude=latitude,
        longitude=longitude,
        check_in_time=datetime.utcnow()
    )
    
    created_attendance = create_attendance(db=db, attendance=attendance_data)
    logger.info(f"Successfully created AI-verified attendance record with id: {created_attendance.id}")
    return created_attendance

@router.get("/", response_model=List[AttendanceResponse])
def read_attendances(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"Fetching attendance records with skip={skip}, limit={limit}")
    attendances = get_attendances(db, skip=skip, limit=limit)
    logger.info(f"Returning {len(attendances)} attendance records")
    return attendances

@router.get("/{attendance_id}", response_model=AttendanceResponse)
def read_attendance(attendance_id: int, db: Session = Depends(get_db)):
    logger.info(f"Fetching attendance record with id: {attendance_id}")
    db_attendance = get_attendance(db, attendance_id=attendance_id)
    if db_attendance is None:
        logger.warning(f"Attendance record not found with id: {attendance_id}")
        raise HTTPException(status_code=404, detail="Attendance record not found")
    logger.info(f"Returning attendance record: {db_attendance.id}")
    return db_attendance

@router.get("/user/{user_id}", response_model=List[AttendanceResponse])
def read_user_attendances(user_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"Fetching attendance records for user_id: {user_id}")
    
    # Verify user exists
    db_user = get_user(db, user_id=user_id)
    if db_user is None:
        logger.warning(f"User not found with id: {user_id}")
        raise HTTPException(status_code=404, detail="User not found")
    
    attendances = get_attendances_by_user(db, user_id=user_id, skip=skip, limit=limit)
    logger.info(f"Returning {len(attendances)} attendance records for user: {user_id}")
    return attendances

@router.get("/class-session/{class_session_id}", response_model=List[AttendanceResponse])
def read_class_session_attendances(class_session_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"Fetching attendance records for class_session_id: {class_session_id}")
    
    # Verify class session exists
    db_class_session = db.query(ClassSession).filter(ClassSession.id == class_session_id).first()
    if db_class_session is None:
        logger.warning(f"Class session not found with id: {class_session_id}")
        raise HTTPException(status_code=404, detail="Class session not found")
    
    # Get attendances for this class session
    attendances = db.query(Attendance).filter(Attendance.class_session_id == class_session_id).offset(skip).limit(limit).all()
    logger.info(f"Returning {len(attendances)} attendance records for class session: {class_session_id}")
    return attendances

@router.put("/{attendance_id}", response_model=AttendanceResponse)
def update_attendance_record(attendance_id: int, attendance_update: AttendanceUpdate, db: Session = Depends(get_db)):
    logger.info(f"Updating attendance record with id: {attendance_id}")
    
    db_attendance = get_attendance(db, attendance_id=attendance_id)
    if db_attendance is None:
        logger.warning(f"Attendance record not found with id: {attendance_id}")
        raise HTTPException(status_code=404, detail="Attendance record not found")
    
    # Verify class session exists if provided
    if attendance_update.class_session_id is not None:
        db_class_session = db.query(ClassSession).filter(ClassSession.id == attendance_update.class_session_id).first()
        if db_class_session is None:
            logger.warning(f"Class session not found with id: {attendance_update.class_session_id}")
            raise HTTPException(status_code=404, detail="Class session not found")
        
        # If class session has geolocation constraints, validate attendance coordinates
        if (db_class_session.center_latitude is not None and 
            db_class_session.center_longitude is not None and 
            db_class_session.max_radius_km is not None):
            
            if not validate_geolocation_with_radius(
                attendance_update.latitude, attendance_update.longitude,
                db_class_session.center_latitude, 
                db_class_session.center_longitude, 
                db_class_session.max_radius_km
            ):
                logger.warning(f"Geolocation not within allowed radius for class session {attendance_update.class_session_id}")
                raise HTTPException(
                    status_code=400, 
                    detail=f"Attendance location must be within {db_class_session.max_radius_km} km of the class location"
                )
    else:
        # Validate geolocation if provided and no class session
        if attendance_update.latitude is not None or attendance_update.longitude is not None:
            if not validate_geolocation(attendance_update.latitude, attendance_update.longitude):
                logger.warning(f"Invalid geolocation coordinates for attendance_id: {attendance_id}")
                raise HTTPException(status_code=400, detail="Invalid geolocation coordinates")
    
    # Sanitize geolocation if provided
    if attendance_update.latitude is not None or attendance_update.longitude is not None:
        attendance_update.latitude, attendance_update.longitude = sanitize_geolocation(
            attendance_update.latitude, attendance_update.longitude
        )
    
    updated_attendance = update_attendance(db=db, attendance_id=attendance_id, attendance_update=attendance_update)
    logger.info(f"Successfully updated attendance record: {updated_attendance.id}")
    return updated_attendance

@router.delete("/{attendance_id}", response_model=AttendanceResponse)
def delete_attendance_record(attendance_id: int, db: Session = Depends(get_db)):
    logger.info(f"Deleting attendance record with id: {attendance_id}")
    
    db_attendance = get_attendance(db, attendance_id=attendance_id)
    if db_attendance is None:
        logger.warning(f"Attendance record not found with id: {attendance_id}")
        raise HTTPException(status_code=404, detail="Attendance record not found")
    
    deleted_attendance = delete_attendance(db=db, attendance_id=attendance_id)
    logger.info(f"Successfully deleted attendance record: {deleted_attendance.id}")
    return deleted_attendance

@router.post("/{attendance_id}/checkout", response_model=AttendanceResponse)
def checkout_attendance(attendance_id: int, db: Session = Depends(get_db)):
    logger.info(f"Checking out attendance record with id: {attendance_id}")
    
    db_attendance = get_attendance(db, attendance_id=attendance_id)
    if db_attendance is None:
        logger.warning(f"Attendance record not found with id: {attendance_id}")
        raise HTTPException(status_code=404, detail="Attendance record not found")
    
    # Update checkout time
    attendance_update = AttendanceUpdate(check_out_time=datetime.utcnow())
    updated_attendance = update_attendance(db=db, attendance_id=attendance_id, attendance_update=attendance_update)
    logger.info(f"Successfully checked out attendance record: {updated_attendance.id}")
    return updated_attendance