from __future__ import annotations

import base64
import os
import sys
from pathlib import Path
from typing import List, Optional

import cv2
import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import torch
# Monkey patch torch.load to use weights_only=False by default
original_load = torch.load
def patched_load(*args, **kwargs):
    if 'weights_only' not in kwargs:
        kwargs['weights_only'] = False
    return original_load(*args, **kwargs)
torch.load = patched_load

from src.inference import FRUIT_INFO, FRUIT_NUTRITION_INFO, FruitDetectionInference, get_fruit_nutrition, calculate_total_nutrition

DEFAULT_MODEL_PATH = Path(os.environ.get("MODEL_PATH", "project/runs/fruit2/weights/best.pt")).resolve()
DEFAULT_CONFIG_PATH = Path(os.environ.get("MODEL_CONFIG", "config/train_config.yaml")).resolve()

if not DEFAULT_MODEL_PATH.exists():
  raise RuntimeError(f"Model weights not found at {DEFAULT_MODEL_PATH}")

detector = FruitDetectionInference(
  str(DEFAULT_MODEL_PATH),
  str(DEFAULT_CONFIG_PATH) if DEFAULT_CONFIG_PATH.exists() else None,
  print_info=True,
)


class BoundingBox(BaseModel):
  x: float
  y: float
  width: float
  height: float


class NutritionInfo(BaseModel):
  calories_per_100g: int
  vitamins: List[str]
  minerals: List[str]
  fiber: str
  water_content: str
  benefits: str
  estimated_calories: Optional[float] = None
  estimated_weight: Optional[int] = None

class Detection(BaseModel):
  name: str
  confidence: float
  info: Optional[str] = None
  nutrition: Optional[NutritionInfo] = None
  box: BoundingBox

class NutritionSummary(BaseModel):
  total_calories: float
  total_fruits: int
  fruit_summary: dict

class DetectionResponse(BaseModel):
  filename: str
  width: int
  height: int
  detections: List[Detection]
  nutrition_summary: Optional[NutritionSummary] = None
  annotated_image: Optional[str] = None


app = FastAPI(title="Fruit Detection API", version="1.0.0")

app.add_middleware(
  CORSMiddleware,
  allow_origins=os.environ.get("CORS_ALLOW_ORIGINS", "*").split(","),
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)


@app.get("/health")
async def health_check() -> dict:
  return {"status": "ok", "model": DEFAULT_MODEL_PATH.name, "device": detector.device}


@app.get("/fruits")
async def get_all_fruits() -> dict:
  """Lấy danh sách tất cả loại trái cây được hỗ trợ với thông tin dinh dưỡng"""
  return {"fruits": FRUIT_NUTRITION_INFO}


@app.get("/fruits/{fruit_name}")
async def get_fruit_info(fruit_name: str, weight: int = 100) -> dict:
  """Lấy thông tin dinh dưỡng chi tiết của một loại trái cây"""
  nutrition = get_fruit_nutrition(fruit_name.lower(), weight)
  if not nutrition:
    raise HTTPException(status_code=404, detail=f"Không tìm thấy thông tin cho trái cây: {fruit_name}")
  return {"fruit": fruit_name, "nutrition": nutrition}


def _image_from_upload(data: bytes) -> np.ndarray:
  array = np.frombuffer(data, np.uint8)
  frame = cv2.imdecode(array, cv2.IMREAD_COLOR)
  if frame is None:
    raise HTTPException(status_code=400, detail="Không thể đọc ảnh, vui lòng thử lại với định dạng khác.")
  return frame


def _encode_image(image: np.ndarray) -> str:
  success, buffer = cv2.imencode(".jpg", image)
  if not success:
    raise HTTPException(status_code=500, detail="Không thể mã hoá ảnh kết quả.")
  return "data:image/jpeg;base64," + base64.b64encode(buffer).decode("utf-8")


def _format_detection(det: dict, estimated_weight: int = 100) -> Detection:
  x1, y1, x2, y2 = det["bbox"]
  fruit_name = det["class_name"]
  
  # Lấy thông tin cơ bản
  info = FRUIT_INFO.get(fruit_name) or FRUIT_INFO.get(fruit_name.lower())
  
  # Lấy thông tin dinh dưỡng chi tiết
  nutrition_data = get_fruit_nutrition(fruit_name, estimated_weight)
  nutrition = None
  if nutrition_data:
    nutrition = NutritionInfo(
      calories_per_100g=nutrition_data["calories_per_100g"],
      vitamins=nutrition_data["vitamins"],
      minerals=nutrition_data["minerals"],
      fiber=nutrition_data["fiber"],
      water_content=nutrition_data["water_content"],
      benefits=nutrition_data["benefits"],
      estimated_calories=nutrition_data["estimated_calories"],
      estimated_weight=nutrition_data["estimated_weight"]
    )
  
  return Detection(
    name=fruit_name,
    confidence=det["confidence"],
    info=info,
    nutrition=nutrition,
    box=BoundingBox(x=float(x1), y=float(y1), width=float(x2 - x1), height=float(y2 - y1)),
  )


@app.post("/detect", response_model=DetectionResponse)
async def detect(
  file: UploadFile = File(..., description="Ảnh cần nhận diện (.jpg/.png)"),
  conf: float = 0.5,
) -> DetectionResponse:
  content_type = file.content_type or ""
  if content_type and not content_type.startswith("image/"):
    raise HTTPException(status_code=400, detail="Vui lòng tải lên định dạng ảnh hợp lệ.")

  data = await file.read()
  if not data:
    raise HTTPException(status_code=400, detail="Ảnh bị trống.")

  frame = _image_from_upload(data)
  height, width = frame.shape[:2]

  # Run YOLO inference
  results = detector.model.predict(frame, conf=conf, device=detector.device, verbose=False)
  detections_raw = detector._result_to_detections(results[0])
  annotated = results[0].plot()
  annotated = detector._overlay_info(annotated, detections_raw)

  # Ước tính khối lượng dựa trên kích thước bounding box (đơn giản)
  estimated_weights = {}
  for det in detections_raw:
    box_area = (det["bbox"][2] - det["bbox"][0]) * (det["bbox"][3] - det["bbox"][1])
    # Ước tính khối lượng dựa trên diện tích (có thể tùy chỉnh)
    estimated_weight = max(50, min(200, int(box_area / 1000)))  # 50-200g
    estimated_weights[det["class_name"]] = estimated_weight

  detections = [_format_detection(det, estimated_weights.get(det["class_name"], 100)) for det in detections_raw]
  
  # Tính toán thông tin dinh dưỡng tổng hợp
  nutrition_summary_data = calculate_total_nutrition(detections_raw, estimated_weights)
  nutrition_summary = NutritionSummary(
    total_calories=nutrition_summary_data["total_calories"],
    total_fruits=nutrition_summary_data["total_fruits"],
    fruit_summary=nutrition_summary_data["fruit_summary"]
  )
  
  annotated_image = _encode_image(annotated)

  return DetectionResponse(
    filename=file.filename or "upload.jpg",
    width=width,
    height=height,
    detections=detections,
    nutrition_summary=nutrition_summary,
    annotated_image=annotated_image,
  )

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting FastAPI server...")
    uvicorn.run(app, host="0.0.0.0", port=8000)
