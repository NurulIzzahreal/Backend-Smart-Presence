import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from main import app
from app.core.database import get_db
from app.core.crud import create_user
from app.models.user import UserCreate

def test_home_endpoint(client):
    """Test the home endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_user_registration(client):
    """Test user registration."""
    user_data = {
        "username": "testuser",
        "email": "testuser@example.com",
        "full_name": "Test User",
        "role": "student",
        "password": "TestPass123!"
    }
    
    response = client.post("/users/", json=user_data)
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == user_data["username"]
    assert data["email"] == user_data["email"]
    assert "id" in data
    assert data["disabled"] == False

def test_user_registration_duplicate_username(client):
    """Test user registration with duplicate username."""
    # First registration
    user_data = {
        "username": "testuser2",
        "email": "testuser2@example.com",
        "full_name": "Test User 2",
        "role": "student",
        "password": "TestPass123!"
    }
    
    response = client.post("/users/", json=user_data)
    assert response.status_code == 201
    
    # Second registration with same username
    response = client.post("/users/", json=user_data)
    assert response.status_code == 400
    assert "detail" in response.json()

def test_user_login(client):
    """Test user login."""
    # First register a user
    user_data = {
        "username": "testuser3",
        "email": "testuser3@example.com",
        "full_name": "Test User 3",
        "role": "student",
        "password": "TestPass123!"
    }
    
    response = client.post("/users/", json=user_data)
    assert response.status_code == 201
    
    # Then login
    login_data = {
        "username": "testuser3",
        "password": "TestPass123!"
    }
    
    response = client.post("/auth/login-custom", json=login_data)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_user_login_invalid_credentials(client):
    """Test user login with invalid credentials."""
    login_data = {
        "username": "nonexistentuser",
        "password": "wrongpassword"
    }
    
    response = client.post("/auth/login-custom", json=login_data)
    assert response.status_code == 401
    assert "detail" in response.json()