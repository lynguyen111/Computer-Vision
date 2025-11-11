"""
Utility functions for YOLO fruit detection
"""
import os
import json
import cv2
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import yaml

def download_sample_dataset():
    """Download sample fruit dataset for testing"""
    print("To get started with your fruit detection project, you'll need:")
    print("\n1. A dataset of fruit images")
    print("2. Annotations in YOLO format")
    print("\nSuggested datasets:")
    print("- Fruit Images for Object Detection: https://www.kaggle.com/mbkinaci/fruit-images-for-object-detection")
    print("- Fruit and Vegetable Detection: https://www.kaggle.com/kritikseth/fruit-and-vegetable-image-recognition")
    print("- RoboFlow fruit datasets: https://roboflow.com/")
    print("\nFor custom datasets:")
    print("- Use labelImg or LabelBox for annotation")
    print("- Export annotations in YOLO format")

def visualize_annotations(image_path, label_path, class_names):
    """Visualize YOLO format annotations on image"""
    # Load image
    image = cv2.imread(image_path)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    h, w = image.shape[:2]
    
    # Load annotations
    if not os.path.exists(label_path):
        print(f"Label file not found: {label_path}")
        return
    
    with open(label_path, 'r') as f:
        lines = f.readlines()
    
    plt.figure(figsize=(12, 8))
    plt.imshow(image)
    
    colors = plt.cm.Set3(np.linspace(0, 1, len(class_names)))
    
    for line in lines:
        parts = line.strip().split()
        if len(parts) != 5:
            continue
            
        class_id, x_center, y_center, width, height = map(float, parts)
        class_id = int(class_id)
        
        # Convert YOLO format to pixel coordinates
        x_center *= w
        y_center *= h
        width *= w
        height *= h
        
        x1 = x_center - width / 2
        y1 = y_center - height / 2
        x2 = x_center + width / 2
        y2 = y_center + height / 2
        
        # Draw bounding box
        rect = plt.Rectangle((x1, y1), width, height, 
                           fill=False, color=colors[class_id], linewidth=2)
        plt.gca().add_patch(rect)
        
        # Add label
        if class_id < len(class_names):
            plt.text(x1, y1-5, class_names[class_id], 
                    color=colors[class_id], fontsize=12, fontweight='bold')
    
    plt.axis('off')
    plt.title(f"Annotations: {Path(image_path).name}")
    plt.tight_layout()
    plt.show()

