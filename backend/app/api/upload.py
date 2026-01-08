from fastapi import APIRouter, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
import os
import uuid
from pathlib import Path
from PIL import Image
import io

from app.core.config import settings

router = APIRouter()

@router.post("/upload-selfie")
async def upload_selfie(file: UploadFile = File(...)):
    """
    Upload user selfie for face swapping
    """
    # Validate file type
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Check file size
    file_content = await file.read()
    if len(file_content) > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large")
    
    # Validate image format and dimensions
    try:
        image = Image.open(io.BytesIO(file_content))
        
        # Basic validation - check if image has reasonable dimensions
        width, height = image.size
        if width < 100 or height < 100:
            raise HTTPException(status_code=400, detail="Image too small")
        if width > 4096 or height > 4096:
            raise HTTPException(status_code=400, detail="Image too large")
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        filename = f"selfie_{file_id}.jpg"
        file_path = Path(settings.UPLOAD_DIR) / filename
        
        # Save image with compression
        image.save(file_path, 'JPEG', quality=85, optimize=True)
        
        return {
            "success": True,
            "file_id": file_id,
            "filename": filename,
            "url": f"/uploads/{filename}",
            "width": width,
            "height": height
        }
        
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

@router.post("/upload-product-image")
async def upload_product_image(file: UploadFile = File(...)):
    """
    Upload product review image for face swapping
    """
    # Similar validation as selfie upload
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    file_content = await file.read()
    if len(file_content) > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large")
    
    try:
        image = Image.open(io.BytesIO(file_content))
        
        width, height = image.size
        if width < 100 or height < 100:
            raise HTTPException(status_code=400, detail="Image too small")
        if width > 4096 or height > 4096:
            raise HTTPException(status_code=400, detail="Image too large")
        
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        file_id = str(uuid.uuid4())
        filename = f"product_{file_id}.jpg"
        file_path = Path(settings.UPLOAD_DIR) / filename
        
        image.save(file_path, 'JPEG', quality=85, optimize=True)
        
        return {
            "success": True,
            "file_id": file_id,
            "filename": filename,
            "url": f"/uploads/{filename}",
            "width": width,
            "height": height
        }
        
    except Exception as e:
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

@router.delete("/cleanup/{file_id}")
async def cleanup_file(file_id: str):
    """
    Clean up uploaded file by ID
    """
    try:
        # Find and delete files with this ID
        upload_dir = Path(settings.UPLOAD_DIR)
        deleted_files = []
        
        for file_path in upload_dir.glob(f"*{file_id}*"):
            if file_path.is_file():
                file_path.unlink()
                deleted_files.append(str(file_path))
        
        if deleted_files:
            return {
                "success": True,
                "message": f"Deleted {len(deleted_files)} files",
                "files": deleted_files
            }
        else:
            return {
                "success": False,
                "message": "No files found with this ID"
            }
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error cleaning up files: {str(e)}")
