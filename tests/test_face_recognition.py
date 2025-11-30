import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
import random
import string
import os

def generate_unique_username(prefix="user"):
    """Generate a unique username with the given prefix."""
    # Generate a random 6-character string
    random_chars = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return f"{prefix}_{random_chars}"

def test_face_registration_and_verification(client):
    """Test face registration and verification functionality."""
    # Generate unique username for student
    student_username = generate_unique_username("student_face")
    
    # Register student
    student_data = {
        "username": student_username,
        "email": f"{student_username}@example.com",
        "full_name": "Face Recognition Student",
        "role": "student",
        "password": "TestPass123!"
    }
    
    response = client.post("/users/", json=student_data)
    assert response.status_code == 201
    student_id = response.json()["id"]
    
    # Login as student
    login_data = {
        "username": student_username,
        "password": "TestPass123!"
    }
    
    response = client.post("/auth/login-custom", json=login_data)
    assert response.status_code == 200
    student_token = response.json()["access_token"]
    
    # Test face registration endpoint (this would require an actual image file in a real test)
    # For now, we'll just test that the endpoint exists and handles missing files properly
    response = client.post(f"/face/register/{student_id}", headers={"Authorization": f"Bearer {student_token}"})
    # This should fail because no file was uploaded
    assert response.status_code == 422  # Unprocessable Entity (missing file)
    
    # Test face verification endpoint (this would require an actual image file in a real test)
    response = client.post(f"/face/verify/{student_id}", headers={"Authorization": f"Bearer {student_token}"})
    # This should fail because no file was uploaded
    assert response.status_code == 422  # Unprocessable Entity (missing file)
    
    # Test face recognition endpoint (this would require an actual image file in a real test)
    response = client.post("/face/recognize", headers={"Authorization": f"Bearer {student_token}"})
    # This should fail because no file was uploaded
    assert response.status_code == 422  # Unprocessable Entity (missing file)

def test_ai_model_stats(client):
    """Test AI model statistics endpoint."""
    # Generate unique username for student
    student_username = generate_unique_username("student_stats")
    
    # Register student
    student_data = {
        "username": student_username,
        "email": f"{student_username}@example.com",
        "full_name": "Stats Student",
        "role": "student",
        "password": "TestPass123!"
    }
    
    response = client.post("/users/", json=student_data)
    assert response.status_code == 201
    
    # Login as student
    login_data = {
        "username": student_username,
        "password": "TestPass123!"
    }
    
    response = client.post("/auth/login-custom", json=login_data)
    assert response.status_code == 200
    student_token = response.json()["access_token"]
    
    # Get AI model stats
    response = client.get("/face/stats", headers={"Authorization": f"Bearer {student_token}"})
    assert response.status_code == 200
    data = response.json()
    
    # Check that we get the expected fields
    assert "total_face_encodings" in data
    assert "models_directory" in data
    assert "total_files" in data

def test_attendance_with_face_verification(client):
    """Test attendance creation with optional face verification."""
    # Generate unique username for teacher
    teacher_username = generate_unique_username("teacher_att")
    
    # Register teacher
    teacher_data = {
        "username": teacher_username,
        "email": f"{teacher_username}@example.com",
        "full_name": "Attendance Teacher",
        "role": "teacher",
        "password": "TestPass123!"
    }
    
    response = client.post("/users/", json=teacher_data)
    assert response.status_code == 201
    teacher_id = response.json()["id"]
    
    # Login as teacher
    login_data = {
        "username": teacher_username,
        "password": "TestPass123!"
    }
    
    response = client.post("/auth/login-custom", json=login_data)
    assert response.status_code == 200
    teacher_token = response.json()["access_token"]
    
    # Create a class session
    class_data = {
        "name": "AI Attendance Class",
        "description": "Class with AI attendance",
        "teacher_id": teacher_id,
        "start_time": (datetime.utcnow() + timedelta(hours=1)).isoformat(),
        "end_time": (datetime.utcnow() + timedelta(hours=2)).isoformat(),
        "location": "AI Lab"
    }
    
    response = client.post("/class-sessions/", json=class_data, headers={"Authorization": f"Bearer {teacher_token}"})
    assert response.status_code == 201
    class_id = response.json()["id"]
    
    # Register student
    student_username = generate_unique_username("student_att")
    student_data = {
        "username": student_username,
        "email": f"{student_username}@example.com",
        "full_name": "Attendance Student",
        "role": "student",
        "password": "TestPass123!"
    }
    
    response = client.post("/users/", json=student_data)
    assert response.status_code == 201
    student_id = response.json()["id"]
    
    # Login as student
    login_data = {
        "username": student_username,
        "password": "TestPass123!"
    }
    
    response = client.post("/auth/login-custom", json=login_data)
    assert response.status_code == 200
    student_token = response.json()["access_token"]
    
    # Create attendance without face verification (should work)
    attendance_data = {
        "user_id": student_id,
        "class_session_id": class_id,
        "status": "present",
        "location": "AI Lab",
        "latitude": "40.7810",
        "longitude": "-73.9660"
    }
    
    response = client.post("/attendance/", json=attendance_data, headers={"Authorization": f"Bearer {student_token}"})
    assert response.status_code == 201
    attendance_id = response.json()["id"]
    
    # Test AI-verified attendance endpoint (this would require an actual image file in a real test)
    response = client.post(
        "/attendance/ai-verify", 
        params={
            "user_id": student_id,
            "class_session_id": class_id,
            "status": "present"
        },
        headers={"Authorization": f"Bearer {student_token}"}
    )
    # This should fail because no file was uploaded
    assert response.status_code == 422  # Unprocessable Entity (missing file)