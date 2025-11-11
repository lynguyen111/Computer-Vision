# """
# inference.py
# YOLO Fruit Detection Inference Script
# """
# import cv2
# import numpy as np
# from ultralytics import YOLO
# import matplotlib.pyplot as plt
# from pathlib import Path
# import yaml
# from PIL import Image
# import torch

# class FruitDetectionInference:
#     def __init__(self, model_path, config_path="config/train_config.yaml"):
#         """Initialize inference engine
        
#         Args:
#             model_path (str): Path to trained YOLO model
#             config_path (str): Path to training configuration
#         """
#         self.model = YOLO(model_path)
        
#         # Load configuration
#         with open(config_path, 'r') as f:
#             self.config = yaml.safe_load(f)
        
#         self.class_names = self.config['data']['names']
#         self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
#         print(f"Model loaded: {model_path}")
#         print(f"Device: {self.device}")
#         print(f"Classes: {self.class_names}")
    
#     def predict_image(self, image_path, conf_threshold=0.5, save_result=True):
#         """Predict fruits in a single image
        
#         Args:
#             image_path (str): Path to input image
#             conf_threshold (float): Confidence threshold for detections
#             save_result (bool): Whether to save annotated image
            
#         Returns:
#             dict: Detection results
#         """
#         # Run inference
#         results = self.model(image_path, conf=conf_threshold, device=self.device)
        
#         # Process results
#         detections = []
#         for r in results:
#             boxes = r.boxes
#             if boxes is not None:
#                 for i, box in enumerate(boxes):
#                     # Get box coordinates
#                     x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
#                     conf = box.conf[0].cpu().numpy()
#                     cls = int(box.cls[0].cpu().numpy())
                    
#                     detection = {
#                         'bbox': [float(x1), float(y1), float(x2), float(y2)],
#                         'confidence': float(conf),
#                         'class_id': cls,
#                         'class_name': self.class_names[cls] if cls < len(self.class_names) else 'unknown'
#                     }
#                     detections.append(detection)
        
#         result = {
#             'image_path': image_path,
#             'detections': detections,
#             'total_detections': len(detections)
#         }
        
#         if save_result:
#             self._save_annotated_image(image_path, results, detections)
        
#         return result
    
#     def predict_batch(self, image_dir, conf_threshold=0.5, save_results=True):
#         """Predict fruits in multiple images
        
#         Args:
#             image_dir (str): Directory containing images
#             conf_threshold (float): Confidence threshold
#             save_results (bool): Whether to save annotated images
            
#         Returns:
#             list: List of detection results
#         """
#         image_dir = Path(image_dir)
#         image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}
        
#         image_files = [f for f in image_dir.glob('*') 
#                       if f.suffix.lower() in image_extensions]
        
#         if not image_files:
#             print(f"No images found in {image_dir}")
#             return []
        
#         results = []
#         print(f"Processing {len(image_files)} images...")
        
#         for i, image_path in enumerate(image_files):
#             print(f"Processing {i+1}/{len(image_files)}: {image_path.name}")
#             result = self.predict_image(str(image_path), conf_threshold, save_results)
#             results.append(result)
        
#         self._generate_batch_report(results)
#         return results
    
#     def predict_video(self, video_path, output_path=None, conf_threshold=0.5):
#         """Predict fruits in video
        
#         Args:
#             video_path (str): Path to input video
#             output_path (str): Path to save output video
#             conf_threshold (float): Confidence threshold
#         """
#         cap = cv2.VideoCapture(video_path)
        
#         # Get video properties
#         fps = int(cap.get(cv2.CAP_PROP_FPS))
#         width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
#         height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
#         total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
#         if output_path is None:
#             output_path = f"output_{Path(video_path).stem}.mp4"
        
#         # Video writer
#         fourcc = cv2.VideoWriter_fourcc(*'mp4v')
#         out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
#         print(f"Processing video: {video_path}")
#         print(f"Total frames: {total_frames}")
        
