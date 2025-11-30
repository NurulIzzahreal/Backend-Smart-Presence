from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import traceback
import logging
from app.core.database import engine, Base
from app.routers import users, auth, attendance, class_sessions, attendance_stats, face_recognition
from app.core.logging import get_logger

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Presence API", description="API for Smart Presence (Absensi Cerdas) application")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create logger for main app
app_logger = get_logger(__name__)

# Include routers
app.include_router(users.router)
app.include_router(auth.router, prefix="/auth")
app.include_router(attendance.router)
app.include_router(class_sessions.router)
app.include_router(attendance_stats.router)
app.include_router(face_recognition.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Smart Presence API"}

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    app_logger.error(f"Global exception handler caught: {exc}")
    app_logger.error(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )