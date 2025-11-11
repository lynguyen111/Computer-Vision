 "use client"

import type React from "react"

import { useCallback, useEffect, useRef, useState } from "react"
import { Camera, Loader2, Upload, X } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card } from "@/components/ui/card"

const API_BASE_URL = process.env.NEXT_PUBLIC_BACKEND_URL ?? "http://127.0.0.1:8000"

type DetectionBox = { x: number; y: number; width: number; height: number }

type NutritionInfo = {
  calories_per_100g: number
  vitamins: string[]
  minerals: string[]
  fiber: string
  water_content: string
  benefits: string
  estimated_calories?: number
  estimated_weight?: number
}

type DetectionResult = { 
  name: string
  confidence: number
  info?: string | null
  nutrition?: NutritionInfo | null
  box: DetectionBox 
}

type NutritionSummary = {
  total_calories: number
  total_fruits: number
  fruit_summary: Record<string, any>
}

type DetectionResponse = {
  filename: string
  width: number
  height: number
  detections: DetectionResult[]
  nutrition_summary?: NutritionSummary | null
  annotated_image?: string | null
}

export default function DetectionSection() {
  const [image, setImage] = useState<string | null>(null)
  const [detections, setDetections] = useState<DetectionResult[]>([])
  const [nutritionSummary, setNutritionSummary] = useState<NutritionSummary | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [originalSize, setOriginalSize] = useState<{ width: number; height: number } | null>(null)
  const [renderSize, setRenderSize] = useState<{ width: number; height: number } | null>(null)
  const [isCameraOpen, setIsCameraOpen] = useState(false)
  const [stream, setStream] = useState<MediaStream | null>(null)
  const imageRef = useRef<HTMLImageElement | null>(null)
  const videoRef = useRef<HTMLVideoElement | null>(null)
  const canvasRef = useRef<HTMLCanvasElement | null>(null)

  const updateRenderSize = useCallback(() => {
    if (imageRef.current) {
      setRenderSize({
        width: imageRef.current.clientWidth,
        height: imageRef.current.clientHeight,
      })
    }
  }, [])

  useEffect(() => {
    updateRenderSize()
    window.addEventListener("resize", updateRenderSize)
    return () => window.removeEventListener("resize", updateRenderSize)
  }, [image, updateRenderSize])

  useEffect(
    () => () => {
      if (image && image.startsWith("blob:")) {
        URL.revokeObjectURL(image)
      }
    },
    [image],
  )

  // Cleanup camera stream khi component unmount
  useEffect(() => {
    return () => {
      if (stream) {
        stream.getTracks().forEach(track => track.stop())
      }
    }
  }, [stream])

  const handleImageUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    const preview = URL.createObjectURL(file)
    setImage(preview)
    setDetections([])
    setNutritionSummary(null)
    setError(null)
    setOriginalSize(null)

    const formData = new FormData()
    formData.append("file", file)

    try {
      setIsLoading(true)
      const response = await fetch(`${API_BASE_URL}/detect`, { method: "POST", body: formData })
      if (!response.ok) {
        const message = await response.text()
        throw new Error(message || "Không thể nhận diện ảnh, vui lòng thử lại.")
      }

      const data: DetectionResponse = await response.json()
      setDetections(data.detections)
      setNutritionSummary(data.nutrition_summary || null)
      setOriginalSize({ width: data.width, height: data.height })
      setImage(data.annotated_image ?? preview)
    } catch (err) {
      setError(err instanceof Error ? err.message : "Đã xảy ra lỗi không xác định.")
      setDetections([])
      setNutritionSummary(null)
    } finally {
      setIsLoading(false)
    }
  }

  const handleCameraCapture = async () => {
    try {
      setError(null)
      console.log("Starting camera...")
      
      // Thử constraints đơn giản nhất
      const mediaStream = await navigator.mediaDevices.getUserMedia({ 
        video: true,
        audio: false
      })
      
      console.log("Got media stream:", mediaStream)
      console.log("Video tracks:", mediaStream.getVideoTracks())
      
      setStream(mediaStream)
      setIsCameraOpen(true)
      
      if (videoRef.current) {
        console.log("Setting video source...")
        videoRef.current.srcObject = mediaStream
        
        // Thử nhiều cách để bắt đầu video
        videoRef.current.onloadedmetadata = async () => {
          console.log("Metadata loaded, trying to play...")
          try {
            await videoRef.current?.play()
            console.log("✅ Video playing successfully!")
          } catch (playError) {
            console.error("❌ Play error:", playError)
            // Thử play lần nữa sau delay
            setTimeout(async () => {
              try {
                await videoRef.current?.play()
                console.log("✅ Video playing on retry!")
              } catch (retryError) {
                console.error("❌ Retry failed:", retryError)
              }
            }, 100)
          }
        }
        
        // Backup: thử play ngay lập tức
        setTimeout(async () => {
          try {
            await videoRef.current?.play()
            console.log("✅ Direct play successful!")
            
            // Test draw video to canvas
            setTimeout(() => {
              if (videoRef.current && canvasRef.current) {
                const video = videoRef.current
                const canvas = canvasRef.current
                const ctx = canvas.getContext('2d')
                
                if (ctx && video.videoWidth > 0) {
                  console.log(`🎨 Drawing video ${video.videoWidth}x${video.videoHeight} to canvas`)
                  ctx.drawImage(video, 0, 0, 160, 120)
                  
                  // Continue drawing frames
                  const drawFrame = () => {
                    if (video.paused || video.ended) return
                    ctx.drawImage(video, 0, 0, 160, 120)
                    requestAnimationFrame(drawFrame)
                  }
                  drawFrame()
                } else {
                  console.log("❌ No video data to draw")
                }
              }
            }, 1000)
            
          } catch (directPlayError) {
            console.log("Direct play failed, waiting for metadata...")
          }
        }, 50)
      }
    } catch (err) {
      console.error("❌ Camera error:", err)
      setError(err instanceof Error ? err.message : "Không thể mở camera. Hãy thử browser khác (Safari) hoặc kiểm tra System Preferences > Security & Privacy > Camera")
    }
  }

  const handleCapturePhoto = async () => {
    if (!videoRef.current || !canvasRef.current) return

    const video = videoRef.current
    const canvas = canvasRef.current
    const context = canvas.getContext('2d')
    
    if (!context) return

    // Đặt kích thước canvas bằng video
    canvas.width = video.videoWidth
    canvas.height = video.videoHeight
    
    // Vẽ frame hiện tại từ video lên canvas
    context.drawImage(video, 0, 0, canvas.width, canvas.height)
    
    // Chuyển canvas thành blob để upload
    canvas.toBlob(async (blob) => {
      if (!blob) return
      
      // Đóng camera
      handleCloseCamera()
      
      // Tạo preview URL
      const preview = URL.createObjectURL(blob)
      setImage(preview)
      setDetections([])
      setNutritionSummary(null)
      setError(null)
      setOriginalSize(null)

      // Upload để nhận diện
      const formData = new FormData()
      formData.append("file", blob, "camera-capture.jpg")

      try {
        setIsLoading(true)
        const response = await fetch(`${API_BASE_URL}/detect`, { method: "POST", body: formData })
        if (!response.ok) {
          const message = await response.text()
          throw new Error(message || "Không thể nhận diện ảnh, vui lòng thử lại.")
        }

        const data: DetectionResponse = await response.json()
        setDetections(data.detections)
        setNutritionSummary(data.nutrition_summary || null)
        setOriginalSize({ width: data.width, height: data.height })
        setImage(data.annotated_image ?? preview)
      } catch (err) {
        setError(err instanceof Error ? err.message : "Đã xảy ra lỗi không xác định.")
        setDetections([])
        setNutritionSummary(null)
      } finally {
        setIsLoading(false)
      }
    }, 'image/jpeg', 0.8)
  }

  const handleCloseCamera = () => {
    if (stream) {
      stream.getTracks().forEach(track => track.stop())
      setStream(null)
    }
    setIsCameraOpen(false)
  }

  const scaleX =
    originalSize && renderSize && originalSize.width
      ? renderSize.width / originalSize.width
      : 1
  const scaleY =
    originalSize && renderSize && originalSize.height
      ? renderSize.height / originalSize.height
      : 1

  return (
    <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16 lg:py-24">
      <div className="mb-12">
        <h2 className="text-4xl lg:text-5xl font-bold text-neutral-900 mb-4">
          Nhận diện <span className="text-emerald-600">thực phẩm của bạn</span>
        </h2>
        <p className="text-lg text-neutral-600 max-w-2xl">
          Sử dụng camera hoặc tải ảnh lên để chạy mô hình YOLO thực tế
        </p>
      </div>

      <div className="grid md:grid-cols-2 gap-8">
        <Card className="p-8 border-2 border-dashed border-neutral-300 hover:border-emerald-600 transition-colors bg-white">
          <div className="flex flex-col gap-6">
            {image ? (
              <div className="relative w-full aspect-square bg-neutral-100 rounded-xl overflow-hidden shadow-lg">
                <img
                  ref={imageRef}
                  src={image || "/placeholder.svg"}
                  alt="Detected"
                  className="w-full h-full object-cover"
                  onLoad={updateRenderSize}
                />
                {detections.map((det, i) => (
                  <div
                    key={`${det.name}-${i}`}
                    className="absolute border-2 border-emerald-500 rounded-lg shadow-lg"
                    style={{
                      left: `${det.box.x * scaleX}px`,
                      top: `${det.box.y * scaleY}px`,
                      width: `${det.box.width * scaleX}px`,
                      height: `${det.box.height * scaleY}px`,
                    }}
                  >
                    <span className="absolute -top-8 left-0 bg-emerald-600 text-white text-xs px-3 py-1 rounded-md font-semibold whitespace-nowrap">
                      {det.name} ({(det.confidence * 100).toFixed(0)}%)
                    </span>
                  </div>
                ))}
                <button
                  onClick={() => {
                    setImage(null)
                    setDetections([])
                    setNutritionSummary(null)
                    setOriginalSize(null)
                    setError(null)
                    handleCloseCamera() // Đóng camera nếu đang mở
                  }}
                  className="absolute top-4 right-4 bg-black/50 hover:bg-black/70 text-white p-2 rounded-lg transition shadow-lg"
                  aria-label="Xoá ảnh"
                >
                  <X className="w-5 h-5" />
                </button>
                {isLoading && (
                  <div className="absolute inset-0 bg-black/40 flex items-center justify-center text-white text-sm gap-2">
                    <Loader2 className="w-5 h-5 animate-spin" />
                    Đang xử lý...
                  </div>
                )}
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center gap-6">
                <div className="w-16 h-16 rounded-full bg-emerald-100 flex items-center justify-center">
                  <Upload className="w-8 h-8 text-emerald-600" />
                </div>
                <div className="text-center">
                  <p className="text-lg font-semibold text-neutral-900 mb-2">Tải ảnh lên</p>
                  <p className="text-sm text-neutral-600 mb-6">Kéo và thả ảnh hoặc nhấp để chọn</p>
                </div>
                <input type="file" accept="image/*" onChange={handleImageUpload} className="hidden" id="image-upload" />
                <label htmlFor="image-upload" className="w-full">
                  <Button
                    asChild
                    disabled={isLoading}
                    className="w-full bg-emerald-600 hover:bg-emerald-700 text-white cursor-pointer shadow-md disabled:opacity-70"
                  >
                    <span>{isLoading ? "Đang tải..." : "Chọn ảnh"}</span>
                  </Button>
                </label>
              </div>
            )}

            {error && <p className="text-sm text-red-500 text-center">{error}</p>}

            {detections.length > 0 && (
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <p className="text-sm font-semibold text-neutral-700">Kết quả nhận diện:</p>
                  {nutritionSummary && (
                    <div className="text-right">
                      <p className="text-xs text-neutral-500">Tổng calo ước tính</p>
                      <p className="text-lg font-bold text-emerald-600">{nutritionSummary.total_calories} kcal</p>
                    </div>
                  )}
                </div>
                
                <div className="space-y-3">
                  {detections.map((det, index) => (
                    <div
                      key={`${det.name}-${index}-info`}
                      className="rounded-lg border border-neutral-200 overflow-hidden"
                    >
                      <div className="flex items-start justify-between p-3 bg-neutral-50">
                        <div className="flex-1">
                          <div className="flex items-center gap-2 mb-1">
                            <p className="font-semibold text-neutral-900">
                              {det.name}
                            </p>
                            <span className="text-xs bg-emerald-100 text-emerald-700 px-2 py-1 rounded-full">
                              {(det.confidence * 100).toFixed(1)}%
                            </span>
                          </div>
                          {det.nutrition && (
                            <div className="flex gap-4 text-xs text-neutral-600">
                              <span>~{det.nutrition.estimated_weight}g</span>
                              <span className="font-medium text-emerald-600">
                                {det.nutrition.estimated_calories} kcal
                              </span>
                            </div>
                          )}
                        </div>
                      </div>
                      
                      {det.nutrition && (
                        <div className="p-3 space-y-2">
                          <div>
                            <p className="text-xs font-medium text-neutral-700 mb-1">Vitamin:</p>
                            <div className="flex flex-wrap gap-1">
                              {det.nutrition.vitamins.slice(0, 3).map((vitamin, i) => (
                                <span key={i} className="text-xs bg-blue-100 text-blue-700 px-2 py-1 rounded">
                                  {vitamin}
                                </span>
                              ))}
                            </div>
                          </div>
                          
                          <div>
                            <p className="text-xs font-medium text-neutral-700 mb-1">Khoáng chất:</p>
                            <div className="flex flex-wrap gap-1">
                              {det.nutrition.minerals.slice(0, 2).map((mineral, i) => (
                                <span key={i} className="text-xs bg-orange-100 text-orange-700 px-2 py-1 rounded">
                                  {mineral}
                                </span>
                              ))}
                            </div>
                          </div>
                          
                          <p className="text-xs text-neutral-600 mt-2">{det.nutrition.benefits}</p>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </Card>

        <Card className="p-8 bg-gradient-to-br from-orange-50 to-orange-100/50 border border-orange-200">
          {!isCameraOpen ? (
            <div className="flex flex-col items-center justify-center gap-6 h-full">
              <div className="w-16 h-16 rounded-full bg-orange-200 flex items-center justify-center">
                <Camera className="w-8 h-8 text-orange-600" />
              </div>
              <div className="text-center">
                <p className="text-lg font-semibold text-neutral-900 mb-2">Chụp ảnh từ camera</p>
                <p className="text-sm text-neutral-600 mb-6">Sử dụng camera để chụp thực phẩm trực tiếp</p>
              </div>
              <Button
                onClick={handleCameraCapture}
                className="w-full bg-orange-600 hover:bg-orange-700 text-white shadow-md disabled:opacity-70"
                disabled={isLoading}
              >
                <Camera className="w-4 h-4 mr-2" />
                Mở camera
              </Button>
            </div>
          ) : (
            <div className="flex flex-col gap-4">
              <div className="relative w-full aspect-square bg-black rounded-xl overflow-hidden">
                <video
                  ref={videoRef}
                  className="w-full h-full object-cover"
                  autoPlay
                  playsInline
                  muted
                  style={{ backgroundColor: '#333' }}
                  onPlay={() => console.log("🎥 Video PLAY event fired")}
                  onPlaying={() => console.log("🎬 Video PLAYING event fired")}
                  onCanPlay={() => console.log("📺 Video CAN_PLAY event fired")}
                  onLoadStart={() => console.log("⏳ Video LOAD_START")}
                  onLoadedData={() => console.log("📊 Video LOADED_DATA")}
                  onError={(e) => console.error("❌ Video ERROR:", e)}
                />
                
                {/* Test canvas để check video data */}
                <canvas
                  ref={canvasRef}
                  className="absolute top-2 right-2 w-16 h-12 border border-white/50 rounded"
                  width={160}
                  height={120}
                />
                
                <div className="absolute inset-0 pointer-events-none">
                  <div className="absolute inset-4 border-2 border-white/50 rounded-lg"></div>
                  <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2">
                    <div className="w-8 h-8 border-2 border-white rounded-full flex items-center justify-center">
                      <div className="w-2 h-2 bg-white rounded-full"></div>
                    </div>
                  </div>
                </div>
              </div>
              
              <div className="flex gap-3">
                <Button
                  onClick={handleCapturePhoto}
                  className="flex-1 bg-orange-600 hover:bg-orange-700 text-white shadow-md"
                  disabled={isLoading}
                >
                  <Camera className="w-4 h-4 mr-2" />
                  Chụp ảnh
                </Button>
                
                <Button
                  onClick={() => {
                    // Force refresh video
                    if (videoRef.current && stream) {
                      console.log("🔄 Force refreshing video...")
                      videoRef.current.srcObject = null
                      setTimeout(() => {
                        if (videoRef.current) {
                          videoRef.current.srcObject = stream
                          videoRef.current.play().catch(console.error)
                        }
                      }, 100)
                    }
                  }}
                  variant="outline"
                  size="sm"
                  className="px-3"
                >
                  🔄
                </Button>
                
                <Button
                  onClick={handleCloseCamera}
                  variant="outline"
                  className="px-4 border-orange-300 text-orange-700 hover:bg-orange-100"
                >
                  <X className="w-4 h-4" />
                </Button>
              </div>
              
              <p className="text-xs text-center text-neutral-600">
                Hướng camera về phía trái cây và nhấn "Chụp ảnh"
              </p>
            </div>
          )}
        </Card>
      </div>
      
      {/* Canvas ẩn để capture ảnh từ video */}
      <canvas ref={canvasRef} className="hidden" />
    </section>
  )
}
