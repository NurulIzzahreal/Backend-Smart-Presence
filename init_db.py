from sqlalchemy.orm import Session
from app.core.database import engine, Base, SessionLocal
from app.core.crud import create_user
from app.models.user import UserCreate

# Import all models to ensure they are registered with Base
from app.models import user, attendance

# Create tables
Base.metadata.create_all(bind=engine)

# Create a session
db = SessionLocal()

try:
    # Create sample users
    student_user = UserCreate(
        username="student1",
        email="student1@example.com",
        full_name="Student One",
        role="student",
        password="pass123"
    )
    
    teacher_user = UserCreate(
        username="teacher1",
        email="teacher1@example.com",
        full_name="Teacher One",
        role="teacher",
        password="pass123"
    )
    
    # Check if users already exist
    from app.core.crud import get_user_by_username
    if not get_user_by_username(db, username="student1"):
        create_user(db, student_user)
        print("Created student user")
    
    if not get_user_by_username(db, username="teacher1"):
        create_user(db, teacher_user)
        print("Created teacher user")
        
    print("Database initialized with sample data")
    
finally:
    db.close()