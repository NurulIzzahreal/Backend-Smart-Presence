import pytest
from app.utils.validation import (
    sanitize_string,
    validate_email,
    validate_username,
    validate_password,
    validate_geolocation,
    sanitize_geolocation
)

def test_sanitize_string():
    """Test string sanitization."""
    # Test removing dangerous characters
    assert sanitize_string('<script>alert("test")</script>') == 'scriptalert(test)/script'
    assert sanitize_string("Hello 'World'") == "Hello World"
    assert sanitize_string('Hello "World"') == "Hello World"
    
    # Test removing control characters
    assert sanitize_string("Hello\x00World") == "HelloWorld"
    assert sanitize_string("Hello\x7fWorld") == "HelloWorld"
    
    # Test trimming whitespace
    assert sanitize_string("  Hello World  ") == "Hello World"

def test_validate_email():
    """Test email validation."""
    # Valid emails
    assert validate_email("test@example.com") == True
    assert validate_email("user.name@example.com") == True
    assert validate_email("user+tag@example.com") == True
    
    # Invalid emails
    assert validate_email("invalid.email") == False
    assert validate_email("@example.com") == False
    assert validate_email("user@") == False
    assert validate_email("") == False

def test_validate_username():
    """Test username validation."""
    # Valid usernames
    assert validate_username("testuser") == True
    assert validate_username("test_user") == True
    assert validate_username("test123") == True
    
    # Invalid usernames
    assert validate_username("ab") == False  # Too short
    assert validate_username("a" * 21) == False  # Too long
    assert validate_username("test-user") == False  # Invalid character
    assert validate_username("test user") == False  # Space not allowed

def test_validate_password():
    """Test password validation."""
    # Valid passwords
    assert validate_password("TestPass123!") == True
    assert validate_password("MySecurePassword1@") == True
    
    # Invalid passwords
    assert validate_password("short") == False  # Too short
    assert validate_password("nouppercase1!") == False  # No uppercase
    assert validate_password("NOLOWERCASE1!") == False  # No lowercase
    assert validate_password("NoDigits!") == False  # No digits
    assert validate_password("NoSpecialChars1") == False  # No special characters

def test_validate_geolocation():
    """Test geolocation validation."""
    # Valid coordinates
    assert validate_geolocation("40.7128", "-74.0060") == True
    assert validate_geolocation("-90", "180") == True
    assert validate_geolocation("90", "-180") == True
    
    # Invalid coordinates
    assert validate_geolocation("100", "0") == False  # Latitude too high
    assert validate_geolocation("-95", "0") == False  # Latitude too low
    assert validate_geolocation("0", "190") == False  # Longitude too high
    assert validate_geolocation("0", "-190") == False  # Longitude too low
    assert validate_geolocation("invalid", "0") == False  # Non-numeric
    assert validate_geolocation("0", "invalid") == False  # Non-numeric
    
    # Optional coordinates (None values)
    assert validate_geolocation(None, None) == True
    assert validate_geolocation("40.7128", None) == True
    assert validate_geolocation(None, "-74.0060") == True

def test_sanitize_geolocation():
    """Test geolocation sanitization."""
    # Valid coordinates
    lat, lon = sanitize_geolocation("40.7128", "-74.0060")
    assert lat == "40.7128"
    assert lon == "-74.006"
    
    # Coordinates with extra precision
    lat, lon = sanitize_geolocation("40.7128123456", "-74.0060123456")
    assert lat == "40.712812"
    assert lon == "-74.006012"
    
    # Invalid coordinates
    lat, lon = sanitize_geolocation("invalid", "-74.0060")
    assert lat is None
    assert lon is None
    
    # None values
    lat, lon = sanitize_geolocation(None, None)
    assert lat is None
    assert lon is None