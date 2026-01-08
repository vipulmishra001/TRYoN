# TryMe Installation Guide

## System Requirements

- Node.js 18+ 
- Python 3.9+
- 8GB+ RAM recommended
- CUDA-compatible GPU (optional but recommended for AI processing)

## Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd TRYoN
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration
```

### 3. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Set up environment variables
cp .env.local.example .env.local
# Edit .env.local if needed
```

### 4. Start the Applications

**Backend:**
```bash
cd backend
python main.py
```
The API will be available at `http://localhost:8000`

**Frontend:**
```bash
cd frontend
npm run dev
```
The web app will be available at `http://localhost:3000`

### 5. Verify Installation

1. Open `http://localhost:3000` in your browser
2. Open `http://localhost:8000/docs` for API documentation
3. Test uploading a selfie and product link

## Detailed Setup

### Backend Configuration

Edit `backend/.env`:

```env
API_KEY=your_secure_api_key_here
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760
ALLOWED_DOMAINS=amazon.com,myntra.com,flipkart.com
```

### Frontend Configuration

Edit `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Optional: GPU Setup

For optimal AI performance, install CUDA:

1. Install NVIDIA CUDA Toolkit (11.8+ recommended)
2. Install cuDNN
3. Install PyTorch with CUDA support:
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

## Development

### Running Tests

**Backend:**
```bash
cd backend
python -m pytest
```

**Frontend:**
```bash
cd frontend
npm test
```

### Code Formatting

**Backend:**
```bash
cd backend
black .
flake8 .
```

**Frontend:**
```bash
cd frontend
npm run lint
npm run format
```

## Production Deployment

### Backend (Docker)

```dockerfile
# Dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t tryme-backend .
docker run -p 8000:8000 tryme-backend
```

### Frontend (Docker)

```dockerfile
# frontend/Dockerfile
FROM node:18-alpine

WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production

COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=0 /app/out /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf

EXPOSE 80
```

### Environment Variables for Production

**Backend (.env):**
```env
API_KEY=production_secure_key
UPLOAD_DIR=/app/uploads
MAX_FILE_SIZE=10485760
ALLOWED_DOMAINS=amazon.com,myntra.com,flipkart.com
ENVIRONMENT=production
```

**Frontend (.env.local):**
```env
NEXT_PUBLIC_API_URL=https://your-api-domain.com
```

## Troubleshooting

### Common Issues

1. **Port already in use**
   - Change port in `main.py` (backend) or `package.json` (frontend)

2. **Module not found errors**
   - Ensure virtual environment is activated
   - Run `pip install -r requirements.txt` again

3. **Face detection not working**
   - Install MediaPipe: `pip install mediapipe`
   - Check if camera/webcam permissions are enabled

4. **Memory errors**
   - Reduce `MAX_FILE_SIZE` in `.env`
   - Close other applications
   - Use machine with more RAM

5. **GPU not detected**
   - Verify CUDA installation
   - Reinstall PyTorch with CUDA support
   - Check NVIDIA driver version

### Logs

**Backend logs:** Check console output or add logging:
```python
import logging
logging.basicConfig(level=logging.INFO)
```

**Frontend logs:** Check browser developer console

## Support

For installation issues:
1. Check this guide first
2. Review error logs
3. Search existing issues
4. Contact development team

## Next Steps

After successful installation:

1. Test with sample images
2. Review API documentation at `/docs`
3. Customize UI components
4. Add supported retailers
5. Configure production deployment
