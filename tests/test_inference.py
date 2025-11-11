# """
# Unit tests for inference module
# """
# import unittest
# import tempfile
# import os
# from pathlib import Path
# import numpy as np
# from PIL import Image
# import yaml

# from src.inference import FruitDetectionInference

# class TestFruitDetectionInference(unittest.TestCase):
    
#     @classmethod
#     def setUpClass(cls):
#         """Set up test fixtures"""
#         # Create temporary config file
#         cls.temp_dir = tempfile.mkdtemp()
#         cls.config_path = os.path.join(cls.temp_dir, 'test_config.yaml')
        
#         test_config = {
#             'data': {
#                 'names': ['apple', 'banana', 'orange']
#             }
#         }
        
#         with open(cls.config_path, 'w') as f:
#             yaml.dump(test_config, f)
        
#         # Create test image
#         cls.test_image_path = os.path.join(cls.temp_dir, 'test_image.jpg')
#         test_image = Image.new('RGB', (640, 480), color='red')
#         test_image.save(cls.test_image_path)
    
#     def test_config_loading(self):
#         """Test configuration loading"""
#         # This would require a trained model, so we'll skip actual inference
#         # detector = FruitDetectionInference('model.pt', self.config_path)
#         # self.assertEqual(len(detector.class_names), 3)
#         pass
    
#     def test_image_preprocessing(self):
#         """Test image preprocessing"""
#         # Test image loading and basic validation
#         self.assertTrue(os.path.exists(self.test_image_path))
        
#         # Load image with PIL
#         img = Image.open(self.test_image_path)
#         self.assertEqual(img.size, (640, 480))
    
#     @classmethod
#     def tearDownClass(cls):
#         """Clean up test fixtures"""
#         import shutil
#         shutil.rmtree(cls.temp_dir)

# if __name__ == '__main__':
#     unittest.main()
from ultralytics import YOLO
import cv2
import numpy as np
import time

# ==== Thông tin vitamin (tuỳ chỉnh được) ====
FRUIT_INFO = {
    "apple": "Tao: giau vitamin C, chat xo.",
    "banana": "Chuoi: nhieu kali, vitamin B6 va C.",
    "carambola": "Khe: vitamin C, chat chong oxy hoa.",
    "cherry": "Anh dao: vitamin C, kali, chat chong oxy hoa.",
    "dragon_fruit": "Thanh long: vitamin C, chat xo, magie.",
    "grape": "Nho: chua polyphenol, vitamin C va K.",
    "guava": "Oi: giau vitamin C, A, chat xo.",
    "kiwi": "Kiwi: vitamin C, K, E va chat xo.",
    "lemon": "Chanh: nhieu vitamin C, acid citric, giup tieu hoa.",
    "mango": "Xoai: vitamin A, C, chat chong oxy hoa.",
    "mulberries": "Dau tam: vitamin C, sat, kali, anthocyanin.",
    "orange": "Cam: vitamin C, folate, kali.",
    "papaya": "Du du: vitamin A, C, folate, enzyme papain.",
    "passion_fruit": "Chanh day: vitamin C, A, chat xo.",
    "peach": "Dao: vitamin A, C, E, K.",
    "pear": "Le: chat xo, vitamin C, K.",
    "pineapple": "Dua: vitamin C, mangan, bromelain.",
    "strawberry": "Dau tay: vitamin C, mangan, chat chong oxy hoa.",
    "tomato": "Ca chua: vitamin C, K, lycopene.",
    "watermelon": "Dua hau: vitamin A, C, lycopene, nuoc doi dao."
}

# ==== Bảng kcal/100g & ước lượng khối lượng mỗi quả (g) ====
CALO_DB = {
    "apple":         {"kcal_per_100g": 52,  "grams_per_item": 182},
    "banana":        {"kcal_per_100g": 89,  "grams_per_item": 118},
    "carambola":     {"kcal_per_100g": 31,  "grams_per_item": 91},
    "cherry":        {"kcal_per_100g": 63,  "grams_per_item": 8},
    "dragon_fruit":  {"kcal_per_100g": 50,  "grams_per_item": 300},
    "grape":         {"kcal_per_100g": 69,  "grams_per_item": 5},
    "guava":         {"kcal_per_100g": 68,  "grams_per_item": 100},
    "kiwi":          {"kcal_per_100g": 61,  "grams_per_item": 75},
    "lemon":         {"kcal_per_100g": 29,  "grams_per_item": 100},
    "mango":         {"kcal_per_100g": 60,  "grams_per_item": 200},
    "mulberries":    {"kcal_per_100g": 43,  "grams_per_item": 2.5},
    "orange":        {"kcal_per_100g": 47,  "grams_per_item": 131},
    "papaya":        {"kcal_per_100g": 43,  "grams_per_item": 500},
    "passion_fruit": {"kcal_per_100g": 97,  "grams_per_item": 18},
    "peach":         {"kcal_per_100g": 39,  "grams_per_item": 150},
    "pear":          {"kcal_per_100g": 57,  "grams_per_item": 178},
    "pineapple":     {"kcal_per_100g": 50,  "grams_per_item": 165},
    "strawberry":    {"kcal_per_100g": 32,  "grams_per_item": 12},
    "tomato":        {"kcal_per_100g": 18,  "grams_per_item": 120},
    "watermelon":    {"kcal_per_100g": 30,  "grams_per_item": 280},
}

