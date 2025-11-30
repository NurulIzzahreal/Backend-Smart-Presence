import os
import pickle
from typing import Optional, Dict, Any
import numpy as np
from app.core.logging import get_logger

logger = get_logger(__name__)


class AIModelManager:
    """Manager for AI models and encodings."""
    
    def __init__(self, models_dir: str = "ai_models"):
        """
        Initialize AI Model Manager.
        
        Args:
            models_dir: Directory to store AI models and encodings
        """
        self.models_dir = models_dir
        self.ensure_directory_exists()
    
    def ensure_directory_exists(self):
        """Ensure the models directory exists."""
        if not os.path.exists(self.models_dir):
            os.makedirs(self.models_dir)
            logger.info(f"Created AI models directory: {self.models_dir}")
    
    def save_face_encoding(self, user_id: int, encoding: np.ndarray) -> bool:
        """
        Save face encoding for a user.
        
        Args:
            user_id: User ID
            encoding: Face encoding numpy array
            
        Returns:
            True if saved successfully, False otherwise
        """
        try:
            filepath = os.path.join(self.models_dir, f"user_{user_id}_face_encoding.pkl")
            
            # Save encoding to file
            with open(filepath, 'wb') as f:
                pickle.dump(encoding, f)
            
            logger.info(f"Saved face encoding for user {user_id}")
            return True
        except Exception as e:
            logger.error(f"Error saving face encoding for user {user_id}: {e}")
            return False
    
    def load_face_encoding(self, user_id: int) -> Optional[np.ndarray]:
        """
        Load face encoding for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            Face encoding numpy array if found, None otherwise
        """
        try:
            filepath = os.path.join(self.models_dir, f"user_{user_id}_face_encoding.pkl")
            
            if not os.path.exists(filepath):
                logger.warning(f"Face encoding file not found for user {user_id}")
                return None
            
            # Load encoding from file
            with open(filepath, 'rb') as f:
                encoding = pickle.load(f)
            
            logger.info(f"Loaded face encoding for user {user_id}")
            return encoding
        except Exception as e:
            logger.error(f"Error loading face encoding for user {user_id}: {e}")
            return None
    
    def delete_face_encoding(self, user_id: int) -> bool:
        """
        Delete face encoding for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            True if deleted successfully, False otherwise
        """
        try:
            filepath = os.path.join(self.models_dir, f"user_{user_id}_face_encoding.pkl")
            
            if os.path.exists(filepath):
                os.remove(filepath)
                logger.info(f"Deleted face encoding for user {user_id}")
                return True
            else:
                logger.warning(f"Face encoding file not found for user {user_id}")
                return False
        except Exception as e:
            logger.error(f"Error deleting face encoding for user {user_id}: {e}")
            return False
    
    def get_model_stats(self) -> Dict[str, Any]:
        """
        Get statistics about stored models.
        
        Returns:
            Dictionary with model statistics
        """
        try:
            files = os.listdir(self.models_dir)
            face_encoding_files = [f for f in files if f.endswith('_face_encoding.pkl')]
            
            stats = {
                "total_face_encodings": len(face_encoding_files),
                "models_directory": self.models_dir,
                "total_files": len(files)
            }
            
            logger.info("Retrieved AI model statistics")
            return stats
        except Exception as e:
            logger.error(f"Error getting model statistics: {e}")
            return {
                "total_face_encodings": 0,
                "models_directory": self.models_dir,
                "total_files": 0,
                "error": str(e)
            }


# Global instance
ai_model_manager = AIModelManager()