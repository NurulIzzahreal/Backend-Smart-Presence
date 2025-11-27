from typing import Optional
from pydantic import BaseModel

class User(BaseModel):
    id: Optional[int] = None
    username: str
    email: Optional[str] = None
    full_name: Optional[str] = None
    role: str  # "student" or "teacher"
    disabled: Optional[bool] = None

class UserInDB(User):
    hashed_password: str