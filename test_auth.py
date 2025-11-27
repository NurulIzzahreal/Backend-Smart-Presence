import requests
import json

# Test the home endpoint
response = requests.get("http://localhost:8000/")
print("Home endpoint response:", response.json())

# Test the login endpoint with student account
login_data_student = {
    "username": "student1",
    "password": "pass123"
}

# Test the login endpoint with teacher account
login_data_teacher = {
    "username": "teacher1",
    "password": "pass123"
}

try:
    # Test custom login endpoint with student
    print("\n--- Testing Student Login ---")
    response = requests.post("http://localhost:8000/auth/login-custom", json=login_data_student)
    print("Custom login response:", response.status_code, response.json())
    
    # If login is successful, test the /me endpoint
    if response.status_code == 200:
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        me_response = requests.get("http://localhost:8000/auth/me", headers=headers)
        print("User info response:", me_response.status_code, me_response.json())
    
    # Test custom login endpoint with teacher
    print("\n--- Testing Teacher Login ---")
    response = requests.post("http://localhost:8000/auth/login-custom", json=login_data_teacher)
    print("Custom login response:", response.status_code, response.json())
    
    # If login is successful, test the /me endpoint
    if response.status_code == 200:
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        me_response = requests.get("http://localhost:8000/auth/me", headers=headers)
        print("User info response:", me_response.status_code, me_response.json())
        
    # Test invalid login
    print("\n--- Testing Invalid Login ---")
    invalid_login_data = {
        "username": "invaliduser",
        "password": "wrongpassword"
    }
    response = requests.post("http://localhost:8000/auth/login-custom", json=invalid_login_data)
    print("Invalid login response:", response.status_code, response.json())
    
except Exception as e:
    print("Error:", str(e))