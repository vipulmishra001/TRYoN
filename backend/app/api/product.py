from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl
from typing import List, Optional
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import time

from app.core.config import settings

router = APIRouter()

class ProductUrl(BaseModel):
    url: HttpUrl

class ProductInfo(BaseModel):
    title: str
    price: Optional[str] = None
    description: Optional[str] = None
    image_urls: List[str]
    review_images: List[str]

@router.post("/scrape-product", response_model=ProductInfo)
async def scrape_product(product_url: ProductUrl):
    """
    Scrape product information and review images from supported retailers
    """
    url = str(product_url.url)
    
    # Validate domain
    domain = urlparse(url).netloc.lower()
    if not any(allowed in domain for allowed in settings.ALLOWED_DOMAINS):
        raise HTTPException(
            status_code=400, 
            detail=f"Domain not supported. Allowed domains: {', '.join(settings.ALLOWED_DOMAINS)}"
        )
    
    try:
        # Add headers to mimic browser
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract product info based on domain
        if 'amazon.com' in domain:
            return await parse_amazon_product(soup, url)
        elif 'myntra.com' in domain:
            return await parse_myntra_product(soup, url)
        elif 'flipkart.com' in domain:
            return await parse_flipkart_product(soup, url)
        else:
            raise HTTPException(status_code=400, detail="Unsupported domain")
            
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Error fetching product: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing product: {str(e)}")

async def parse_amazon_product(soup: BeautifulSoup, url: str) -> ProductInfo:
    """Parse Amazon product page"""
    try:
        # Product title
        title_elem = soup.find('span', {'id': 'productTitle'})
        title = title_elem.get_text().strip() if title_elem else "Unknown Product"
        
        # Price
        price_elem = soup.find('span', {'class': 'a-price-whole'})
        price = price_elem.get_text().strip() if price_elem else None
        
        # Main product image
        main_img_elem = soup.find('img', {'id': 'landingImage'})
        main_image = main_img_elem.get('src') if main_img_elem else None
        
        # Additional product images
        product_images = []
        if main_image:
            product_images.append(main_image)
        
        # Find review images (mock for now - would need more sophisticated scraping)
        review_images = await get_amazon_review_images(url)
        
        return ProductInfo(
            title=title,
            price=price,
            description=None,
            image_urls=product_images,
            review_images=review_images
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing Amazon product: {str(e)}")

async def parse_myntra_product(soup: BeautifulSoup, url: str) -> ProductInfo:
    """Parse Myntra product page"""
    try:
        # Product title
        title_elem = soup.find('h1', {'class': 'pdp-title'})
        title = title_elem.get_text().strip() if title_elem else "Unknown Product"
        
        # Price
        price_elem = soup.find('span', {'class': 'pdp-price'})
        price = price_elem.get_text().strip() if price_elem else None
        
        # Main product image
        main_img_elem = soup.find('img', {'class': 'image-grid-image'})
        main_image = main_img_elem.get('src') if main_img_elem else None
        
        product_images = []
        if main_image:
            product_images.append(main_image)
        
        # Mock review images for now
        review_images = []
        
        return ProductInfo(
            title=title,
            price=price,
            description=None,
            image_urls=product_images,
            review_images=review_images
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing Myntra product: {str(e)}")

async def parse_flipkart_product(soup: BeautifulSoup, url: str) -> ProductInfo:
    """Parse Flipkart product page"""
    try:
        # Product title
        title_elem = soup.find('span', {'class': 'B_NuCI'})
        title = title_elem.get_text().strip() if title_elem else "Unknown Product"
        
        # Price
        price_elem = soup.find('div', {'class': '_30jeq3'})
        price = price_elem.get_text().strip() if price_elem else None
        
        # Main product image
        main_img_elem = soup.find('img', {'class': '_396cs4'})
        main_image = main_img_elem.get('src') if main_img_elem else None
        
        product_images = []
        if main_image:
            product_images.append(main_image)
        
        # Mock review images for now
        review_images = []
        
        return ProductInfo(
            title=title,
            price=price,
            description=None,
            image_urls=product_images,
            review_images=review_images
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error parsing Flipkart product: {str(e)}")

async def get_amazon_review_images(url: str) -> List[str]:
    """
    Get review images from Amazon product page
    This is a simplified version - in production, you'd need more sophisticated scraping
    """
    # Mock implementation - return placeholder images
    # In reality, you'd scrape the customer review photos section
    mock_review_images = [
        "https://via.placeholder.com/400x600/FF6B6B/FFFFFF?text=Review+1",
        "https://via.placeholder.com/400x600/4ECDC4/FFFFFF?text=Review+2",
        "https://via.placeholder.com/400x600/45B7D1/FFFFFF?text=Review+3"
    ]
    
    # Filter for images that contain people (mock filter)
    human_review_images = [img for img in mock_review_images if "Review" in img]
    
    return human_review_images[:3]  # Return max 3 review images

@router.get("/product-info/{product_id}")
async def get_product_info(product_id: str):
    """
    Get cached product information by ID
    """
    # This would typically fetch from a database
    return {"message": "Product info endpoint", "product_id": product_id}
