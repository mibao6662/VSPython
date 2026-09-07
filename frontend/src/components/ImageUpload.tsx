import { useState, useRef } from 'react'

interface Props {
  onUpload: (file: File) => void
  disabled?: boolean
}

export default function ImageUpload({ onUpload, disabled }: Props) {
  const [preview, setPreview] = useState<string | null>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  const handleFile = (file: File) => {
    const reader = new FileReader()
    reader.onload = () => setPreview(reader.result as string)
    reader.readAsDataURL(file)
    onUpload(file)
  }

  return (
    <div className="max-w-md mx-auto">
      <div
        onClick={() => !disabled && inputRef.current?.click()}
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => {
          e.preventDefault()
          const file = e.dataTransfer.files[0]
          if (file && file.type.startsWith('image/')) handleFile(file)
        }}
        className={`tcm-hover-card border-2 border-dashed rounded-2xl p-10 text-center cursor-pointer transition-all duration-300 bg-tcm-card/50
          ${disabled ? 'opacity-50 cursor-not-allowed' : ''}
          ${preview ? 'border-tcm-green bg-tcm-green/5' : 'border-tcm-border/70 hover:border-tcm-red hover:bg-tcm-red/[0.02]'}
        `}
      >
        {preview ? (
          <img src={preview} alt="preview" className="max-h-48 mx-auto rounded-xl shadow-md" />
        ) : (
          <>
            <div className="w-16 h-16 mx-auto mb-3 rounded-2xl bg-tcm-red/10 flex items-center justify-center">
              <span className="text-3xl">🌿</span>
            </div>
            <p className="text-tcm-brown font-medium">点击或拖拽上传草药图片</p>
            <p className="text-xs text-tcm-brown-light mt-1.5">支持 JPG / PNG，最大 10MB</p>
          </>
        )}
        <input
          ref={inputRef}
          type="file"
          accept="image/*"
          className="hidden"
          onChange={(e) => {
            const file = e.target.files?.[0]
            if (file) handleFile(file)
          }}
        />
      </div>
    </div>
  )
}