#         frame_count = 0
#         while True:
#             ret, frame = cap.read()
#             if not ret:
#                 break
            
#             frame_count += 1
#             print(f"Processing frame {frame_count}/{total_frames}", end='\r')
            
#             # Run inference on frame
#             results = self.model(frame, conf=conf_threshold, device=self.device)
            
#             # Draw results on frame
#             annotated_frame = results[0].plot()
            
#             # Write frame
#             out.write(annotated_frame)
        
#         # Release everything
#         cap.release()
#         out.release()
        
#         print(f"\nVideo processing completed!")
#         print(f"Output saved to: {output_path}")
    
#     def real_time_detection(self, source=0, conf_threshold=0.5):
#         """Real-time fruit detection from webcam
        
#         Args:
#             source (int or str): Camera index or video file path
#             conf_threshold (float): Confidence threshold
#         """
#         cap = cv2.VideoCapture(source)
        
#         print("Starting real-time detection. Press 'q' to quit.")
        
#         while True:
#             ret, frame = cap.read()
#             if not ret:
#                 break
            
#             # Run inference
#             results = self.model(frame, conf=conf_threshold, device=self.device)
            
#             # Draw results
#             annotated_frame = results[0].plot()
            
#             # Display
#             cv2.imshow('Fruit Detection', annotated_frame)
            
#             # Quit on 'q' key press
#             if cv2.waitKey(1) & 0xFF == ord('q'):
#                 break
        
#         cap.release()
#         cv2.destroyAllWindows()
    
#     def _save_annotated_image(self, image_path, results, detections):
#         """Save annotated image with detection results"""
#         output_dir = Path('results/images')
#         output_dir.mkdir(parents=True, exist_ok=True)
        
#         # Get original image name
#         image_name = Path(image_path).stem
#         output_path = output_dir / f"{image_name}_detected.jpg"
        
#         # Save annotated image using ultralytics built-in method
#         annotated_image = results[0].plot()
#         cv2.imwrite(str(output_path), annotated_image)
        
#         print(f"Annotated image saved: {output_path}")
    
#     def _generate_batch_report(self, results):
#         """Generate summary report for batch processing"""
#         output_dir = Path('results')
#         output_dir.mkdir(parents=True, exist_ok=True)
        
#         # Calculate statistics
#         total_images = len(results)
#         total_detections = sum(r['total_detections'] for r in results)
        
#         class_counts = {}
#         for result in results:
#             for detection in result['detections']:
#                 class_name = detection['class_name']
#                 class_counts[class_name] = class_counts.get(class_name, 0) + 1
        
#         # Create report
#         report_path = output_dir / 'batch_report.txt'
#         with open(report_path, 'w') as f:
#             f.write("=== YOLO Fruit Detection Batch Report ===\n\n")
#             f.write(f"Total images processed: {total_images}\n")
#             f.write(f"Total detections: {total_detections}\n")
#             f.write(f"Average detections per image: {total_detections/total_images:.2f}\n\n")
            
#             f.write("Class distribution:\n")
#             for class_name, count in sorted(class_counts.items()):
#                 f.write(f"  {class_name}: {count}\n")
            
#             f.write("\nDetailed results:\n")
#             for result in results:
#                 f.write(f"\n{result['image_path']}: {result['total_detections']} detections\n")
#                 for detection in result['detections']:
#                     f.write(f"  - {detection['class_name']}: {detection['confidence']:.3f}\n")
        
#         print(f"Batch report saved: {report_path}")
        
#         # Create visualization
#         if class_counts:
#             plt.figure(figsize=(10, 6))
#             classes = list(class_counts.keys())
#             counts = list(class_counts.values())
            
#             plt.bar(classes, counts)
#             plt.title('Fruit Detection Results - Class Distribution')
#             plt.xlabel('Fruit Class')
#             plt.ylabel('Number of Detections')
#             plt.xticks(rotation=45)
#             plt.tight_layout()
            
#             plot_path = output_dir / 'class_distribution.png'
#             plt.savefig(plot_path, dpi=300, bbox_inches='tight')
#             plt.show()
            
