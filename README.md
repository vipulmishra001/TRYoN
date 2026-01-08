# TryMe - Virtual Try-On Using Real Review Photos

**Tagline:** "See yourself before you buy."

## Overview

TryMe allows users to see themselves wearing products inside real customer photos by swapping their face onto review images while preserving clothes, pose, lighting, and realism.

## Core Workflow

1. **User uploads** a clear selfie (front-facing, neutral expression)
2. **User pastes** a product link (Amazon, Myntra, etc.)
3. **System** scrapes real review images and filters for human models
4. **AI** replaces the model's face with the user's face while preserving pose, clothes, and lighting
5. **User** views results and can purchase the product

## Architecture

### Frontend (Next.js)
- React components for selfie upload
- Product link input
- Results display and comparison

### Backend (FastAPI)
- Web scraping for product review images
- AI model integration
- Image processing and storage
- API endpoints

### AI Layer
- Face detection: RetinaFace / MediaPipe
- Face swap: SimSwap / FaceShifter
- Blending: Poisson blending or GAN-based refinement

## Features

- ✅ Real review image integration
- ✅ Identity-preserving face swapping
- ✅ Pose and lighting preservation
- ✅ Ethical guardrails and consent system
- ✅ Temporary image storage (24-hour auto-delete)
- ✅ Affiliate commission integration

## MVP Scope

**Included:**
- Tops only (shirts, t-shirts)
- Front-facing review photos
- One image per product

**Future:**
- Video support
- 3D/AR integration
- Multiple poses
- Full outfit categories

## Legal & Ethical

- Only user's own face uploads
- Only product review image swapping
- Explicit consent required
- "Preview only" watermark
- No celebrities or private images

## Getting Started

### Prerequisites
- Node.js 18+
- Python 3.9+
- CUDA (for GPU acceleration)

### Installation

1. Clone the repository
2. Install frontend dependencies:
   ```bash
   cd frontend
   npm install
   ```
3. Install backend dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
4. Set up environment variables
5. Start both services

### Environment Variables

**Frontend (.env.local):**
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**Backend (.env):**
```
API_KEY=your_api_key
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760
```

## Tech Stack

- **Frontend:** Next.js, React, TailwindCSS
- **Backend:** FastAPI, Python
- **AI:** PyTorch, OpenCV, MediaPipe
- **Database:** PostgreSQL (optional)
- **Storage:** Local filesystem (temporary)

## API Endpoints

- `POST /api/upload-selfie` - Upload user selfie
- `POST /api/scrape-product` - Scrape product review images
- `POST /api/swap-face` - Perform face swap
- `GET /api/results/{id}` - Get processed results

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## License

MIT License - see LICENSE file for details

## Contact

Project maintained by TryMe Team
