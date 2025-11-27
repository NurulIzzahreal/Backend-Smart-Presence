from app.models.user import UserInDB
from app.core.security import get_password_hash

# Fake database for demonstration purposes
fake_users_db = {
    "student1": {
        "id": 1,
        "username": "student1",
        "full_name": "Student One",
        "email": "student1@example.com",
        "hashed_password": get_password_hash("pass123"),
        "role": "student",
        "disabled": False,
    },
    "teacher1": {
        "id": 2,
        "username": "teacher1",
        "full_name": "Teacher One",
        "email": "teacher1@example.com",
        "hashed_password": get_password_hash("pass123"),
        "role": "teacher",
        "disabled": False,
    },
}

def get_user(username: str):
    if username in fake_users_db:
        user_dict = fake_users_db[username]
        return UserInDB(**user_dict)
    return None

def authenticate_user(username: str, password: str):
    user = get_user(username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user

def verify_password(plain_password, hashed_password):
    from app.core.security import verify_password as verify_pwd
    return verify_pwd(plain_password, hashed_password)