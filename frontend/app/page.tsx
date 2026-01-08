'use client'

import { useState } from 'react'
import ImageUpload from '@/components/ImageUpload'
import ProductLink from '@/components/ProductLink'
import Results from '@/components/Results'
import Consent from '@/components/Consent'

export default function Home() {
  const [step, setStep] = useState(1)
  const [selfieImage, setSelfieImage] = useState<File | null>(null)
  const [productUrl, setProductUrl] = useState('')
  const [consent, setConsent] = useState(false)
  const [results, setResults] = useState<string[]>([])

  const handleSelfieUpload = (file: File) => {
    setSelfieImage(file)
    setStep(2)
  }

  const handleProductSubmit = (url: string) => {
    setProductUrl(url)
    setStep(3)
  }

  const handleConsent = (agreed: boolean) => {
    setConsent(agreed)
    if (agreed) {
      generateResults()
    }
  }

  const generateResults = async () => {
    // API call to generate face-swapped images
    setStep(4)
    // Mock results for now
    setTimeout(() => {
      setResults(['/api/placeholder/400/600', '/api/placeholder/400/600'])
    }, 3000)
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50">
      <div className="container mx-auto px-4 py-8">
        <header className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            TryMe
          </h1>
          <p className="text-xl text-gray-600">
            See yourself before you buy
          </p>
        </header>

        <div className="max-w-2xl mx-auto">
          {step === 1 && (
            <ImageUpload onUpload={handleSelfieUpload} />
          )}
          
          {step === 2 && (
            <ProductLink onSubmit={handleProductSubmit} />
          )}
          
          {step === 3 && (
            <Consent onConsent={handleConsent} />
          )}
          
          {step === 4 && (
            <Results 
              images={results}
              loading={results.length === 0}
              productUrl={productUrl}
            />
          )}
        </div>

        <footer className="text-center mt-16 text-gray-500 text-sm">
          <p>© 2024 TryMe. All rights reserved.</p>
          <p className="mt-2">Preview only - not for commercial use</p>
        </footer>
      </div>
    </main>
  )
}