CALO_SCALE = 1.0  # hệ số nhân toàn cục (0.5 = nửa quả, 1.2 = quả to)

def result_to_detections(res, class_names):
    """Chuyển YOLO result -> list dict: class_name, confidence, bbox."""
    dets = []
    boxes = res.boxes
    if boxes is None or len(boxes) == 0:
        return dets
    xyxy = boxes.xyxy.detach().cpu().numpy()
    conf = boxes.conf.detach().cpu().numpy()
    cls  = boxes.cls.detach().cpu().numpy().astype(int)
    for i in range(len(boxes)):
        name = class_names[cls[i]] if 0 <= cls[i] < len(class_names) else f"class_{cls[i]}"
        dets.append({
            "class_name": name,
            "confidence": float(conf[i]),
            "bbox": xyxy[i].tolist()
        })
    return dets

def estimate_calories(detections):
    """Tính tổng kcal & kcal theo class (ước lượng mỗi detection ~ 1 quả)."""
    total_kcal = 0.0
    per_class = {}
    for d in detections:
        name = d["class_name"]
        meta = CALO_DB.get(name)
        if not meta:
            continue
        kcal100 = float(meta["kcal_per_100g"])
        grams   = float(meta["grams_per_item"]) * CALO_SCALE
        kcal_item = kcal100 * grams / 100.0
        total_kcal += kcal_item
        st = per_class.setdefault(name, {"count": 0, "kcal": 0.0})
        st["count"] += 1
        st["kcal"]  += kcal_item
    return total_kcal, per_class

def draw_panel(img, lines, x=10, y=28, dy=24, header=None):
    """Vẽ block text dễ đọc (có nền mờ)."""
    overlay = img.copy()
    if header:
        lines = [header] + lines
    # nền mờ theo số dòng
    h = int((len(lines)+1) * dy)
    cv2.rectangle(overlay, (x-8, y-22), (min(img.shape[1]-10, x+520), y-22+h), (0,0,0), -1)
    img = cv2.addWeighted(overlay, 0.35, img, 0.65, 0)
    # vẽ chữ
    yy = y
    for i, t in enumerate(lines):
        thick = 2 if i == 0 and header else 1
        scale = 0.72 if i == 0 and header else 0.65
        color = (0, 140, 255) if i == 0 and header else (0, 220, 0)
        cv2.putText(img, t, (x, yy), cv2.FONT_HERSHEY_SIMPLEX, scale, color, 2, cv2.LINE_AA)
        yy += dy
    return img

# ====== Load model đã train ======
model = YOLO("/Users/nguyenly/Documents/CV/nhandien_fruit/runs/detect/runs/fruit2/weights/best.pt")
CLASS_NAMES = [str(v) for _, v in sorted(model.names.items())] if isinstance(model.names, dict) else list(model.names)

# ====== Mở camera (0/1/2) ======
cap = cv2.VideoCapture(1)  # nếu dùng iPhone (Continuity Camera) có thể là 1 hoặc 2

t0, frames = time.time(), 0
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Detect
    results = model(frame, conf=0.5)
    annotated = results[0].plot()

    # Chuyển kết quả
    dets = result_to_detections(results[0], CLASS_NAMES)

    # Tính calo
    total_kcal, per_class = estimate_calories(dets)

    # Soạn dòng info: vitamin + kcal theo class
    # (giữ thứ tự xuất hiện, không lặp)
    seen, lines = [], []
    for d in dets:
        name = d["class_name"]
        if name in seen:
            continue
        seen.append(name)
        vitamin = FRUIT_INFO.get(name, f"{name}: (chua co thong tin )")
        # thêm kcal nếu có
        if name in per_class:
            kc = per_class[name]["kcal"]
            cnt = per_class[name]["count"]
            vitamin += f" | ~{kc:.0f} kcal ({cnt}x)"
        lines.append(vitamin)

    # Header tổng kcal (nếu có gì để tính)
    header = f"Tong calo uoc luong: ~{total_kcal:.0f} kcal" if total_kcal > 0 else "Thong tin vitamin"
    annotated = draw_panel(annotated, lines, header=header)

    # FPS
    frames += 1
    if frames % 15 == 0:
        fps = frames / (time.time() - t0 + 1e-6)
        cv2.putText(annotated, f"FPS: {fps:.1f}", (10, annotated.shape[0]-12),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2, cv2.LINE_AA)

    cv2.imshow("YOLO iPhone Camera", annotated)

    # bấm q để thoát
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()