'use client'

import { useState } from 'react'
import { Shield, AlertCircle, CheckCircle } from 'lucide-react'

interface ConsentProps {
  onConsent: (agreed: boolean) => void
}

export default function Consent({ onConsent }: ConsentProps) {
  const [agreed, setAgreed] = useState(false)
  const [submitted, setSubmitted] = useState(false)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!agreed) {
      return
    }
    setSubmitted(true)
    onConsent(true)
  }

  const handleDisagree = () => {
    onConsent(false)
  }

  return (
    <div className="bg-white rounded-lg shadow-lg p-8">
      <div className="text-center mb-6">
        <Shield className="w-12 h-12 mx-auto mb-3 text-primary" />
        <h2 className="text-2xl font-semibold text-gray-900 mb-2">
          Ethical Use Agreement
        </h2>
        <p className="text-gray-600">
          Please review and agree to our terms before proceeding
        </p>
      </div>

      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
        <h3 className="font-medium text-gray-900 mb-3 flex items-center">
          <CheckCircle className="w-5 h-5 mr-2 text-blue-600" />
          What We Do
        </h3>
        <ul className="text-sm text-gray-700 space-y-2">
          <li>• Replace your face with your face in product photos</li>
          <li>• Preserve clothing, pose, and lighting</li>
          <li>• Create realistic preview images</li>
          <li>• Auto-delete all images after 24 hours</li>
        </ul>
      </div>

      <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-6">
        <h3 className="font-medium text-gray-900 mb-3 flex items-center">
          <AlertCircle className="w-5 h-5 mr-2 text-yellow-600" />
          Important Restrictions
        </h3>
        <ul className="text-sm text-gray-700 space-y-2">
          <li>• Only upload photos of yourself (age 18+)</li>
          <li>• Only use with product review images</li>
          <li>• No celebrities, public figures, or private individuals</li>
          <li>• Results are for preview only - not for commercial use</li>
          <li>• All images are watermarked as "Preview only"</li>
        </ul>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="bg-gray-50 rounded-lg p-4">
          <label className="flex items-start cursor-pointer">
            <input
              type="checkbox"
              checked={agreed}
              onChange={(e) => setAgreed(e.target.checked)}
              className="mt-1 mr-3 w-4 h-4 text-primary border-gray-300 rounded focus:ring-primary"
            />
            <span className="text-sm text-gray-700">
              I confirm that I am uploading my own photo, I am 18 years or older, 
              and I agree to use this service only for personal product preview purposes. 
              I understand that all images are temporary and will be automatically deleted.
            </span>
          </label>
        </div>

        <div className="flex gap-3">
          <button
            type="submit"
            disabled={!agreed || submitted}
            className="flex-1 bg-primary text-white py-3 rounded-lg hover:bg-blue-600 transition-colors disabled:bg-gray-400 disabled:cursor-not-allowed"
          >
            {submitted ? 'Processing...' : 'I Agree & Continue'}
          </button>
          
          <button
            type="button"
            onClick={handleDisagree}
            className="flex-1 bg-gray-200 text-gray-700 py-3 rounded-lg hover:bg-gray-300 transition-colors"
          >
            Cancel
          </button>
        </div>
      </form>

      <div className="mt-6 text-center">
        <button
          onClick={() => window.history.back()}
          className="text-gray-500 hover:text-gray-700 underline text-sm"
        >
          Go back
        </button>
      </div>

      <div className="mt-4 text-xs text-gray-500 text-center">
        <p>This service uses AI for face swapping. Results may vary.</p>
        <p className="mt-1">By proceeding, you accept our Terms of Service and Privacy Policy.</p>
      </div>
    </div>
  )
}
