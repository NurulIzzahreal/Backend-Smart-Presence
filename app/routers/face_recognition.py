from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import Optional
import numpy as np
from app.core.database import get_db
from app.core.crud import get_user, update_user
from app.models.user import UserUpdate
from app.utils.face_recognition import encode_face, verify_student_identity
from app.utils.ai_model_manager import ai_model_manager
from app.core.logging import get_logger

router = APIRouter(prefix="/face", tags=["Face Recognition"])
logger = get_logger(__name__)


@router.post("/register/{user_id}")
async def register_face(
    user_id: int,
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Register a face for a user.
    
    Args:
        user_id: ID of the user to register face for
        image: Uploaded image file containing the user's face
        
    Returns:
        Success message if face registered successfully
    """
    logger.info(f"Registering face for user_id: {user_id}")
    
    # Verify user exists
    db_user = get_user(db, user_id=user_id)
    if db_user is None:
        logger.warning(f"User not found with id: {user_id}")
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        # Read image file
        image_bytes = await image.read()
        
        # Encode face
        face_encoding = encode_face(image_bytes)
        if face_encoding is None:
            logger.warning(f"No face detected in uploaded image for user_id: {user_id}")
            raise HTTPException(status_code=400, detail="No face detected in image")
        
        # Convert numpy array to bytes for storage
        encoding_bytes = face_encoding.tobytes()
        
        # Update user with face encoding
        user_update = UserUpdate(face_encoding=encoding_bytes)
        updated_user = update_user(db=db, user_id=user_id, user_update=user_update)
        
        # Also save to AI model manager
        ai_model_manager.save_face_encoding(user_id, face_encoding)
        
        logger.info(f"Successfully registered face for user: {updated_user.username}")
        return {"message": "Face registered successfully", "user_id": user_id}
        
    except Exception as e:
        logger.error(f"Error registering face for user_id {user_id}: {e}")
        raise HTTPException(status_code=500, detail="Error processing face registration")


@router.post("/verify/{user_id}")
async def verify_face(
    user_id: int,
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Verify a user's identity using face recognition.
    
    Args:
        user_id: ID of the user to verify
        image: Uploaded image file containing the face to verify
        
    Returns:
        Verification result
    """
    logger.info(f"Verifying face for user_id: {user_id}")
    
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
        image_bytes = await image.read()
        
        # Verify identity
        is_verified = verify_student_identity(db_user.face_encoding, image_bytes)
        
        logger.info(f"Face verification for user {db_user.username}: {'successful' if is_verified else 'failed'}")
        return {
            "user_id": user_id,
            "username": db_user.username,
            "verified": is_verified,
            "message": "Identity verified" if is_verified else "Identity not verified"
        }
        
    except Exception as e:
        logger.error(f"Error verifying face for user_id {user_id}: {e}")
        raise HTTPException(status_code=500, detail="Error processing face verification")


@router.post("/recognize")
async def recognize_face(
    image: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Recognize a face and identify the user.
    
    Args:
        image: Uploaded image file containing the face to recognize
        
    Returns:
        Identified user information if recognized
    """
    logger.info("Attempting to recognize face")
    
    try:
        # Read image file
        image_bytes = await image.read()
        
        # Encode face from uploaded image
        unknown_encoding = encode_face(image_bytes)
        if unknown_encoding is None:
            logger.warning("No face detected in uploaded image")
            raise HTTPException(status_code=400, detail="No face detected in image")
        
        # Get all users with registered faces
        users_with_faces = db.query(User).filter(User.face_encoding.isnot(None)).all()
        
        # Compare with all registered faces
        for user in users_with_faces:
            try:
                # Convert stored encoding from bytes to numpy array
                known_encoding = np.frombuffer(user.face_encoding, dtype=np.float64)
                
                # Compare faces
                matches = face_recognition.compare_faces([known_encoding], unknown_encoding, tolerance=0.6)
                if matches and matches[0]:
                    logger.info(f"Face recognized as user: {user.username}")
                    return {
                        "user_id": user.id,
                        "username": user.username,
                        "full_name": user.full_name,
                        "role": user.role,
                        "message": "Face recognized successfully"
                    }
            except Exception as e:
                logger.error(f"Error comparing face for user {user.username}: {e}")
                continue
        
        logger.info("Face not recognized in database")
        raise HTTPException(status_code=404, detail="Face not recognized")
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Error recognizing face: {e}")
        raise HTTPException(status_code=500, detail="Error processing face recognition")


@router.get("/stats")
async def get_ai_model_stats():
    """
    Get statistics about AI models.
    
    Returns:
        AI model statistics
    """
    logger.info("Retrieving AI model statistics")
    stats = ai_model_manager.get_model_stats()
    return stats


@router.delete("/unregister/{user_id}")
async def unregister_face(
    user_id: int,
    db: Session = Depends(get_db)
):
    """
    Unregister a face for a user.
    
    Args:
        user_id: ID of the user to unregister face for
        
    Returns:
        Success message if face unregistered successfully
    """
    logger.info(f"Unregistering face for user_id: {user_id}")
    
    # Verify user exists
    db_user = get_user(db, user_id=user_id)
    if db_user is None:
        logger.warning(f"User not found with id: {user_id}")
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        # Update user to remove face encoding
        user_update = UserUpdate(face_encoding=None)
        updated_user = update_user(db=db, user_id=user_id, user_update=user_update)
        
        # Also remove from AI model manager
        ai_model_manager.delete_face_encoding(user_id)
        
        logger.info(f"Successfully unregistered face for user: {updated_user.username}")
        return {"message": "Face unregistered successfully", "user_id": user_id}
        
    except Exception as e:
        logger.error(f"Error unregistering face for user_id {user_id}: {e}")
        raise HTTPException(status_code=500, detail="Error processing face unregistration")