#             print(f"Visualization saved: {plot_path}")

# def main():
#     """Example usage of inference script"""
#     import argparse
    
#     parser = argparse.ArgumentParser(description='YOLO Fruit Detection Inference')
#     parser.add_argument('--model', type=str, required=True, help='Path to trained YOLO model')
#     parser.add_argument('--source', type=str, required=True, help='Path to image, video, or directory')
#     parser.add_argument('--conf', type=float, default=0.5, help='Confidence threshold')
#     parser.add_argument('--mode', type=str, choices=['image', 'batch', 'video', 'realtime'], 
#                        default='image', help='Inference mode')
    
#     args = parser.parse_args()
    
#     # Initialize inference engine
#     detector = FruitDetectionInference(args.model)
    
#     if args.mode == 'image':
#         result = detector.predict_image(args.source, args.conf)
#         print(f"Found {result['total_detections']} fruits in image")
#         for detection in result['detections']:
#             print(f"  - {detection['class_name']}: {detection['confidence']:.3f}")
    
#     elif args.mode == 'batch':
#         results = detector.predict_batch(args.source, args.conf)
#         total_detections = sum(r['total_detections'] for r in results)
#         print(f"Processed {len(results)} images, found {total_detections} fruits total")
    
#     elif args.mode == 'video':
#         detector.predict_video(args.source, conf_threshold=args.conf)
    
#     elif args.mode == 'realtime':
#         detector.real_time_detection(conf_threshold=args.conf)

# if __name__ == "__main__":
#     main()
#!/usr/bin/env python3
"""
inference.py
YOLO Fruit Detection Inference Script (fixed + vitamin info + Mac MPS)

Usage examples:
  python inference.py --model weights/best.pt --source path/to/image.jpg --mode image --conf 0.5
  python inference.py --model weights/best.pt --source path/to/folder --mode batch
  python inference.py --model weights/best.pt --source path/to/video.mp4 --mode video
  python inference.py --model weights/best.pt --mode realtime
"""

from pathlib import Path
import argparse
import cv2
import numpy as np
import yaml
import torch
import matplotlib.pyplot as plt
# Monkey patch torch.load to use weights_only=False by default  
original_load = torch.load
def patched_load(*args, **kwargs):
    if 'weights_only' not in kwargs:
        kwargs['weights_only'] = False
    return original_load(*args, **kwargs)
torch.load = patched_load
from ultralytics import YOLO

