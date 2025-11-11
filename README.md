# YOLO Fruit Detection System

A comprehensive Python system for training YOLO models to detect and classify fruits. This project provides end-to-end functionality from dataset preparation to model deployment.

## Features

- **Complete YOLO Training Pipeline**: Train custom fruit detection models using YOLOv8
- **Dataset Management**: Tools for dataset preparation, validation, and analysis
- **Multiple Inference Modes**: Support for images, batch processing, video, and real-time detection
- **Performance Analysis**: Comprehensive training metrics and visualization
- **Model Export**: Export trained models to various formats (ONNX, TorchScript, etc.)
- **Configurable**: Easy-to-modify YAML configuration files

## Supported Fruit Classes

The default configuration supports 10 fruit classes:
- Apple
- Banana  
- Orange
- Grape
- Strawberry
- Pineapple
- Watermelon
- Mango
- Kiwi
- Peach

## Installation

1. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set up the dataset structure:**
```bash
python src/data_preparation.py
```

## Dataset Preparation

### Option 1: Use Existing Dataset

1. Download a fruit detection dataset from:
   - [Kaggle Fruit Images for Object Detection](https://www.kaggle.com/mbkinaci/fruit-images-for-object-detection)
   - [RoboFlow Public Datasets](https://roboflow.com/)

2. Organize your data:
```
dataset/
├── images/
│   ├── train/
│   └── val/
├── labels/
│   ├── train/
│   └── val/
└── data.yaml
```

### Option 2: Create Custom Dataset

1. **Collect Images**: Gather fruit images and place them in `dataset/raw_data/`

2. **Annotate Images**: Use tools like:
   - [labelImg](https://github.com/tzutalin/labelImg)
   - [LabelBox](https://labelbox.com/)
   - [Roboflow](https://roboflow.com/)

3. **Prepare Dataset**:
```bash
python src/data_preparation.py
```

4. **Validate Dataset**:
```python
from src.data_preparation import DatasetPreparator
preparator = DatasetPreparator()
preparator.validate_dataset()
```

## Training

### Quick Start
```bash
python src/train.py
```

### Custom Configuration
Modify `config/train_config.yaml` to adjust:
- Model architecture (YOLOv8n/s/m/l/x)
- Training hyperparameters
- Data augmentation settings
- Output directories

### Training Options
```python
from src.train import FruitDetectionTrainer

trainer = FruitDetectionTrainer('config/train_config.yaml')
trainer.train()
trainer.evaluate()
trainer.export_model(format='onnx')
```

## Inference

### Single Image
```bash
python src/inference.py --model runs/detect/fruit_detection/weights/best.pt --source path/to/image.jpg --mode image
```

### Batch Processing
```bash
python src/inference.py --model runs/detect/fruit_detection/weights/best.pt --source path/to/images/ --mode batch
```

### Video Processing
```bash
python src/inference.py --model runs/detect/fruit_detection/weights/best.pt --source path/to/video.mp4 --mode video
```

### Real-time Detection
```bash
python src/inference.py --model runs/detect/fruit_detection/weights/best.pt --source 0 --mode realtime
```

### Programmatic Usage
```python
from src.inference import FruitDetectionInference

detector = FruitDetectionInference('path/to/model.pt')

# Single image
result = detector.predict_image('image.jpg', conf_threshold=0.5)
print(f"Found {result['total_detections']} fruits")

# Batch processing
results = detector.predict_batch('images/', conf_threshold=0.5)
```

## Dataset Analysis

Analyze your dataset statistics:
```python
from src.utils import analyze_dataset

stats = analyze_dataset('dataset/', ['apple', 'banana', 'orange', ...])
```

Visualize annotations:
```python
from src.utils import visualize_annotations

visualize_annotations('image.jpg', 'label.txt', ['apple', 'banana', ...])
```

## Web Demo (FastAPI + Next.js)

Run the included FastAPI service to expose your trained weights and connect it with the Next.js UI located in `code (3)`.

1. **Backend (FastAPI)**
   ```bash
   # from the repo root
   uvicorn backend.main:app --reload --port 8000
   ```
   - The server loads `project/runs/fruit2/weights/best.pt` by default. Override via `MODEL_PATH=/absolute/path/to/best.pt`.
   - Allow custom config with `MODEL_CONFIG=/path/to/train_config.yaml`.

2. **Frontend (Next.js)**
   ```bash
   cd "code (3)"
   echo "NEXT_PUBLIC_BACKEND_URL=http://127.0.0.1:8000" > .env.local
   pnpm install
   pnpm dev
   ```
   Uploading an image from the UI will now call the FastAPI `/detect` endpoint and render real bounding boxes plus nutrition hints from the YOLO model.

## Configuration

### Training Configuration (`config/train_config.yaml`)
```yaml
# Dataset
data:
  train_images: "dataset/images/train"
  val_images: "dataset/images/val"
  nc: 10
  names: ["apple", "banana", "orange", ...]

# Model
model:
  architecture: "yolov8n"  # yolov8n, yolov8s, yolov8m, yolov8l, yolov8x
  pretrained: true

# Training
training:
  epochs: 100
  batch_size: 16
  learning_rate: 0.01
```

### Model Architectures
- **YOLOv8n**: Fastest, smallest model (6.2M parameters)
- **YOLOv8s**: Small model (11.2M parameters)
- **YOLOv8m**: Medium model (25.9M parameters)  
- **YOLOv8l**: Large model (43.7M parameters)
- **YOLOv8x**: Extra large model (68.2M parameters)

## Results and Evaluation

Training outputs include:
- **Trained weights**: `runs/detect/fruit_detection/weights/best.pt`
- **Training plots**: Loss curves, mAP metrics, confusion matrix
- **Validation results**: Performance on validation set
- **Exported models**: ONNX, TorchScript formats

### Performance Metrics
- **mAP@0.5**: Mean Average Precision at IoU threshold 0.5
- **mAP@0.5:0.95**: Mean Average Precision averaged over IoU thresholds 0.5-0.95
- **Precision**: True positives / (True positives + False positives)
- **Recall**: True positives / (True positives + False negatives)

## Troubleshooting

### Common Issues

1. **CUDA out of memory**: Reduce batch size in config
2. **No detections**: Lower confidence threshold or retrain with more data
3. **Poor performance**: Increase training epochs, add more training data, or use data augmentation

### Requirements
- Python 3.8+
- PyTorch 2.0+
- CUDA (optional, for GPU acceleration)
- 8GB+ RAM recommended
- GPU with 4GB+ VRAM recommended

## Advanced Usage

### Custom Loss Functions
Modify loss weights in configuration:
```yaml
training:
  box: 7.5    # Box loss weight
  cls: 0.5    # Classification loss weight  
  dfl: 1.5    # DFL loss weight
```

### Data Augmentation
Customize augmentation parameters:
```yaml
augmentation:
  hsv_h: 0.015      # HSV hue augmentation
  hsv_s: 0.7        # HSV saturation
  hsv_v: 0.4        # HSV value
  degrees: 0.0      # Rotation degrees
  translate: 0.1    # Translation
  scale: 0.5        # Scale variation
  fliplr: 0.5       # Horizontal flip probability
  mosaic: 1.0       # Mosaic augmentation
```

### Multi-GPU Training
For multiple GPUs, YOLOv8 automatically detects and uses available devices.

## Project Structure
```
yolo-fruit-detection/
├── config/
│   └── train_config.yaml          # Training configuration
├── src/
│   ├── data_preparation.py        # Dataset preparation utilities
│   ├── train.py                   # Training script
│   ├── inference.py               # Inference script
│   └── utils.py                   # Utility functions
├── dataset/
│   ├── images/                    # Training/validation images
│   ├── labels/                    # YOLO format annotations
│   └── data.yaml                  # Dataset configuration
├── runs/                          # Training outputs
├── results/                       # Inference results
├── requirements.txt               # Python dependencies
└── README.md                      # This file
```

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For questions or issues, please open an issue on GitHub or refer to the [Ultralytics YOLO documentation](https://docs.ultralytics.com/).


cd "/Users/nguyenly/Documents/CV/nhandien_fruit"
source venv_new/bin/activate
python backend/main.py


cd "/Users/nguyenly/Documents/CV/nhandien_fruit/code (3)"
npm run dev