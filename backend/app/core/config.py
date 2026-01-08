from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # API Configuration
    API_KEY: str = os.getenv("API_KEY", "your_api_key_here")
    
    # File Upload Configuration
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "./uploads")
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", "10485760"))  # 10MB
    
    # Allowed domains for product URLs
    ALLOWED_DOMAINS: List[str] = [
        "amazon.com",
        "myntra.com", 
        "flipkart.com"
    ]
    
    # AI Model Configuration
    FACE_DETECTION_MODEL: str = "retinaface"
    FACE_SWAP_MODEL: str = "simswap"
    
    # Processing Configuration
    MAX_CONCURRENT_JOBS: int = 3
    JOB_TIMEOUT: int = 300  # 5 minutes
    
    # Cleanup Configuration
    CLEANUP_INTERVAL: int = 3600  # 1 hour in seconds
    FILE_RETENTION_TIME: int = 86400  # 24 hours in seconds
    
    class Config:
        env_file = ".env"

settings = Settings()
