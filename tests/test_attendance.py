import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
import uuid
import random
import string

def generate_unique_username(prefix="user"):
    """Generate a unique username with the given prefix."""
    # Generate a random 6-character string
    random_chars = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return f"{prefix}_{random_chars}"

def test_create_attendance_valid_geolocation(client):
    """Test creating attendance with valid geolocation."""
    # Generate unique username for this test run
    username = generate_unique_username("attuser1")
    
    # First register a user
    user_data = {
        "username": username,
        "email": f"{username}@example.com",
        "full_name": "Attendance User",
        "role": "student",
        "password": "TestPass123!"
    }
    
    response = client.post("/users/", json=user_data)
    assert response.status_code == 201
    user_id = response.json()["id"]
    
    # Login to get token
    login_data = {
        "username": username,
        "password": "TestPass123!"
    }
    
    response = client.post("/auth/login-custom", json=login_data)
    assert response.status_code == 200
    token = response.json()["access_token"]
    
    # Create attendance with valid geolocation
    attendance_data = {
        "user_id": user_id,
        "status": "present",
        "location": "Main Building",
        "latitude": "40.7128",
        "longitude": "-74.0060"
    }
    
    response = client.post("/attendance/", json=attendance_data, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 201
    data = response.json()
    assert data["user_id"] == user_id
    assert data["status"] == "present"
    assert data["location"] == "Main Building"
    assert "id" in data
    assert "date" in data

def test_create_attendance_invalid_geolocation(client):
    """Test creating attendance with invalid geolocation."""
    # Generate unique username for this test run
    username = generate_unique_username("attuser2")
    
    # First register a user
    user_data = {
        "username": username,
        "email": f"{username}@example.com",
        "full_name": "Attendance User 2",
        "role": "student",
        "password": "TestPass123!"
    }
    
    response = client.post("/users/", json=user_data)
    assert response.status_code == 201
    user_id = response.json()["id"]
    
    # Login to get token
    login_data = {
        "username": username,
        "password": "TestPass123!"
    }
    
    response = client.post("/auth/login-custom", json=login_data)
    assert response.status_code == 200
    token = response.json()["access_token"]
    
    # Create attendance with invalid geolocation
    attendance_data = {
        "user_id": user_id,
        "status": "present",
        "location": "Main Building",
        "latitude": "100.0",  # Invalid latitude
        "longitude": "-74.0060"
    }
    
    response = client.post("/attendance/", json=attendance_data, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 400

def test_get_attendance(client):
    """Test getting attendance records."""
    # Generate unique username for this test run
    username = generate_unique_username("attuser3")
    
    # First register a user
    user_data = {
        "username": username,
        "email": f"{username}@example.com",
        "full_name": "Attendance User 3",
        "role": "student",
        "password": "TestPass123!"
    }
    
    response = client.post("/users/", json=user_data)
    assert response.status_code == 201
    user_id = response.json()["id"]
    
    # Login to get token
    login_data = {
        "username": username,
        "password": "TestPass123!"
    }
    
    response = client.post("/auth/login-custom", json=login_data)
    assert response.status_code == 200
    token = response.json()["access_token"]
    
    # Create attendance
    attendance_data = {
        "user_id": user_id,
        "status": "present",
        "location": "Main Building",
        "latitude": "40.7128",
        "longitude": "-74.0060"
    }
    
    response = client.post("/attendance/", json=attendance_data, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 201
    attendance_id = response.json()["id"]
    
    # Get attendance by ID
    response = client.get(f"/attendance/{attendance_id}", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == attendance_id
    assert data["user_id"] == user_id

def test_get_user_attendances(client):
    """Test getting attendances for a specific user."""
    # Generate unique username for this test run
    username = generate_unique_username("attuser4")
    
    # First register a user
    user_data = {
        "username": username,
        "email": f"{username}@example.com",
        "full_name": "Attendance User 4",
        "role": "student",
        "password": "TestPass123!"
    }
    
    response = client.post("/users/", json=user_data)
    assert response.status_code == 201
    user_id = response.json()["id"]
    
    # Login to get token
    login_data = {
        "username": username,
        "password": "TestPass123!"
    }
    
    response = client.post("/auth/login-custom", json=login_data)
    assert response.status_code == 200
    token = response.json()["access_token"]
    
    # Create multiple attendances
    for i in range(3):
        attendance_data = {
            "user_id": user_id,
            "status": "present",
            "location": f"Building {i+1}",
            "latitude": "40.7128",
            "longitude": "-74.0060"
        }
        
        response = client.post("/attendance/", json=attendance_data, headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 201
    
    # Get attendances for user
    response = client.get(f"/attendance/user/{user_id}", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3

def test_class_session_attendance_tracking(client):
    """Test class/session-based attendance tracking."""
    # Generate unique username for teacher
    teacher_username = generate_unique_username("teacher1")
    
    # Register teacher
    teacher_data = {
        "username": teacher_username,
        "email": f"{teacher_username}@example.com",
        "full_name": "Teacher 1",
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
        "name": "Math Class",
        "description": "Mathematics 101",
        "teacher_id": teacher_id,
        "start_time": (datetime.utcnow() + timedelta(hours=1)).isoformat(),
        "end_time": (datetime.utcnow() + timedelta(hours=2)).isoformat(),
        "location": "Room 101"
    }
    
    response = client.post("/class-sessions/", json=class_data, headers={"Authorization": f"Bearer {teacher_token}"})
    assert response.status_code == 201
    class_id = response.json()["id"]
    
    # Register student
    student_username = generate_unique_username("student1")
    student_data = {
        "username": student_username,
        "email": f"{student_username}@example.com",
        "full_name": "Student 1",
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
    
    # Create attendance record for the class session
    attendance_data = {
        "user_id": student_id,
        "class_session_id": class_id,
        "status": "present",
        "location": "Room 101",
        "latitude": "40.7128",
        "longitude": "-74.0060"
    }
    
    response = client.post("/attendance/", json=attendance_data, headers={"Authorization": f"Bearer {student_token}"})
    assert response.status_code == 201
    attendance_id = response.json()["id"]
    
    # Get attendances for the class session
    response = client.get(f"/attendance/class-session/{class_id}", headers={"Authorization": f"Bearer {teacher_token}"})
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == attendance_id
    assert data[0]["class_session_id"] == class_id
    assert data[0]["user_id"] == student_id

def test_class_session_geolocation_validation(client):
    """Test class/session-based attendance with geolocation validation."""
    # Generate unique username for teacher
    teacher_username = generate_unique_username("teacher2")
    
    # Register teacher
    teacher_data = {
        "username": teacher_username,
        "email": f"{teacher_username}@example.com",
        "full_name": "Teacher 2",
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
    
    # Create a class session with geolocation constraints (centered on New York, 1km radius)
    class_data = {
        "name": "Geolocation Class",
        "description": "Class with geolocation validation",
        "teacher_id": teacher_id,
        "start_time": (datetime.utcnow() + timedelta(hours=1)).isoformat(),
        "end_time": (datetime.utcnow() + timedelta(hours=2)).isoformat(),
        "location": "Central Park",
        "center_latitude": 40.7812,  # Central Park
        "center_longitude": -73.9665,
        "max_radius_km": 1.0  # 1 km radius
    }
    
    response = client.post("/class-sessions/", json=class_data, headers={"Authorization": f"Bearer {teacher_token}"})
    assert response.status_code == 201
    class_id = response.json()["id"]
    
    # Register student
    student_username = generate_unique_username("student2")
    student_data = {
        "username": student_username,
        "email": f"{student_username}@example.com",
        "full_name": "Student 2",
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
    
    # Try to create attendance with valid geolocation (within 1km of Central Park)
    attendance_data = {
        "user_id": student_id,
        "class_session_id": class_id,
        "status": "present",
        "location": "Near Central Park",
        "latitude": "40.7810",  # Very close to Central Park center
        "longitude": "-73.9660"
    }
    
    response = client.post("/attendance/", json=attendance_data, headers={"Authorization": f"Bearer {student_token}"})
    assert response.status_code == 201
    attendance_id = response.json()["id"]
    
    # Try to create attendance with invalid geolocation (outside 1km of Central Park)
    attendance_data_invalid = {
        "user_id": student_id,
        "class_session_id": class_id,
        "status": "present",
        "location": "Far from Central Park",
        "latitude": "40.7128",  # New York City, but far from Central Park
        "longitude": "-74.0060"
    }
    
    response = client.post("/attendance/", json=attendance_data_invalid, headers={"Authorization": f"Bearer {student_token}"})
    assert response.status_code == 400
    assert "must be within 1.0 km" in response.json()["detail"]