from fastapi import FastAPI
from app.routers import auth, users, attendance
from app.core.database import engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Presence Backend", description="Backend API for Smart Presence (Absensi Cerdas) application")

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(users.router)
app.include_router(attendance.router)

@app.get("/")
def home():
    return {"message": "Backend Smart Presence berjalan!"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)