from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

# Import your modules
import models
import database

# Import routers
from routes import (
    auth_router,
    detection_router,
    incidents_router,
    admin_router,
    notifications_router,
    reports_router,
    camera_router,
    stream_router,
    live_detection_router,
    alerts_router,
    api_detect_router,
)

# Create database tables
models.Base.metadata.create_all(bind=database.engine)

# Safely migrate existing SQLite table columns
def migrate_db():
    from sqlalchemy import text
    with database.engine.connect() as conn:
        for col, col_type in [("frame_number", "INTEGER"), ("timestamp", "DATETIME"), ("user_id", "INTEGER"), ("camera_id", "INTEGER"), ("report_id", "INTEGER")]:
            try:
                conn.execute(text(f"ALTER TABLE detections ADD COLUMN {col} {col_type}"))
                conn.commit()
            except Exception:
                pass
migrate_db()

# Initialize FastAPI app
app = FastAPI(title="Smart Surveillance API - Pro")

# Enable CORS (allow all for development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ⚠️ Change in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create folders if not exist
os.makedirs("uploads/reports", exist_ok=True)
os.makedirs("uploads/media", exist_ok=True)
os.makedirs("uploads/snapshots", exist_ok=True)
os.makedirs("uploads/recordings", exist_ok=True)

# Serve static files
app.mount("/static/reports", StaticFiles(directory="uploads/reports"), name="reports")
app.mount("/static/snapshots", StaticFiles(directory="uploads/snapshots"), name="snapshots")
app.mount("/static/media", StaticFiles(directory="uploads/media"), name="media")
app.mount("/static/recordings", StaticFiles(directory="uploads/recordings"), name="recordings")

# Include routers
app.include_router(auth_router.router)
app.include_router(detection_router.router)
app.include_router(incidents_router.router)
app.include_router(admin_router.router)
app.include_router(notifications_router.router)
app.include_router(reports_router.router)
app.include_router(camera_router.router)
app.include_router(stream_router.router)
app.include_router(live_detection_router.router)
app.include_router(alerts_router.router)
app.include_router(api_detect_router.router)

# Root endpoint
@app.get("/")
def root():
    return {"message": "Welcome to the Smart Surveillance API (Pro Edition)"}