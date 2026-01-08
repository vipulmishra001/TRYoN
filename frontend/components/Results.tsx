'use client'

import { useState } from 'react'
import { Download, ShoppingCart, ExternalLink, Loader2, RefreshCw } from 'lucide-react'

interface ResultsProps {
  images: string[]
  loading: boolean
  productUrl: string
}

export default function Results({ images, loading, productUrl }: ResultsProps) {
  const [selectedImage, setSelectedImage] = useState<number>(0)

  const handleDownload = (imageUrl: string, index: number) => {
    const link = document.createElement('a')
    link.href = imageUrl
    link.download = `tryme-preview-${index + 1}.jpg`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
  }

  const handleBuyProduct = () => {
    window.open(productUrl, '_blank')
  }

  const handleRegenerate = () => {
    // Add regeneration logic here
    console.log('Regenerating images...')
  }

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow-lg p-8">
        <div className="text-center">
          <Loader2 className="w-16 h-16 mx-auto mb-4 text-primary animate-spin" />
          <h2 className="text-2xl font-semibold text-gray-900 mb-2">
            Creating Your Preview
          </h2>
          <p className="text-gray-600 mb-4">
            Our AI is working to swap your face into the product photos...
          </p>
          <div className="bg-gray-100 rounded-lg p-4 max-w-md mx-auto">
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>Detecting faces...</span>
                <span className="text-green-600">✓</span>
              </div>
              <div className="flex justify-between text-sm">
                <span>Analyzing pose...</span>
                <span className="text-green-600">✓</span>
              </div>
              <div className="flex justify-between text-sm">
                <span>Swapping faces...</span>
                <span className="text-blue-600 animate-pulse">Processing...</span>
              </div>
              <div className="flex justify-between text-sm">
                <span>Finalizing results...</span>
                <span className="text-gray-400">Pending</span>
              </div>
            </div>
          </div>
          <p className="text-xs text-gray-500 mt-4">
            This usually takes 10-30 seconds
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-lg shadow-lg p-8">
      <div className="text-center mb-6">
        <h2 className="text-2xl font-semibold text-gray-900 mb-2">
          Your Try-On Results
        </h2>
        <p className="text-gray-600">
          Here's how you look wearing this product!
        </p>
      </div>

      {images.length > 0 ? (
        <>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
            {images.map((image, index) => (
              <div
                key={index}
                className={`relative cursor-pointer rounded-lg overflow-hidden border-2 transition-all ${
                  selectedImage === index
                    ? 'border-primary shadow-lg'
                    : 'border-gray-200 hover:border-gray-300'
                }`}
                onClick={() => setSelectedImage(index)}
              >
                <img
                  src={image}
                  alt={`Try-on result ${index + 1}`}
                  className="w-full h-80 object-cover"
                />
                <div className="watermark">Preview only</div>
                <div className="absolute top-2 left-2 bg-black bg-opacity-50 text-white px-2 py-1 rounded text-xs">
                  Option {index + 1}
                </div>
              </div>
            ))}
          </div>

          <div className="bg-gray-50 rounded-lg p-6 mb-6">
            <h3 className="font-medium text-gray-900 mb-4">Selected Preview</h3>
            <div className="relative inline-block">
              <img
                src={images[selectedImage]}
                alt="Selected try-on result"
                className="w-full max-w-md mx-auto rounded-lg shadow-md"
              />
              <div className="watermark">Preview only</div>
            </div>
          </div>

          <div className="flex flex-col sm:flex-row gap-3">
            <button
              onClick={() => handleDownload(images[selectedImage], selectedImage)}
              className="flex-1 bg-gray-100 text-gray-700 py-3 rounded-lg hover:bg-gray-200 transition-colors flex items-center justify-center"
            >
              <Download className="w-5 h-5 mr-2" />
              Download Preview
            </button>
            
            <button
              onClick={handleRegenerate}
              className="flex-1 bg-gray-100 text-gray-700 py-3 rounded-lg hover:bg-gray-200 transition-colors flex items-center justify-center"
            >
              <RefreshCw className="w-5 h-5 mr-2" />
              Try Again
            </button>
            
            <button
              onClick={handleBuyProduct}
              className="flex-1 bg-primary text-white py-3 rounded-lg hover:bg-blue-600 transition-colors flex items-center justify-center"
            >
              <ShoppingCart className="w-5 h-5 mr-2" />
              Buy Product
            </button>
          </div>

          <div className="mt-6 bg-blue-50 border border-blue-200 rounded-lg p-4">
            <div className="flex items-start">
              <ExternalLink className="w-5 h-5 mr-2 text-blue-600 mt-0.5" />
              <div className="text-sm">
                <p className="font-medium text-gray-900 mb-1">Ready to buy?</p>
                <p className="text-gray-600">
                  Click "Buy Product" to visit the original product page and complete your purchase.
                </p>
              </div>
            </div>
          </div>
        </>
      ) : (
        <div className="text-center py-8">
          <p className="text-gray-500">No results available yet.</p>
        </div>
      )}

      <div className="mt-6 text-center">
        <button
          onClick={() => window.history.back()}
          className="text-gray-500 hover:text-gray-700 underline text-sm"
        >
          Start over
        </button>
      </div>

      <div className="mt-4 text-xs text-gray-500 text-center">
        <p>All images are watermarked and for preview purposes only.</p>
        <p className="mt-1">Images will be automatically deleted after 24 hours.</p>
      </div>
    </div>
  )
}