def analyze_dataset(dataset_dir, class_names):
    """Analyze dataset statistics"""
    stats = {
        'total_images': 0,
        'total_annotations': 0,
        'class_distribution': Counter(),
        'bbox_sizes': [],
        'images_per_split': {'train': 0, 'val': 0}
    }
    
    for split in ['train', 'val']:
        img_dir = Path(dataset_dir) / 'images' / split
        label_dir = Path(dataset_dir) / 'labels' / split
        
        if not img_dir.exists() or not label_dir.exists():
            continue
        
        image_files = list(img_dir.glob('*.jpg')) + list(img_dir.glob('*.png'))
        stats['images_per_split'][split] = len(image_files)
        stats['total_images'] += len(image_files)
        
        for img_file in image_files:
            label_file = label_dir / f"{img_file.stem}.txt"
            
            if label_file.exists():
                with open(label_file, 'r') as f:
                    lines = f.readlines()
                
                for line in lines:
                    parts = line.strip().split()
                    if len(parts) == 5:
                        class_id, x, y, w, h = map(float, parts)
                        class_id = int(class_id)
                        
                        if class_id < len(class_names):
                            stats['class_distribution'][class_names[class_id]] += 1
                        
                        stats['bbox_sizes'].append((w, h))
                        stats['total_annotations'] += 1
    
    # Print statistics
    print("=== Dataset Analysis ===")
    print(f"Total images: {stats['total_images']}")
    print(f"Total annotations: {stats['total_annotations']}")
    print(f"Average annotations per image: {stats['total_annotations']/stats['total_images']:.2f}")
    print(f"\nImages per split:")
    for split, count in stats['images_per_split'].items():
        print(f"  {split}: {count}")
    
    print(f"\nClass distribution:")
    for class_name, count in stats['class_distribution'].most_common():
        print(f"  {class_name}: {count}")
    
    # Visualizations
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # Class distribution
    if stats['class_distribution']:
        classes = list(stats['class_distribution'].keys())
        counts = list(stats['class_distribution'].values())
        
        axes[0, 0].bar(classes, counts)
        axes[0, 0].set_title('Class Distribution')
        axes[0, 0].set_xlabel('Fruit Class')
        axes[0, 0].set_ylabel('Number of Instances')
        axes[0, 0].tick_params(axis='x', rotation=45)
    
    # Split distribution
    splits = list(stats['images_per_split'].keys())
    split_counts = list(stats['images_per_split'].values())
    
    axes[0, 1].pie(split_counts, labels=splits, autopct='%1.1f%%')
    axes[0, 1].set_title('Train/Val Split')
    
    # Bounding box size distribution
    if stats['bbox_sizes']:
        widths, heights = zip(*stats['bbox_sizes'])
        
        axes[1, 0].scatter(widths, heights, alpha=0.5)
        axes[1, 0].set_title('Bounding Box Sizes')
        axes[1, 0].set_xlabel('Width (normalized)')
        axes[1, 0].set_ylabel('Height (normalized)')
        
        # Size histogram
        sizes = [w * h for w, h in stats['bbox_sizes']]
        axes[1, 1].hist(sizes, bins=30, alpha=0.7)
        axes[1, 1].set_title('Bounding Box Area Distribution')
        axes[1, 1].set_xlabel('Area (normalized)')
        axes[1, 1].set_ylabel('Frequency')
    
    plt.tight_layout()
    plt.savefig('dataset_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return stats

def create_annotation_template(image_dir, output_dir):
    """Create template annotation files for manual labeling"""
    image_dir = Path(image_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp'}
    image_files = [f for f in image_dir.glob('*') 
                  if f.suffix.lower() in image_extensions]
    
    for img_file in image_files:
        label_file = output_dir / f"{img_file.stem}.txt"
        if not label_file.exists():
            # Create empty label file
            label_file.touch()
    
    print(f"Created {len(image_files)} annotation template files in {output_dir}")

def convert_yolo_to_coco(dataset_dir, output_file):
    """Convert YOLO format dataset to COCO format"""
    with open(Path(dataset_dir) / 'data.yaml', 'r') as f:
        data_config = yaml.safe_load(f)
    
    class_names = data_config['names']
    
    coco_format = {
        'images': [],
        'annotations': [],
        'categories': []
    }
    
    # Add categories
    for i, class_name in enumerate(class_names):
        coco_format['categories'].append({
            'id': i,
            'name': class_name,
            'supercategory': 'fruit'
        })
    
    annotation_id = 1
    
    for split in ['train', 'val']:
        img_dir = Path(dataset_dir) / 'images' / split
        label_dir = Path(dataset_dir) / 'labels' / split
        
        if not img_dir.exists() or not label_dir.exists():
            continue
        
        image_files = list(img_dir.glob('*.jpg')) + list(img_dir.glob('*.png'))
        
        for img_id, img_file in enumerate(image_files, 1):
            # Load image to get dimensions
            image = cv2.imread(str(img_file))
            h, w = image.shape[:2]
            
            # Add image info
            coco_format['images'].append({
                'id': img_id,
                'file_name': img_file.name,
                'width': w,
                'height': h
            })
            
            # Process annotations
            label_file = label_dir / f"{img_file.stem}.txt"
            
            if label_file.exists():
                with open(label_file, 'r') as f:
                    lines = f.readlines()
                
                for line in lines:
                    parts = line.strip().split()
                    if len(parts) == 5:
                        class_id, x_center, y_center, width, height = map(float, parts)
                        
                        # Convert to COCO format
                        x_center *= w
                        y_center *= h
                        width *= w
                        height *= h
                        
                        x1 = x_center - width / 2
                        y1 = y_center - height / 2
                        
                        coco_format['annotations'].append({
                            'id': annotation_id,
                            'image_id': img_id,
                            'category_id': int(class_id),
                            'bbox': [x1, y1, width, height],
                            'area': width * height,
                            'iscrowd': 0
                        })
                        
                        annotation_id += 1
    
    # Save COCO format file
    with open(output_file, 'w') as f:
        json.dump(coco_format, f, indent=2)
    
    print(f"COCO format dataset saved to {output_file}")

def evaluate_model_performance(results_dir):
    """Evaluate and visualize model performance from training results"""
    results_dir = Path(results_dir)
    
    # Load results CSV if available
    csv_file = results_dir / 'results.csv'
    if csv_file.exists():
        import pandas as pd
        df = pd.read_csv(csv_file)
        
        # Create comprehensive performance plots
        fig, axes = plt.subplots(3, 2, figsize=(15, 18))
        
        # Training and validation loss
        axes[0, 0].plot(df['epoch'], df['train/box_loss'], 'b-', label='Train Box Loss')
        axes[0, 0].plot(df['epoch'], df['val/box_loss'], 'r-', label='Val Box Loss')
        axes[0, 0].set_title('Box Loss')
        axes[0, 0].set_xlabel('Epoch')
        axes[0, 0].set_ylabel('Loss')
        axes[0, 0].legend()
        axes[0, 0].grid(True)
        
        axes[0, 1].plot(df['epoch'], df['train/cls_loss'], 'b-', label='Train Class Loss')
        axes[0, 1].plot(df['epoch'], df['val/cls_loss'], 'r-', label='Val Class Loss')
        axes[0, 1].set_title('Classification Loss')
        axes[0, 1].set_xlabel('Epoch')
        axes[0, 1].set_ylabel('Loss')
        axes[0, 1].legend()
        axes[0, 1].grid(True)
        
        # Precision and Recall
        axes[1, 0].plot(df['epoch'], df['metrics/precision(B)'], 'g-', label='Precision')
        axes[1, 0].plot(df['epoch'], df['metrics/recall(B)'], 'orange', label='Recall')
        axes[1, 0].set_title('Precision and Recall')
        axes[1, 0].set_xlabel('Epoch')
        axes[1, 0].set_ylabel('Score')
        axes[1, 0].legend()
        axes[1, 0].grid(True)
        
        # mAP metrics
        axes[1, 1].plot(df['epoch'], df['metrics/mAP50(B)'], 'purple', label='mAP@0.5')
        axes[1, 1].plot(df['epoch'], df['metrics/mAP50-95(B)'], 'brown', label='mAP@0.5:0.95')
        axes[1, 1].set_title('mAP Metrics')
        axes[1, 1].set_xlabel('Epoch')
        axes[1, 1].set_ylabel('mAP')
        axes[1, 1].legend()
        axes[1, 1].grid(True)
        
        # Learning rate
        if 'lr/pg0' in df.columns:
            axes[2, 0].plot(df['epoch'], df['lr/pg0'], 'red', label='Learning Rate')
            axes[2, 0].set_title('Learning Rate Schedule')
            axes[2, 0].set_xlabel('Epoch')
            axes[2, 0].set_ylabel('Learning Rate')
            axes[2, 0].legend()
            axes[2, 0].grid(True)
        
        # Model size metrics if available
        if 'model/GFLOPs' in df.columns:
            axes[2, 1].plot(df['epoch'], df['model/parameters'], 'cyan', label='Parameters (M)')
            axes[2, 1].set_title('Model Complexity')
            axes[2, 1].set_xlabel('Epoch')
            axes[2, 1].set_ylabel('Parameters (M)')
            axes[2, 1].legend()
            axes[2, 1].grid(True)
        
        plt.tight_layout()
        plt.savefig(results_dir / 'comprehensive_performance.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # Print final metrics
        if len(df) > 0:
            final_row = df.iloc[-1]
            print("=== Final Training Metrics ===")
            print(f"mAP@0.5: {final_row['metrics/mAP50(B)']:.4f}")
            print(f"mAP@0.5:0.95: {final_row['metrics/mAP50-95(B)']:.4f}")
            print(f"Precision: {final_row['metrics/precision(B)']:.4f}")
            print(f"Recall: {final_row['metrics/recall(B)']:.4f}")
            print(f"Final Box Loss: {final_row['val/box_loss']:.4f}")
            print(f"Final Class Loss: {final_row['val/cls_loss']:.4f}")

if __name__ == "__main__":
    # Example usage
    download_sample_dataset()