# ---- Bảng thông tin dinh dưỡng chi tiết cho tất cả 20 loại trái cây ----
FRUIT_NUTRITION_INFO = {
    "apple": {
        "name": "Táo",
        "calories_per_100g": 52,
        "vitamins": ["Vitamin C (4.6mg)", "Vitamin K (2.2mcg)", "Vitamin A (54IU)"],
        "minerals": ["Kali (107mg)", "Canxi (6mg)", "Magie (5mg)"],
        "fiber": "2.4g",
        "water_content": "85.56%",
        "benefits": "Giàu chất xơ, hỗ trợ tiêu hóa, chống oxy hóa"
    },
    "banana": {
        "name": "Chuối", 
        "calories_per_100g": 89,
        "vitamins": ["Vitamin B6 (0.4mg)", "Vitamin C (8.7mg)", "Folate (20mcg)"],
        "minerals": ["Kali (358mg)", "Magie (27mg)", "Mangan (0.3mg)"],
        "fiber": "2.6g",
        "water_content": "74.91%",
        "benefits": "Cung cấp năng lượng nhanh, tốt cho tim mạch"
    },
    "carambola": {
        "name": "Khế",
        "calories_per_100g": 31,
        "vitamins": ["Vitamin C (34.4mg)", "Vitamin A (61IU)", "Folate (12mcg)"],
        "minerals": ["Kali (133mg)", "Canxi (3mg)", "Magie (10mg)"],
        "fiber": "2.8g",
        "water_content": "91.38%",
        "benefits": "Ít calo, giàu vitamin C, hỗ trợ tiêu hóa"
    },
    "cherry": {
        "name": "Cherry",
        "calories_per_100g": 63,
        "vitamins": ["Vitamin C (7mg)", "Vitamin A (640IU)", "Vitamin K (2.1mcg)"],
        "minerals": ["Kali (222mg)", "Canxi (13mg)", "Magie (11mg)"],
        "fiber": "2.1g",
        "water_content": "82.25%",
        "benefits": "Chống viêm, hỗ trợ giấc ngủ, chống oxy hóa"
    },
    "dragon fruit": {
        "name": "Thanh long",
        "calories_per_100g": 60,
        "vitamins": ["Vitamin C (20.5mg)", "Vitamin B1 (0.04mg)", "Vitamin B2 (0.05mg)"],
        "minerals": ["Sắt (1.9mg)", "Canxi (8.5mg)", "Phốt pho (22.5mg)"],
        "fiber": "1.8g",
        "water_content": "87%",
        "benefits": "Tăng cường miễn dịch, giàu chất chống oxy hóa"
    },
    "grape": {
        "name": "Nho",
        "calories_per_100g": 62,
        "vitamins": ["Vitamin C (3.2mg)", "Vitamin K (14.6mcg)", "Vitamin B6 (0.1mg)"],
        "minerals": ["Kali (191mg)", "Mangan (0.1mg)", "Canxi (10mg)"],
        "fiber": "0.9g",
        "water_content": "80.54%", 
        "benefits": "Chống oxy hóa, tốt cho tim mạch, chứa resveratrol"
    },
    "guava": {
        "name": "Ổi",
        "calories_per_100g": 68,
        "vitamins": ["Vitamin C (228.3mg)", "Vitamin A (624IU)", "Folate (49mcg)"],
        "minerals": ["Kali (417mg)", "Canxi (18mg)", "Magie (22mg)"],
        "fiber": "5.4g",
        "water_content": "80.80%",
        "benefits": "Rất giàu vitamin C, tăng cường miễn dịch"
    },
    "kiwi": {
        "name": "Kiwi",
        "calories_per_100g": 61,
        "vitamins": ["Vitamin C (92.7mg)", "Vitamin K (40.3mcg)", "Vitamin E (1.5mg)"],
        "minerals": ["Kali (312mg)", "Canxi (34mg)", "Magie (17mg)"],
        "fiber": "3.0g",
        "water_content": "83.07%",
        "benefits": "Rất giàu vitamin C, hỗ trợ tiêu hóa, tăng cường miễn dịch"
    },
    "lemon": {
        "name": "Chanh",
        "calories_per_100g": 29,
        "vitamins": ["Vitamin C (53mg)", "Folate (6mcg)", "Vitamin B6 (0.08mg)"],
        "minerals": ["Kali (138mg)", "Canxi (26mg)", "Magie (8mg)"],
        "fiber": "2.8g",
        "water_content": "88.98%",
        "benefits": "Thanh lọc cơ thể, hỗ trợ tiêu hóa, giàu vitamin C"
    },
    "mango": {
        "name": "Xoài",
        "calories_per_100g": 60,
        "vitamins": ["Vitamin C (36.4mg)", "Vitamin A (1082IU)", "Vitamin E (0.9mg)"],
        "minerals": ["Kali (168mg)", "Magie (10mg)", "Canxi (11mg)"],
        "fiber": "1.6g",
        "water_content": "83.46%",
        "benefits": "Giàu beta-carotene, tốt cho mắt, chống oxy hóa"
    },
    "mulberries": {
        "name": "Dâu tằm",
        "calories_per_100g": 43,
        "vitamins": ["Vitamin C (36.4mg)", "Vitamin K (7.8mcg)", "Vitamin E (0.87mg)"],
        "minerals": ["Sắt (1.85mg)", "Kali (194mg)", "Canxi (39mg)"],
        "fiber": "1.7g",
        "water_content": "87.68%",
        "benefits": "Giàu chất chống oxy hóa, tốt cho tim mạch"
    },
    "orange": {
        "name": "Cam",
        "calories_per_100g": 47,
        "vitamins": ["Vitamin C (53.2mg)", "Folate (40mcg)", "Thiamin (0.1mg)"],
        "minerals": ["Kali (237mg)", "Canxi (40mg)", "Magie (10mg)"],
        "fiber": "2.4g", 
        "water_content": "86.75%",
        "benefits": "Tăng cường miễn dịch, giàu vitamin C"
    },
    "papaya": {
        "name": "Đu đủ",
        "calories_per_100g": 43,
        "vitamins": ["Vitamin C (60.9mg)", "Vitamin A (950IU)", "Folate (37mcg)"],
        "minerals": ["Kali (182mg)", "Canxi (20mg)", "Magie (21mg)"],
        "fiber": "1.7g",
        "water_content": "88.06%",
        "benefits": "Hỗ trợ tiêu hóa, giàu enzyme papain"
    },
    "passion_fruit": {
        "name": "Chanh dây",
        "calories_per_100g": 97,
        "vitamins": ["Vitamin C (30mg)", "Vitamin A (1274IU)", "Folate (14mcg)"],
        "minerals": ["Kali (348mg)", "Sắt (1.6mg)", "Magie (29mg)"],
        "fiber": "10.4g",
        "water_content": "72.93%",
        "benefits": "Giàu chất xơ, hỗ trợ tiêu hóa, giàu chất chống oxy hóa"
    },
    "peach": {
        "name": "Đào",
        "calories_per_100g": 39,
        "vitamins": ["Vitamin C (6.6mg)", "Vitamin A (326IU)", "Vitamin E (0.7mg)"],
        "minerals": ["Kali (190mg)", "Canxi (6mg)", "Magie (9mg)"],
        "fiber": "1.5g",
        "water_content": "89.35%",
        "benefits": "Ít calo, giàu nước, tốt cho da"
    },
    "pear": {
        "name": "Lê",
        "calories_per_100g": 57,
        "vitamins": ["Vitamin C (4.3mg)", "Vitamin K (4.4mcg)", "Folate (7mcg)"],
        "minerals": ["Kali (116mg)", "Canxi (9mg)", "Magie (7mg)"],
        "fiber": "3.1g",
        "water_content": "83.96%",
        "benefits": "Giàu chất xơ, hỗ trợ tiêu hóa, ít calo"
    },
    "pineapple": {
        "name": "Dứa/Thơm",
        "calories_per_100g": 50,
        "vitamins": ["Vitamin C (47.8mg)", "Vitamin B6 (0.1mg)", "Thiamin (0.1mg)"],
        "minerals": ["Mangan (0.9mg)", "Kali (109mg)", "Magie (12mg)"],
        "fiber": "1.4g",
        "water_content": "86.00%",
        "benefits": "Chứa bromelain hỗ trợ tiêu hóa, chống viêm"
    },
    "strawberry": {
        "name": "Dâu tây",
        "calories_per_100g": 32,
        "vitamins": ["Vitamin C (58.8mg)", "Folate (24mcg)", "Vitamin K (2.2mcg)"],
        "minerals": ["Kali (153mg)", "Mangan (0.4mg)", "Magie (13mg)"],
        "fiber": "2.0g",
        "water_content": "90.95%",
        "benefits": "Ít calo, giàu vitamin C, chống viêm"
    },
    "tomato": {
        "name": "Cà chua",
        "calories_per_100g": 18,
        "vitamins": ["Vitamin C (13.7mg)", "Vitamin K (7.9mcg)", "Folate (15mcg)"],
        "minerals": ["Kali (237mg)", "Canxi (10mg)", "Magie (11mg)"],
        "fiber": "1.2g",
        "water_content": "94.52%",
        "benefits": "Giàu lycopene, chống oxy hóa, tốt cho tim mạch"
    },
    "watermelon": {
        "name": "Dưa hấu",
        "calories_per_100g": 30,
        "vitamins": ["Vitamin C (8.1mg)", "Vitamin A (569IU)", "Vitamin B6 (0.045mg)"],
        "minerals": ["Kali (112mg)", "Magie (10mg)", "Canxi (7mg)"],
        "fiber": "0.4g",
        "water_content": "91.45%",
        "benefits": "Cung cấp nước, ít calo, chứa lycopene"
    }
}

