from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.crud import get_user, get_users, create_user, update_user, delete_user, get_user_by_username, get_user_by_email
from app.models.user import UserCreate, UserUpdate, UserResponse
from app.utils.validation import sanitize_string, validate_email, validate_username, validate_password
from app.core.logging import get_logger

router = APIRouter(prefix="/users", tags=["Users"])

# Create logger for this module
logger = get_logger(__name__)

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    logger.info(f"Attempting to register user: {user.username}")
    
    # Sanitize input
    user.username = sanitize_string(user.username)
    if user.email:
        user.email = sanitize_string(user.email)
    if user.full_name:
        user.full_name = sanitize_string(user.full_name)
    
    # Validate input
    if not validate_username(user.username):
        logger.warning(f"Invalid username format for: {user.username}")
        raise HTTPException(status_code=400, detail="Invalid username format")
    
    if user.email and not validate_email(user.email):
        logger.warning(f"Invalid email format for: {user.email}")
        raise HTTPException(status_code=400, detail="Invalid email format")
    
    if not validate_password(user.password):
        logger.warning(f"Password does not meet requirements for user: {user.username}")
        raise HTTPException(status_code=400, detail="Password does not meet requirements")
    
    # Check if user already exists
    db_user = get_user_by_username(db, username=user.username)
    if db_user:
        logger.warning(f"Username already registered: {user.username}")
        raise HTTPException(status_code=400, detail="Username already registered")
    if user.email:
        db_user = get_user_by_email(db, email=user.email)
        if db_user:
            logger.warning(f"Email already registered: {user.email}")
            raise HTTPException(status_code=400, detail="Email already registered")
    
    created_user = create_user(db=db, user=user)
    logger.info(f"Successfully registered user: {created_user.username}")
    return created_user

@router.get("/", response_model=List[UserResponse])
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"Fetching users with skip={skip}, limit={limit}")
    users = get_users(db, skip=skip, limit=limit)
    logger.info(f"Returning {len(users)} users")
    return users

@router.get("/{user_id}", response_model=UserResponse)
def read_user(user_id: int, db: Session = Depends(get_db)):
    logger.info(f"Fetching user with id: {user_id}")
    db_user = get_user(db, user_id=user_id)
    if db_user is None:
        logger.warning(f"User not found with id: {user_id}")
        raise HTTPException(status_code=404, detail="User not found")
    logger.info(f"Returning user: {db_user.username}")
    return db_user

@router.put("/{user_id}", response_model=UserResponse)
def update_user_endpoint(user_id: int, user_update: UserUpdate, db: Session = Depends(get_db)):
    logger.info(f"Updating user with id: {user_id}")
    db_user = get_user(db, user_id=user_id)
    if db_user is None:
        logger.warning(f"User not found with id: {user_id}")
        raise HTTPException(status_code=404, detail="User not found")
    
    # Sanitize input
    if user_update.username:
        user_update.username = sanitize_string(user_update.username)
    if user_update.email:
        user_update.email = sanitize_string(user_update.email)
    if user_update.full_name:
        user_update.full_name = sanitize_string(user_update.full_name)
    
    # Validate input
    if user_update.username and user_update.username != db_user.username:
        if not validate_username(user_update.username):
            logger.warning(f"Invalid username format for: {user_update.username}")
            raise HTTPException(status_code=400, detail="Invalid username format")
        existing_user = get_user_by_username(db, username=user_update.username)
        if existing_user:
            logger.warning(f"Username already registered: {user_update.username}")
            raise HTTPException(status_code=400, detail="Username already registered")
    
    if user_update.email and user_update.email != db_user.email:
        if not validate_email(user_update.email):
            logger.warning(f"Invalid email format for: {user_update.email}")
            raise HTTPException(status_code=400, detail="Invalid email format")
        existing_user = get_user_by_email(db, email=user_update.email)
        if existing_user:
            logger.warning(f"Email already registered: {user_update.email}")
            raise HTTPException(status_code=400, detail="Email already registered")
    
    updated_user = update_user(db=db, user_id=user_id, user_update=user_update)
    logger.info(f"Successfully updated user: {updated_user.username}")
    return updated_user

@router.delete("/{user_id}", response_model=UserResponse)
def delete_user_endpoint(user_id: int, db: Session = Depends(get_db)):
    logger.info(f"Deleting user with id: {user_id}")
    db_user = get_user(db, user_id=user_id)
    if db_user is None:
        logger.warning(f"User not found with id: {user_id}")
        raise HTTPException(status_code=404, detail="User not found")
    deleted_user = delete_user(db=db, user_id=user_id)
    logger.info(f"Successfully deleted user: {deleted_user.username}")
    return deleted_user