'use client'

import { useState } from 'react'
import { Link, AlertCircle, ShoppingBag } from 'lucide-react'

interface ProductLinkProps {
  onSubmit: (url: string) => void
}

export default function ProductLink({ onSubmit }: ProductLinkProps) {
  const [url, setUrl] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  const validateUrl = (url: string): boolean => {
    const allowedDomains = ['amazon.com', 'myntra.com', 'flipkart.com']
    try {
      const urlObj = new URL(url)
      return allowedDomains.some(domain => 
        urlObj.hostname.includes(domain)
      )
    } catch {
      return false
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!url.trim()) {
      setError('Please enter a product URL')
      return
    }

    if (!validateUrl(url)) {
      setError('Please enter a valid Amazon, Myntra, or Flipkart product URL')
      return
    }

    setError(null)
    setLoading(true)

    // Simulate API call to validate and fetch product
    setTimeout(() => {
      setLoading(false)
      onSubmit(url)
    }, 2000)
  }

  return (
    <div className="bg-white rounded-lg shadow-lg p-8">
      <div className="text-center mb-6">
        <h2 className="text-2xl font-semibold text-gray-900 mb-2">
          Add Product Link
        </h2>
        <p className="text-gray-600">
          Paste a product link from Amazon, Myntra, or Flipkart
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label htmlFor="product-url" className="block text-sm font-medium text-gray-700 mb-2">
            Product URL
          </label>
          <div className="relative">
            <Link className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
            <input
              id="product-url"
              type="url"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="https://www.amazon.com/dp/..."
              className="w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-transparent"
            />
          </div>
        </div>

        {error && (
          <div className="flex items-center text-red-600 bg-red-50 p-3 rounded-lg">
            <AlertCircle className="w-5 h-5 mr-2" />
            <span className="text-sm">{error}</span>
          </div>
        )}

        <button
          type="submit"
          disabled={loading}
          className="w-full bg-primary text-white py-3 rounded-lg hover:bg-blue-600 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center justify-center"
        >
          {loading ? (
            <>
              <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
              Fetching product...
            </>
          ) : (
            <>
              <ShoppingBag className="w-5 h-5 mr-2" />
              Continue
            </>
          )}
        </button>
      </form>

      <div className="mt-6 bg-gray-50 p-4 rounded-lg">
        <h3 className="font-medium text-gray-900 mb-2">Supported Retailers:</h3>
        <div className="grid grid-cols-3 gap-4 text-center">
          <div className="bg-white p-3 rounded border">
            <p className="text-sm font-medium">Amazon</p>
          </div>
          <div className="bg-white p-3 rounded border">
            <p className="text-sm font-medium">Myntra</p>
          </div>
          <div className="bg-white p-3 rounded border">
            <p className="text-sm font-medium">Flipkart</p>
          </div>
        </div>
        <p className="text-xs text-gray-500 mt-3">
          Currently supporting tops (shirts, t-shirts) only
        </p>
      </div>

      <div className="mt-4 text-center">
        <button
          onClick={() => window.history.back()}
          className="text-gray-500 hover:text-gray-700 underline text-sm"
        >
          Go back
        </button>
      </div>
    </div>
  )
}
