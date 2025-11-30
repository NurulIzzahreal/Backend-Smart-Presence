import face_recognition
import numpy as np
from typing import Optional, Tuple
import cv2
from PIL import Image
import io
import base64


def encode_face(image_bytes: bytes) -> Optional[np.ndarray]:
    """
    Encode a face from image bytes into a face encoding vector.
    
    Args:
        image_bytes: Image data in bytes format
        
    Returns:
        numpy array representing the face encoding, or None if no face detected
    """
    try:
        # Convert bytes to numpy array
        nparr = np.frombuffer(image_bytes, np.uint8)
        # Decode image
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Convert BGR to RGB (OpenCV uses BGR, face_recognition uses RGB)
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Find face locations and encodings
        face_encodings = face_recognition.face_encodings(rgb_img)
        
        # Return first face encoding if found
        if face_encodings:
            return face_encodings[0]
        else:
            return None
    except Exception as e:
        print(f"Error encoding face: {e}")
        return None


def compare_faces(known_encoding: np.ndarray, unknown_encoding: np.ndarray, tolerance: float = 0.6) -> bool:
    """
    Compare two face encodings to determine if they match.
    
    Args:
        known_encoding: Known face encoding
        unknown_encoding: Unknown face encoding to compare
        tolerance: How much distance between faces to consider it a match (lower is more strict)
        
    Returns:
        True if faces match, False otherwise
    """
    try:
        # Compare face encodings
        matches = face_recognition.compare_faces([known_encoding], unknown_encoding, tolerance=tolerance)
        return matches[0] if matches else False
    except Exception as e:
        print(f"Error comparing faces: {e}")
        return False


def verify_student_identity(stored_encoding: bytes, captured_image_bytes: bytes, tolerance: float = 0.6) -> bool:
    """
    Verify student identity by comparing stored face encoding with captured image.
    
    Args:
        stored_encoding: Stored face encoding from database (as bytes)
        captured_image_bytes: Captured image bytes from camera
        tolerance: How much distance between faces to consider it a match
        
    Returns:
        True if student identity verified, False otherwise
    """
    try:
        # Convert stored encoding from bytes to numpy array
        known_encoding = np.frombuffer(stored_encoding, dtype=np.float64)
        
        # Encode captured image
        unknown_encoding = encode_face(captured_image_bytes)
        
        if unknown_encoding is None:
            return False
            
        # Compare faces
        return compare_faces(known_encoding, unknown_encoding, tolerance)
    except Exception as e:
        print(f"Error verifying student identity: {e}")
        return False


def image_to_bytes(image) -> bytes:
    """
    Convert PIL Image or numpy array to bytes.
    
    Args:
        image: PIL Image or numpy array
        
    Returns:
        Image data as bytes
    """
    if isinstance(image, np.ndarray):
        # Convert numpy array to PIL Image
        pil_image = Image.fromarray(image)
    else:
        pil_image = image
    
    # Convert to bytes
    img_byte_arr = io.BytesIO()
    pil_image.save(img_byte_arr, format='JPEG')
    return img_byte_arr.getvalue()


def bytes_to_base64(image_bytes: bytes) -> str:
    """
    Convert image bytes to base64 string.
    
    Args:
        image_bytes: Image data in bytes
        
    Returns:
        Base64 encoded string
    """
    return base64.b64encode(image_bytes).decode('utf-8')


def base64_to_bytes(base64_string: str) -> bytes:
    """
    Convert base64 string to bytes.
    
    Args:
        base64_string: Base64 encoded string
        
    Returns:
        Image data as bytes
    """
    return base64.b64decode(base64_string)