from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import os
from dotenv import load_dotenv
import uuid
import shutil
from pathlib import Path

from app.api import upload, product, faceswap
from app.core.config import settings

load_dotenv()

app = FastAPI(
    title="TryMe API",
    description="Virtual try-on API for face swapping in product images",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Include routers
app.include_router(upload.router, prefix="/api", tags=["upload"])
app.include_router(product.router, prefix="/api", tags=["product"])
app.include_router(faceswap.router, prefix="/api", tags=["faceswap"])

@app.on_event("startup")
async def startup_event():
    # Create upload directory if it doesn't exist
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(exist_ok=True)
    
    # Clean up old files on startup
    cleanup_old_files()

def cleanup_old_files():
    """Clean up files older than 24 hours"""
    import time
    current_time = time.time()
    upload_dir = Path(settings.UPLOAD_DIR)
    
    for file_path in upload_dir.glob("*"):
        if file_path.is_file():
            file_age = current_time - file_path.stat().st_mtime
            if file_age > 86400:  # 24 hours in seconds
                try:
                    file_path.unlink()
                    print(f"Cleaned up old file: {file_path}")
                except Exception as e:
                    print(f"Error cleaning up file {file_path}: {e}")

@app.get("/")
async def root():
    return {"message": "TryMe API is running", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "TryMe API"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
