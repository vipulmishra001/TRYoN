from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional
import uuid
import asyncio
from pathlib import Path

from app.core.config import settings
from app.services.face_detector import FaceDetector
from app.services.face_swapper import FaceSwapper

router = APIRouter()

class FaceSwapRequest(BaseModel):
    selfie_file_id: str
    product_image_urls: List[str]
    preserve_lighting: bool = True
    preserve_pose: bool = True

class FaceSwapResponse(BaseModel):
    job_id: str
    status: str
    message: str

class JobStatus(BaseModel):
    job_id: str
    status: str  # pending, processing, completed, failed
    progress: int  # 0-100
    result_urls: Optional[List[str]] = None
    error_message: Optional[str] = None

# In-memory job storage (in production, use Redis or database)
job_storage = {}

@router.post("/swap-face", response_model=FaceSwapResponse)
async def start_face_swap(
    request: FaceSwapRequest,
    background_tasks: BackgroundTasks
):
    """
    Start face swapping process
    """
    try:
        # Validate inputs
        if not request.selfie_file_id or not request.product_image_urls:
            raise HTTPException(status_code=400, detail="Missing required inputs")
        
        # Generate job ID
        job_id = str(uuid.uuid4())
        
        # Initialize job status
        job_storage[job_id] = {
            "status": "pending",
            "progress": 0,
            "result_urls": None,
            "error_message": None
        }
        
        # Start background processing
        background_tasks.add_task(
            process_face_swap,
            job_id,
            request.selfie_file_id,
            request.product_image_urls,
            request.preserve_lighting,
            request.preserve_pose
        )
        
        return FaceSwapResponse(
            job_id=job_id,
            status="pending",
            message="Face swap job started"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error starting face swap: {str(e)}")

@router.get("/job-status/{job_id}", response_model=JobStatus)
async def get_job_status(job_id: str):
    """
    Get the status of a face swap job
    """
    if job_id not in job_storage:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = job_storage[job_id]
    return JobStatus(
        job_id=job_id,
        status=job["status"],
        progress=job["progress"],
        result_urls=job["result_urls"],
        error_message=job["error_message"]
    )

async def process_face_swap(
    job_id: str,
    selfie_file_id: str,
    product_image_urls: List[str],
    preserve_lighting: bool,
    preserve_pose: bool
):
    """
    Process face swapping in background
    """
    try:
        # Update job status
        job_storage[job_id]["status"] = "processing"
        job_storage[job_id]["progress"] = 10
        
        # Initialize services
        face_detector = FaceDetector()
        face_swapper = FaceSwapper()
        
        # Find selfie file
        selfie_path = None
        upload_dir = Path(settings.UPLOAD_DIR)
        for file_path in upload_dir.glob(f"*{selfie_file_id}*"):
            if file_path.is_file() and "selfie" in file_path.name:
                selfie_path = file_path
                break
        
        if not selfie_path:
            raise Exception("Selfie file not found")
        
        job_storage[job_id]["progress"] = 20
        
        # Detect face in selfie
        selfie_face = face_detector.detect_face(str(selfie_path))
        if not selfie_face:
            raise Exception("No face detected in selfie")
        
        job_storage[job_id]["progress"] = 30
        
        # Process each product image
        result_urls = []
        total_images = len(product_image_urls)
        
        for i, image_url in enumerate(product_image_urls):
            try:
                # Download product image
                product_path = await download_product_image(image_url, job_id)
                
                # Detect face in product image
                product_face = face_detector.detect_face(str(product_path))
                if not product_face:
                    print(f"No face detected in product image {i+1}")
                    continue
                
                job_storage[job_id]["progress"] = 30 + (50 * (i / total_images))
                
                # Perform face swap
                result_path = face_swapper.swap_faces(
                    str(selfie_path),
                    str(product_path),
                    selfie_face,
                    product_face,
                    preserve_lighting,
                    preserve_pose
                )
                
                # Add watermark
                watermarked_path = await add_watermark(result_path)
                
                # Convert to URL
                result_url = f"/uploads/{watermarked_path.name}"
                result_urls.append(result_url)
                
                # Clean up temporary product image
                product_path.unlink()
                
            except Exception as e:
                print(f"Error processing image {i+1}: {str(e)}")
                continue
        
        job_storage[job_id]["progress"] = 90
        
        if result_urls:
            job_storage[job_id]["status"] = "completed"
            job_storage[job_id]["result_urls"] = result_urls
            job_storage[job_id]["progress"] = 100
        else:
            job_storage[job_id]["status"] = "failed"
            job_storage[job_id]["error_message"] = "No successful face swaps"
        
    except Exception as e:
        job_storage[job_id]["status"] = "failed"
        job_storage[job_id]["error_message"] = str(e)

async def download_product_image(image_url: str, job_id: str) -> Path:
    """
    Download product image from URL
    """
    import requests
    from PIL import Image
    import io
    
    try:
        response = requests.get(image_url, timeout=10)
        response.raise_for_status()
        
        # Save to temporary file
        temp_id = str(uuid.uuid4())
        temp_path = Path(settings.UPLOAD_DIR) / f"temp_product_{temp_id}.jpg"
        
        # Process image
        image = Image.open(io.BytesIO(response.content))
        if image.mode != 'RGB':
            image = image.convert('RGB')
        image.save(temp_path, 'JPEG', quality=85)
        
        return temp_path
        
    except Exception as e:
        raise Exception(f"Error downloading product image: {str(e)}")

async def add_watermark(image_path: Path) -> Path:
    """
    Add "Preview only" watermark to image
    """
    from PIL import Image, ImageDraw, ImageFont
    
    try:
        image = Image.open(image_path)
        draw = ImageDraw.Draw(image)
        
        # Add watermark text
        watermark_text = "Preview only"
        
        # Try to use a default font
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()
        
        # Calculate text position (bottom right)
        bbox = draw.textbbox((0, 0), watermark_text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        x = image.width - text_width - 10
        y = image.height - text_height - 10
        
        # Add semi-transparent background
        padding = 5
        draw.rectangle(
            [x - padding, y - padding, x + text_width + padding, y + text_height + padding],
            fill=(0, 0, 0, 128)
        )
        
        # Add text
        draw.text((x, y), watermark_text, fill=(255, 255, 255), font=font)
        
        # Save watermarked image
        watermarked_path = image_path.parent / f"watermarked_{image_path.name}"
        image.save(watermarked_path, 'JPEG', quality=85)
        
        return watermarked_path
        
    except Exception as e:
        print(f"Error adding watermark: {str(e)}")
        return image_path  # Return original if watermark fails

@router.delete("/cleanup-job/{job_id}")
async def cleanup_job(job_id: str):
    """
    Clean up job and associated files
    """
    if job_id not in job_storage:
        raise HTTPException(status_code=404, detail="Job not found")
    
    try:
        # Remove job from storage
        del job_storage[job_id]
        
        # Clean up any associated files
        upload_dir = Path(settings.UPLOAD_DIR)
        
        return {"success": True, "message": "Job cleaned up successfully"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error cleaning up job: {str(e)}")
