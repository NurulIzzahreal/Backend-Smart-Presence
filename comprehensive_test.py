import requests
import json

BASE_URL = "http://localhost:8000"

def test_home_endpoint():
    """Test the home endpoint"""
    print("--- Testing Home Endpoint ---")
    response = requests.get(f"{BASE_URL}/")
    print("Status:", response.status_code)
    print("Response:", response.json())
    print()

def test_user_registration():
    """Test user registration"""
    print("--- Testing User Registration ---")
    new_user = {
        "username": "testuser_new",
        "email": "testuser_new@example.com",
        "full_name": "Test User New",
        "role": "student",
        "password": "testpass123"
    }
    
    response = requests.post(f"{BASE_URL}/users/", json=new_user)
    print("Status:", response.status_code)
    if response.status_code == 201:
        print("Response:", response.json())
        return response.json()["id"]
    else:
        print("Error:", response.json())
    print()

def test_user_login(username, password):
    """Test user login and return token"""
    print(f"--- Testing Login for {username} ---")
    login_data = {
        "username": username,
        "password": password
    }
    
    response = requests.post(f"{BASE_URL}/auth/login-custom", json=login_data)
    print("Status:", response.status_code)
    if response.status_code == 200:
        token_data = response.json()
        print("Token:", token_data["access_token"])
        return token_data["access_token"]
    else:
        print("Error:", response.json())
    print()
    return None

def test_get_user_info(token):
    """Test getting user info with token"""
    print("--- Testing Get User Info ---")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
    print("Status:", response.status_code)
    if response.status_code == 200:
        print("User Info:", response.json())
        return response.json()
    else:
        print("Error:", response.json())
    print()

def test_get_all_users(token):
    """Test getting all users"""
    print("--- Testing Get All Users ---")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/users/", headers=headers)
    print("Status:", response.status_code)
    if response.status_code == 200:
        users = response.json()
        print(f"Found {len(users)} users")
        for user in users:
            print(f"  - {user['username']} ({user['role']})")
        return users
    else:
        print("Error:", response.json())
    print()

def test_create_attendance(token, user_id):
    """Test creating an attendance record"""
    print("--- Testing Create Attendance ---")
    headers = {"Authorization": f"Bearer {token}"}
    attendance_data = {
        "user_id": user_id,
        "status": "present",
        "location": "Main Building"
    }
    
    response = requests.post(f"{BASE_URL}/attendance/", json=attendance_data, headers=headers)
    print("Status:", response.status_code)
    if response.status_code == 201:
        attendance = response.json()
        print("Attendance Record:", attendance)
        return attendance["id"]
    else:
        print("Error:", response.json())
    print()
    return None

def test_get_attendance(token, attendance_id):
    """Test getting an attendance record"""
    print("--- Testing Get Attendance ---")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/attendance/{attendance_id}", headers=headers)
    print("Status:", response.status_code)
    if response.status_code == 200:
        attendance = response.json()
        print("Attendance Record:", attendance)
        return attendance
    else:
        print("Error:", response.json())
    print()

def test_get_user_attendances(token, user_id):
    """Test getting attendances for a specific user"""
    print("--- Testing Get User Attendances ---")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/attendance/user/{user_id}", headers=headers)
    print("Status:", response.status_code)
    if response.status_code == 200:
        attendances = response.json()
        print(f"Found {len(attendances)} attendance records for user {user_id}")
        for attendance in attendances:
            print(f"  - {attendance['date']}: {attendance['status']}")
        return attendances
    else:
        print("Error:", response.json())
    print()

def test_checkout_attendance(token, attendance_id):
    """Test checking out from an attendance record"""
    print("--- Testing Checkout Attendance ---")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(f"{BASE_URL}/attendance/{attendance_id}/checkout", headers=headers)
    print("Status:", response.status_code)
    if response.status_code == 200:
        attendance = response.json()
        print("Updated Attendance Record:", attendance)
        return attendance
    else:
        print("Error:", response.json())
    print()

if __name__ == "__main__":
    # Test home endpoint
    test_home_endpoint()
    
    # Test user registration
    user_id = test_user_registration()
    
    # Test login with existing user
    token = test_user_login("student1", "pass123")
    
    if token:
        # Test getting user info
        user_info = test_get_user_info(token)
        
        # Test getting all users
        users = test_get_all_users(token)
        
        # Test creating attendance
        attendance_id = test_create_attendance(token, 1)  # Use student1's user_id
        
        if attendance_id:
            # Test getting attendance
            attendance = test_get_attendance(token, attendance_id)
            
            # Test getting user attendances
            user_attendances = test_get_user_attendances(token, 1)
            
            # Test checkout
            checked_out = test_checkout_attendance(token, attendance_id)