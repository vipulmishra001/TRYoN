# TryMe API Documentation

## Overview

The TryMe API provides endpoints for virtual try-on functionality, allowing users to swap their face into product review images.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently no authentication required (for development). API key validation will be added in production.

## Endpoints

### 1. Upload Selfie

**POST** `/api/upload-selfie`

Upload user selfie for face swapping.

**Request:** `multipart/form-data`
- `file`: Image file (JPG, PNG, WebP, max 10MB)

**Response:**
```json
{
  "success": true,
  "file_id": "uuid-string",
  "filename": "selfie_uuid.jpg",
  "url": "/uploads/selfie_uuid.jpg",
  "width": 800,
  "height": 600
}
```

**Errors:**
- 400: Invalid file type or size
- 500: Processing error

### 2. Upload Product Image

**POST** `/api/upload-product-image`

Upload product review image for face swapping.

**Request:** `multipart/form-data`
- `file`: Image file (JPG, PNG, WebP, max 10MB)

**Response:**
```json
{
  "success": true,
  "file_id": "uuid-string",
  "filename": "product_uuid.jpg",
  "url": "/uploads/product_uuid.jpg",
  "width": 800,
  "height": 600
}
```

### 3. Scrape Product

**POST** `/api/scrape-product`

Scrape product information and review images from supported retailers.

**Request:**
```json
{
  "url": "https://www.amazon.com/dp/..."
}
```

**Response:**
```json
{
  "title": "Product Name",
  "price": "$29.99",
  "description": "Product description",
  "image_urls": ["https://.../image1.jpg"],
  "review_images": ["https://.../review1.jpg"]
}
```

**Supported Domains:**
- amazon.com
- myntra.com
- flipkart.com

### 4. Start Face Swap

**POST** `/api/swap-face`

Start the face swapping process.

**Request:**
```json
{
  "selfie_file_id": "uuid-string",
  "product_image_urls": ["https://.../review1.jpg"],
  "preserve_lighting": true,
  "preserve_pose": true
}
```

**Response:**
```json
{
  "job_id": "job-uuid-string",
  "status": "pending",
  "message": "Face swap job started"
}
```

### 5. Get Job Status

**GET** `/api/job-status/{job_id}`

Check the status of a face swap job.

**Response:**
```json
{
  "job_id": "job-uuid-string",
  "status": "completed",
  "progress": 100,
  "result_urls": ["/uploads/watermarked_result.jpg"],
  "error_message": null
}
```

**Status Values:**
- `pending`: Job queued
- `processing`: Face swap in progress
- `completed`: Job finished successfully
- `failed`: Job failed

### 6. Cleanup

**DELETE** `/api/cleanup/{file_id}`

Clean up uploaded files by file ID.

**Response:**
```json
{
  "success": true,
  "message": "Deleted 2 files",
  "files": ["/uploads/selfie_uuid.jpg"]
}
```

**DELETE** `/api/cleanup-job/{job_id}`

Clean up job and associated files.

## Error Handling

All endpoints return appropriate HTTP status codes and error messages:

```json
{
  "detail": "Error description"
}
```

Common error codes:
- 400: Bad Request (invalid input)
- 404: Not Found
- 500: Internal Server Error

## File Storage

- All uploaded files are stored in `/uploads` directory
- Files are automatically deleted after 24 hours
- Maximum file size: 10MB
- Supported formats: JPG, PNG, WebP

## Rate Limiting

Currently no rate limiting (development only).

## Webhook Support

Webhooks will be added for job completion notifications.

## SDK Examples

### JavaScript/Node.js

```javascript
// Upload selfie
const formData = new FormData();
formData.append('file', selfieFile);

const uploadResponse = await fetch('http://localhost:8000/api/upload-selfie', {
  method: 'POST',
  body: formData
});

const { file_id } = await uploadResponse.json();

// Start face swap
const swapResponse = await fetch('http://localhost:8000/api/swap-face', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    selfie_file_id: file_id,
    product_image_urls: ['https://example.com/review.jpg']
  })
});

const { job_id } = await swapResponse.json();

// Check status
const statusResponse = await fetch(`http://localhost:8000/api/job-status/${job_id}`);
const status = await statusResponse.json();
```

### Python

```python
import requests

# Upload selfie
with open('selfie.jpg', 'rb') as f:
    files = {'file': f}
    upload_response = requests.post('http://localhost:8000/api/upload-selfie', files=files)
    file_id = upload_response.json()['file_id']

# Start face swap
swap_data = {
    'selfie_file_id': file_id,
    'product_image_urls': ['https://example.com/review.jpg']
}
swap_response = requests.post('http://localhost:8000/api/swap-face', json=swap_data)
job_id = swap_response.json()['job_id']

# Check status
status_response = requests.get(f'http://localhost:8000/api/job-status/{job_id}')
status = status_response.json()
```

## Testing

Use the provided test files or upload your own images for testing.

## Support

For API support, contact the development team.