# Tạo FRUIT_INFO từ dữ liệu chi tiết để tương thích ngược
FRUIT_INFO = {
    fruit: f"{info['name']}: {', '.join(info['vitamins'][:2])}, {info['benefits']}"
    for fruit, info in FRUIT_NUTRITION_INFO.items()
}

def autodetect_device():
    if torch.backends.mps.is_available():
        return "mps"
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"

def get_fruit_nutrition(fruit_name, estimated_weight_g=100):
    """
    Lấy thông tin dinh dưỡng của trái cây
    
    Args:
        fruit_name (str): Tên trái cây
        estimated_weight_g (int): Khối lượng ước tính (gram)
    
    Returns:
        dict: Thông tin dinh dưỡng chi tiết
    """
    if fruit_name not in FRUIT_NUTRITION_INFO:
        return None
    
    info = FRUIT_NUTRITION_INFO[fruit_name].copy()
    
    # Tính toán calories theo khối lượng
    calorie_ratio = estimated_weight_g / 100
    info['estimated_calories'] = round(info['calories_per_100g'] * calorie_ratio, 1)
    info['estimated_weight'] = estimated_weight_g
    
    return info

def calculate_total_nutrition(detections, estimated_weights=None):
    """
    Tính tổng thông tin dinh dưỡng từ nhiều trái cây được phát hiện
    
    Args:
        detections (list): Danh sách các detection
        estimated_weights (dict): Khối lượng ước tính cho từng loại trái cây
        
    Returns:
        dict: Tổng thông tin dinh dưỡng
    """
    if not estimated_weights:
        estimated_weights = {}
    
    total_calories = 0
    fruit_summary = {}
    
    for detection in detections:
        fruit_name = detection['class_name']
        weight = estimated_weights.get(fruit_name, 100)  # Default 100g
        
        nutrition = get_fruit_nutrition(fruit_name, weight)
        if nutrition:
            total_calories += nutrition['estimated_calories']
            
            if fruit_name in fruit_summary:
                fruit_summary[fruit_name]['count'] += 1
                fruit_summary[fruit_name]['total_calories'] += nutrition['estimated_calories']
            else:
                fruit_summary[fruit_name] = {
                    'name': nutrition['name'],
                    'count': 1,
                    'total_calories': nutrition['estimated_calories'],
                    'avg_weight': weight
                }
    
    return {
        'total_calories': round(total_calories, 1),
        'fruit_summary': fruit_summary,
        'total_fruits': len(detections)
    }

