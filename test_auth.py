import requests
import json

BASE_URL = "http://localhost:8000"

# Test the home endpoint
response = requests.get(f"{BASE_URL}/")
print("Home endpoint response:", response.json())

# Test the login endpoint with student account
login_data_student = {
    "username": "student1",
    "password": "pass123"
}

try:
    # Test custom login endpoint with student
    print("\n--- Testing Student Login ---")
    response = requests.post(f"{BASE_URL}/auth/login-custom", json=login_data_student)
    print("Custom login response:", response.status_code, response.json())
    
    # If login is successful, test the /me endpoint
    if response.status_code == 200:
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        me_response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
        print("User info response:", me_response.status_code, me_response.json())
    
except Exception as e:
    print("Error:", str(e))

# Test user registration
print("\n--- Testing User Registration ---")
new_user = {
    "username": "newstudent2",
    "email": "newstudent2@example.com",
    "full_name": "New Student 2",
    "role": "student",
    "password": "newpass123"
}

try:
    response = requests.post(f"{BASE_URL}/users/", json=new_user)
    print("User registration response:", response.status_code, response.json())
except Exception as e:
    print("Error registering user:", str(e))

# Test the login endpoint with teacher account
login_data_teacher = {
    "username": "teacher1",
    "password": "pass123"
}

try:
    # Test custom login endpoint with teacher
    print("\n--- Testing Teacher Login ---")
    response = requests.post(f"{BASE_URL}/auth/login-custom", json=login_data_teacher)
    print("Custom login response:", response.status_code, response.json())
    
    # If login is successful, test the /me endpoint
    if response.status_code == 200:
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        me_response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
        print("User info response:", me_response.status_code, me_response.json())
        
    # Test invalid login
    print("\n--- Testing Invalid Login ---")
    invalid_login_data = {
        "username": "invaliduser",
        "password": "wrongpassword"
    }
    response = requests.post(f"{BASE_URL}/auth/login-custom", json=invalid_login_data)
    print("Invalid login response:", response.status_code, response.json())
    
    # Test getting all users (this should fail without authentication)
    print("\n--- Testing Get All Users (without auth) ---")
    try:
        response = requests.get(f"{BASE_URL}/users/")
        print("Get users response:", response.status_code, response.json())
    except Exception as e:
        print("Error getting users:", str(e))
    
except Exception as e:
    print("Error:", str(e))