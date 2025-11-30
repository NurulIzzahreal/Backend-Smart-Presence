import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
import random
import string

def generate_unique_username(prefix="user"):
    """Generate a unique username with the given prefix."""
    # Generate a random 6-character string
    random_chars = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return f"{prefix}_{random_chars}"

def test_attendance_summary(client):
    """Test getting attendance summary statistics."""
    # Generate unique username for this test run
    username = generate_unique_username("statsuser1")
    
    # First register a user
    user_data = {
        "username": username,
        "email": f"{username}@example.com",
        "full_name": "Stats User 1",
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
    
    # Create some attendance records
    statuses = ["present", "absent", "late", "excused"]
    for i in range(10):
        attendance_data = {
            "user_id": user_id,
            "status": random.choice(statuses),
            "location": f"Building {i+1}",
            "latitude": "40.7128",
            "longitude": "-74.0060"
        }
        
        response = client.post("/attendance/", json=attendance_data, headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 201
    
    # Get attendance summary
    response = client.get("/attendance-stats/summary?days=30", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    
    assert "total_attendance" in data
    assert "present_count" in data
    assert "absent_count" in data
    assert "late_count" in data
    assert "excused_count" in data
    # We created 10 attendances, so total should be at least 10 (might be more from previous tests)
    assert data["total_attendance"] >= 10

def test_daily_attendance_stats(client):
    """Test getting daily attendance statistics."""
    # Generate unique username for this test run
    username = generate_unique_username("statsuser2")
    
    # First register a user
    user_data = {
        "username": username,
        "email": f"{username}@example.com",
        "full_name": "Stats User 2",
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
    
    # Create some attendance records
    for i in range(5):
        attendance_data = {
            "user_id": user_id,
            "status": "present",
            "location": f"Building {i+1}",
            "latitude": "40.7128",
            "longitude": "-74.0060"
        }
        
        response = client.post("/attendance/", json=attendance_data, headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 201
    
    # Get daily attendance stats
    response = client.get("/attendance-stats/daily?days=30", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    
    assert isinstance(data, list)
    assert len(data) >= 1  # At least one day should have records

def test_user_attendance_stats(client):
    """Test getting user-level attendance statistics."""
    # Generate unique username for this test run
    username = generate_unique_username("statsuser3")
    
    # First register a user
    user_data = {
        "username": username,
        "email": f"{username}@example.com",
        "full_name": "Stats User 3",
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
    
    # Create some attendance records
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
    
    # Get user attendance stats
    response = client.get("/attendance-stats/users?days=30", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    
    assert isinstance(data, list)
    # Should have at least one user with stats
    assert len(data) >= 1

def test_class_attendance_stats(client):
    """Test getting class-level attendance statistics."""
    # Generate unique username for this test run
    username = generate_unique_username("statsuser4")
    
    # First register a user
    user_data = {
        "username": username,
        "email": f"{username}@example.com",
        "full_name": "Stats User 4",
        "role": "teacher",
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
    
    # Create a class session
    class_data = {
        "name": "Math Class",
        "description": "Mathematics 101",
        "teacher_id": user_id,
        "start_time": (datetime.utcnow() + timedelta(hours=1)).isoformat(),
        "end_time": (datetime.utcnow() + timedelta(hours=2)).isoformat(),
        "location": "Room 101"
    }
    
    response = client.post("/class-sessions/", json=class_data, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 201
    class_id = response.json()["id"]
    
    # Create some attendance records for this class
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
    
    # Create a second student
    student2_username = generate_unique_username("student2")
    student2_data = {
        "username": student2_username,
        "email": f"{student2_username}@example.com",
        "full_name": "Student 2",
        "role": "student",
        "password": "TestPass123!"
    }
    
    response = client.post("/users/", json=student2_data)
    assert response.status_code == 201
    student2_id = response.json()["id"]
    
    # Create attendance records for both students in this class
    # Make sure the attendance records are created with recent timestamps
    now = datetime.utcnow()
    for i in range(2):
        # Student 1 attendance
        attendance_data = {
            "user_id": student_id,
            "class_session_id": class_id,
            "status": "present",
            "location": f"Building {i+1}",
            "latitude": "40.7128",
            "longitude": "-74.0060"
        }
        
        response = client.post("/attendance/", json=attendance_data, headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 201
        
        # Student 2 attendance
        attendance_data2 = {
            "user_id": student2_id,
            "class_session_id": class_id,
            "status": "present",
            "location": f"Building {i+1}",
            "latitude": "40.7128",
            "longitude": "-74.0060"
        }
        
        response = client.post("/attendance/", json=attendance_data2, headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 201
    
    # Get class attendance stats - use a larger time window to ensure we catch the records
    response = client.get("/attendance-stats/classes?days=90", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    
    assert isinstance(data, list)
    # Should have at least one class with stats
    assert len(data) >= 1

def test_attendance_report(client):
    """Test generating a comprehensive attendance report."""
    # Generate unique username for this test run
    username = generate_unique_username("statsuser5")
    
    # First register a user
    user_data = {
        "username": username,
        "email": f"{username}@example.com",
        "full_name": "Stats User 5",
        "role": "teacher",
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
    
    # Create some attendance records
    student_username = generate_unique_username("student3")
    student_data = {
        "username": student_username,
        "email": f"{student_username}@example.com",
        "full_name": "Student 3",
        "role": "student",
        "password": "TestPass123!"
    }
    
    response = client.post("/users/", json=student_data)
    assert response.status_code == 201
    student_id = response.json()["id"]
    
    for i in range(3):
        attendance_data = {
            "user_id": student_id,
            "status": "present",
            "location": f"Building {i+1}",
            "latitude": "40.7128",
            "longitude": "-74.0060"
        }
        
        response = client.post("/attendance/", json=attendance_data, headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 201
    
    # Get comprehensive attendance report
    response = client.get("/attendance-stats/report?days=30", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    data = response.json()
    
    assert "period_start" in data
    assert "period_end" in data
    assert "overall_summary" in data
    assert "daily_stats" in data
    assert "user_stats" in data
    assert "class_stats" in data
    assert isinstance(data["daily_stats"], list)
    assert isinstance(data["user_stats"], list)
    assert isinstance(data["class_stats"], list)