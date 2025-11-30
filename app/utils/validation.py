import re
from typing import Optional
from math import radians, sin, cos, sqrt, atan2

def sanitize_string(value: str) -> str:
    """Sanitize a string by removing potentially dangerous characters."""
    # Remove any characters that could be used for HTML/JS injection
    sanitized = re.sub(r'[<>"\']', '', value)
    # Remove any control characters
    sanitized = re.sub(r'[\x00-\x1f\x7f]', '', sanitized)
    return sanitized.strip()

def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_username(username: str) -> bool:
    """Validate username format."""
    # Username should be 3-20 characters, alphanumeric and underscores only
    pattern = r'^[a-zA-Z0-9_]{3,20}$'
    return re.match(pattern, username) is not None

def validate_password(password: str) -> bool:
    """Validate password strength."""
    # Password should be at least 8 characters long
    if len(password) < 8:
        return False
    
    # Password should contain at least one uppercase letter
    if not re.search(r'[A-Z]', password):
        return False
    
    # Password should contain at least one lowercase letter
    if not re.search(r'[a-z]', password):
        return False
    
    # Password should contain at least one digit
    if not re.search(r'\d', password):
        return False
    
    # Password should contain at least one special character
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False
    
    return True

def validate_geolocation(latitude: Optional[str], longitude: Optional[str]) -> bool:
    """Validate geolocation coordinates."""
    if latitude is None or longitude is None:
        return True  # Geolocation is optional
    
    try:
        lat = float(latitude)
        lon = float(longitude)
        
        # Latitude must be between -90 and 90
        if lat < -90 or lat > 90:
            return False
            
        # Longitude must be between -180 and 180
        if lon < -180 or lon > 180:
            return False
            
        return True
    except ValueError:
        return False

def validate_geolocation_with_radius(latitude: Optional[str], longitude: Optional[str], 
                                   center_lat: float, center_lon: float, max_radius_km: float) -> bool:
    """Validate geolocation coordinates are within a specified radius of a center point."""
    if latitude is None or longitude is None:
        return True  # Geolocation is optional
    
    try:
        lat = float(latitude)
        lon = float(longitude)
        
        # Basic validation first
        if lat < -90 or lat > 90 or lon < -180 or lon > 180:
            return False
        
        # Calculate distance using Haversine formula
        distance = calculate_distance(lat, lon, center_lat, center_lon)
        
        # Check if within allowed radius
        return distance <= max_radius_km
    except ValueError:
        return False

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate the great circle distance between two points on the earth (specified in decimal degrees)."""
    # Convert decimal degrees to radians
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    r = 6371  # Radius of earth in kilometers
    return c * r

def sanitize_geolocation(latitude: Optional[str], longitude: Optional[str]) -> tuple[Optional[str], Optional[str]]:
    """Sanitize geolocation coordinates."""
    if latitude is None or longitude is None:
        return None, None
    
    try:
        # Validate and round to 6 decimal places
        lat = round(float(latitude), 6)
        lon = round(float(longitude), 6)
        
        return str(lat), str(lon)
    except ValueError:
        return None, None