'use client'

import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, Camera, AlertCircle } from 'lucide-react'

interface ImageUploadProps {
  onUpload: (file: File) => void
}

export default function ImageUpload({ onUpload }: ImageUploadProps) {
  const [preview, setPreview] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0]
    if (file) {
      // Validate file type and size
      if (!file.type.startsWith('image/')) {
        setError('Please upload an image file')
        return
      }
      
      if (file.size > 10 * 1024 * 1024) {
        setError('File size must be less than 10MB')
        return
      }

      // Create preview
      const reader = new FileReader()
      reader.onload = (e) => {
        setPreview(e.target?.result as string)
        setError(null)
      }
      reader.readAsDataURL(file)
      
      onUpload(file)
    }
  }, [onUpload])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.jpeg', '.jpg', '.png', '.webp']
    },
    maxFiles: 1,
    multiple: false
  })

  return (
    <div className="bg-white rounded-lg shadow-lg p-8">
      <div className="text-center mb-6">
        <h2 className="text-2xl font-semibold text-gray-900 mb-2">
          Upload Your Selfie
        </h2>
        <p className="text-gray-600">
          Upload a clear, front-facing photo of yourself
        </p>
      </div>

      {!preview ? (
        <div
          {...getRootProps()}
          className={`upload-area rounded-lg p-12 text-center cursor-pointer ${
            isDragActive ? 'active' : ''
          }`}
        >
          <input {...getInputProps()} />
          <Camera className="w-16 h-16 mx-auto mb-4 text-gray-400" />
          <p className="text-lg font-medium text-gray-700 mb-2">
            {isDragActive ? 'Drop your photo here' : 'Drag & drop your selfie'}
          </p>
          <p className="text-sm text-gray-500 mb-4">or</p>
          <button className="bg-primary text-white px-6 py-2 rounded-lg hover:bg-blue-600 transition-colors">
            Browse Files
          </button>
          <p className="text-xs text-gray-400 mt-4">
            Supported formats: JPG, PNG, WebP (Max 10MB)
          </p>
        </div>
      ) : (
        <div className="text-center">
          <div className="relative inline-block mb-4">
            <img
              src={preview}
              alt="Selfie preview"
              className="w-64 h-64 object-cover rounded-lg"
            />
            <div className="watermark">Preview</div>
          </div>
          <p className="text-green-600 font-medium">Photo uploaded successfully!</p>
          <button
            onClick={() => {
              setPreview(null)
              setError(null)
            }}
            className="mt-4 text-gray-500 hover:text-gray-700 underline"
          >
            Upload different photo
          </button>
        </div>
      )}

      {error && (
        <div className="mt-4 flex items-center text-red-600 bg-red-50 p-3 rounded-lg">
          <AlertCircle className="w-5 h-5 mr-2" />
          <span className="text-sm">{error}</span>
        </div>
      )}

      <div className="mt-6 bg-blue-50 p-4 rounded-lg">
        <h3 className="font-medium text-gray-900 mb-2">Photo Guidelines:</h3>
        <ul className="text-sm text-gray-600 space-y-1">
          <li>• Front-facing, neutral expression</li>
          <li>• Good lighting, no shadows</li>
          <li>• Clear view of your full face</li>
          <li>• No sunglasses or heavy makeup</li>
        </ul>
      </div>
    </div>
  )
}