class FruitDetectionInference:
    def __init__(self, model_path, config_path=None, print_info=True):
        """
        Args:
            model_path: đường dẫn model YOLO (.pt)
            config_path: đường dẫn file config YAML (tuỳ chọn). Nếu không có sẽ dùng model.names.
            print_info: in thông tin tổng quan khi khởi tạo
        """
        self.device = autodetect_device()
        self.model = YOLO(model_path)

        # Load class names từ model (ưu tiên model thay vì config)
        if isinstance(self.model.names, dict):
            self.class_names = [str(v) for _, v in sorted(self.model.names.items())]
        else:
            self.class_names = list(self.model.names)
        
        # Fallback sang config nếu model không có names
        if not self.class_names and config_path:
            cfg_p = Path(config_path)
            if cfg_p.exists():
                with open(cfg_p, "r") as f:
                    cfg = yaml.safe_load(f)
                self.class_names = (
                    cfg.get("data", {}).get("names") or
                    cfg.get("names") or
                    []
                )

        if print_info:
            print(f"✅ Model loaded: {model_path}")
            print(f"✅ Device: {self.device}")
            print(f"✅ Classes: {self.class_names}")

    # ---------- Helpers ----------
    def _overlay_info(self, frame, detections, y0=30, dy=24):
        """Vẽ dòng vitamin info cho TẤT CẢ class phát hiện (không giới hạn 3)."""
        seen = []
        for det in detections:
            name = det["class_name"]
            if name not in seen:
                seen.append(name)
        for i, name in enumerate(seen):  # không [:3] nữa
            info = FRUIT_INFO.get(name, f"{name}: chua co thong tin vitamin.")
            y = y0 + i * dy
            cv2.putText(frame, info, (10, y), cv2.FONT_HERSHEY_SIMPLEX,
                        0.65, (0, 200, 0), 2, cv2.LINE_AA)
        return frame

    def _result_to_detections(self, r):
        dets = []
        boxes = r.boxes
        if boxes is None or len(boxes) == 0:
            return dets
        # chuyển sang CPU để an toàn
        for i in range(len(boxes)):
            xyxy = boxes.xyxy[i].detach().cpu().numpy().tolist()
            conf = float(boxes.conf[i].detach().cpu().item())
            cls_id = int(boxes.cls[i].detach().cpu().item())
            cls_name = self.class_names[cls_id] if 0 <= cls_id < len(self.class_names) else f"class_{cls_id}"
            dets.append({"bbox": xyxy, "confidence": conf, "class_id": cls_id, "class_name": cls_name})
        return dets

    # ---------- Modes ----------
    def predict_image(self, image_path, conf_threshold=0.5, save_result=True, show_info=True):
        """Detect 1 ảnh, trả dict kết quả, có thể lưu ảnh đã vẽ."""
        res = self.model.predict(image_path, conf=conf_threshold, device=self.device, verbose=False)
        detections = self._result_to_detections(res[0])

        # Annotate
        annotated = res[0].plot()
        if show_info:
            annotated = self._overlay_info(annotated, detections)

        out_dir = Path("results/images")
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / (Path(image_path).stem + "_detected.jpg")
        if save_result:
            cv2.imwrite(str(out_path), annotated)
            print(f"💾 Saved: {out_path}")

        return {
            "image_path": str(image_path),
            "detections": detections,
            "total_detections": len(detections),
            "output_image": str(out_path) if save_result else None
        }

    def predict_batch(self, image_dir, conf_threshold=0.5, save_results=True, show_info=True):
        """Detect nhiều ảnh trong thư mục."""
        image_dir = Path(image_dir)
        exts = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}
        files = [p for p in image_dir.iterdir() if p.suffix.lower() in exts]
        if not files:
            print(f"⚠️ No images in {image_dir}")
            return []

        print(f"▶ Processing {len(files)} images...")
        results = []
        for i, p in enumerate(sorted(files), 1):
            print(f"  [{i}/{len(files)}] {p.name}")
            results.append(self.predict_image(str(p), conf_threshold, save_result=save_results, show_info=show_info))

        # Report
        self._generate_batch_report(results)
        return results

    def predict_video(self, video_path, output_path=None, conf_threshold=0.5, show_info=True):
        """Detect video và ghi ra video annotate."""
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise RuntimeError(f"Cannot open video: {video_path}")

        fps   = max(1, int(cap.get(cv2.CAP_PROP_FPS)))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height= int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        if output_path is None:
            output_path = f"results/video_{Path(video_path).stem}.mp4"
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

        print(f"▶ Processing video: {video_path} ({width}x{height}@{fps}fps, {total} frames)")
        fidx = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            fidx += 1
            if fidx % max(1, fps//10) == 0:
                print(f"  frame {fidx}/{total}", end="\r")

            res = self.model.predict(frame, conf=conf_threshold, device=self.device, verbose=False)
            annotated = res[0].plot()
            dets = self._result_to_detections(res[0])
            if show_info:
                annotated = self._overlay_info(annotated, dets)
            out.write(annotated)

        cap.release()
        out.release()
        print(f"\n💾 Saved video: {output_path}")

    def real_time_detection(self, source=0, conf_threshold=0.5, show_info=True):
        """Realtime webcam/video file."""
        cap = cv2.VideoCapture(source)
        if not cap.isOpened():
            raise RuntimeError(f"Cannot open source: {source}")

        print("▶ Realtime. Press 'q' to quit.")
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            res = self.model.predict(frame, conf=conf_threshold, device=self.device, verbose=False)
            annotated = res[0].plot()
            dets = self._result_to_detections(res[0])
            if show_info:
                annotated = self._overlay_info(annotated, dets)
            cv2.imshow("Fruit Detection", annotated)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        cap.release()
        cv2.destroyAllWindows()

    # ---------- Reporting ----------
    def _generate_batch_report(self, results):
        """Lưu report + biểu đồ phân bố class cho batch."""
        out_dir = Path("results")
        out_dir.mkdir(parents=True, exist_ok=True)

        total_images = len(results)
        total_dets = sum(len(r["detections"]) for r in results)

        # Đếm per class
        class_counts = {}
        for r in results:
            for d in r["detections"]:
                name = d["class_name"]
                class_counts[name] = class_counts.get(name, 0) + 1

        # Text report
        rpt = out_dir / "batch_report.txt"
        with open(rpt, "w", encoding="utf-8") as f:
            f.write("=== YOLO Fruit Detection Batch Report ===\n\n")
            f.write(f"Total images: {total_images}\n")
            f.write(f"Total detections: {total_dets}\n")
            f.write(f"Avg dets/image: {total_dets/total_images:.2f}\n\n")
            f.write("Class distribution:\n")
            for k in sorted(class_counts.keys()):
                f.write(f"  {k}: {class_counts[k]}\n")
        print(f"💾 Saved report: {rpt}")

        # Plot
        if class_counts:
            plt.figure(figsize=(10, 5))
            classes = list(class_counts.keys())
            counts = list(class_counts.values())
            plt.bar(classes, counts)
            plt.title("Fruit Detection - Class Distribution")
            plt.xlabel("Class")
            plt.ylabel("Detections")
            plt.xticks(rotation=45)
            plt.tight_layout()
            plot_path = out_dir / "class_distribution.png"
            plt.savefig(plot_path, dpi=200, bbox_inches="tight")
            print(f"💾 Saved chart: {plot_path}")


def main():
    ap = argparse.ArgumentParser(description="YOLO Fruit Detection Inference")
    ap.add_argument("--model", required=True, help="Path to trained YOLO model (.pt)")
    ap.add_argument("--source", default="", help="Image/Folder/Video path; ignored in realtime mode")
    ap.add_argument("--conf", type=float, default=0.5, help="Confidence threshold")
    ap.add_argument("--mode", choices=["image", "batch", "video", "realtime"], default="image")
    ap.add_argument("--config", default="", help="Optional YAML config (to load class names)")
    ap.add_argument("--no-info", action="store_true", help="Do not overlay vitamin info")
    args = ap.parse_args()

    cfg_path = args.config if args.config else None
    engine = FruitDetectionInference(args.model, cfg_path)

    show_info = not args.no_info

    if args.mode == "image":
        if not args.source:
            raise SystemExit("--source required for image mode")
        result = engine.predict_image(args.source, conf_threshold=args.conf, save_result=True, show_info=show_info)
        print(f"Found {result['total_detections']} objects in image")
        for d in result["detections"]:
            print(f" - {d['class_name']}: {d['confidence']:.3f}")

    elif args.mode == "batch":
        if not args.source:
            raise SystemExit("--source (folder) required for batch mode")
        engine.predict_batch(args.source, conf_threshold=args.conf, save_results=True, show_info=show_info)

    elif args.mode == "video":
        if not args.source:
            raise SystemExit("--source (video file) required for video mode")
        engine.predict_video(args.source, conf_threshold=args.conf, show_info=show_info)

    elif args.mode == "realtime":
        engine.real_time_detection(conf_threshold=args.conf, show_info=show_info)

if __name__ == "__main__":
    main()