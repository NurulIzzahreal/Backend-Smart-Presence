from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.core.database import get_db
from app.core.crud import get_user
from app.models.class_session import ClassSessionCreate, ClassSessionUpdate, ClassSessionResponse, ClassSession
from app.models.user import User

router = APIRouter(prefix="/class-sessions", tags=["Class Sessions"])

@router.post("/", response_model=ClassSessionResponse, status_code=status.HTTP_201_CREATED)
def create_class_session(class_session: ClassSessionCreate, db: Session = Depends(get_db)):
    # Verify teacher exists
    db_user = get_user(db, user_id=class_session.teacher_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="Teacher not found")
    
    # Create the class session
    db_class_session = ClassSession(
        name=class_session.name,
        description=class_session.description,
        teacher_id=class_session.teacher_id,
        start_time=class_session.start_time,
        end_time=class_session.end_time,
        location=class_session.location
    )
    
    db.add(db_class_session)
    db.commit()
    db.refresh(db_class_session)
    
    return ClassSessionResponse(
        id=db_class_session.id,
        name=db_class_session.name,
        description=db_class_session.description,
        teacher_id=db_class_session.teacher_id,
        start_time=db_class_session.start_time,
        end_time=db_class_session.end_time,
        location=db_class_session.location,
        created_at=db_class_session.created_at
    )

@router.get("/", response_model=List[ClassSessionResponse])
def get_class_sessions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    class_sessions = db.query(ClassSession).offset(skip).limit(limit).all()
    return class_sessions

@router.get("/{class_session_id}", response_model=ClassSessionResponse)
def get_class_session(class_session_id: int, db: Session = Depends(get_db)):
    db_class_session = db.query(ClassSession).filter(ClassSession.id == class_session_id).first()
    if db_class_session is None:
        raise HTTPException(status_code=404, detail="Class session not found")
    return db_class_session

@router.put("/{class_session_id}", response_model=ClassSessionResponse)
def update_class_session(class_session_id: int, class_session_update: ClassSessionUpdate, db: Session = Depends(get_db)):
    db_class_session = db.query(ClassSession).filter(ClassSession.id == class_session_id).first()
    if db_class_session is None:
        raise HTTPException(status_code=404, detail="Class session not found")
    
    # Update the class session fields
    if class_session_update.name is not None:
        db_class_session.name = class_session_update.name
    if class_session_update.description is not None:
        db_class_session.description = class_session_update.description
    if class_session_update.teacher_id is not None:
        # Verify teacher exists
        db_user = get_user(db, user_id=class_session_update.teacher_id)
        if db_user is None:
            raise HTTPException(status_code=404, detail="Teacher not found")
        db_class_session.teacher_id = class_session_update.teacher_id
    if class_session_update.start_time is not None:
        db_class_session.start_time = class_session_update.start_time
    if class_session_update.end_time is not None:
        db_class_session.end_time = class_session_update.end_time
    if class_session_update.location is not None:
        db_class_session.location = class_session_update.location
    
    db.commit()
    db.refresh(db_class_session)
    
    return db_class_session

@router.delete("/{class_session_id}", response_model=ClassSessionResponse)
def delete_class_session(class_session_id: int, db: Session = Depends(get_db)):
    db_class_session = db.query(ClassSession).filter(ClassSession.id == class_session_id).first()
    if db_class_session is None:
        raise HTTPException(status_code=404, detail="Class session not found")
    
    db.delete(db_class_session)
    db.commit()
    
    return db_class_session