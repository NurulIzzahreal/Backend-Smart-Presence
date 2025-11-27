import requests

BASE_URL = "http://localhost:8000"

# Test login
print("--- Testing Login ---")
login_data = {
    "username": "student1",
    "password": "pass123"
}

response = requests.post(f"{BASE_URL}/auth/login-custom", json=login_data)
print("Status:", response.status_code)
if response.status_code == 200:
    token_data = response.json()
    print("Token:", token_data["access_token"])
    
    # Test getting user info
    print("\n--- Testing Get User Info ---")
    headers = {"Authorization": f"Bearer {token_data['access_token']}"}
    response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
    print("Status:", response.status_code)
    try:
        print("Response:", response.json())
    except:
        print("Response text:", response.text)
else:
    print("Error:", response.json())