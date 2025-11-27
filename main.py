from fastapi import FastAPI
from app.routers import auth

app = FastAPI(title="Smart Presence Backend", description="Backend API for Smart Presence (Absensi Cerdas) application")

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])

@app.get("/")
def home():
    return {"message": "Backend Smart Presence berjalan!"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)