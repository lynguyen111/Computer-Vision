"""
Data preparation utilities for YOLO fruit detection training
"""
import os
import shutil
import random
from pathlib import Path
import json
import cv2
import numpy as np
from PIL import Image
import yaml

class DatasetPreparator:
    def __init__(self, config_path="config/train_config.yaml"):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.fruit_classes = self.config['data']['names']
        self.class_to_id = {name: idx for idx, name in enumerate(self.fruit_classes)}
        
    def create_directory_structure(self, base_dir="dataset"):
        """Create YOLO dataset directory structure"""
        dirs = [
            f"{base_dir}/images/train",
            f"{base_dir}/images/val",
            f"{base_dir}/labels/train",
            f"{base_dir}/labels/val",
            f"{base_dir}/raw_data"
        ]
        
        for dir_path in dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
        
        print(f"Created dataset structure in {base_dir}/")
    
    def convert_coco_to_yolo(self, coco_json_path, images_dir, output_dir):
        """Convert COCO format annotations to YOLO format"""
        with open(coco_json_path, 'r') as f:
            coco_data = json.load(f)
        
        # Create mapping for image ids
        image_info = {img['id']: img for img in coco_data['images']}
        
        # Process annotations
        for ann in coco_data['annotations']:
            image_id = ann['image_id']
            image_info_item = image_info[image_id]
            
            # Get image dimensions
            img_width = image_info_item['width']
            img_height = image_info_item['height']
            
            # Convert bbox format
            x, y, width, height = ann['bbox']
            
            # Convert to YOLO format (center_x, center_y, width, height) normalized
            center_x = (x + width / 2) / img_width
            center_y = (y + height / 2) / img_height
            norm_width = width / img_width
            norm_height = height / img_height
            
            # Get class id
            class_id = ann['category_id']
            
            # Create label file
            image_name = image_info_item['file_name']
            label_name = os.path.splitext(image_name)[0] + '.txt'
            label_path = os.path.join(output_dir, 'labels', label_name)
            
            # Write YOLO format annotation
            with open(label_path, 'a') as f:
                f.write(f"{class_id} {center_x:.6f} {center_y:.6f} {norm_width:.6f} {norm_height:.6f}\n")
    
    def split_dataset(self, images_dir, labels_dir, train_ratio=0.8):
        """Split dataset into train and validation sets"""
        image_files = [f for f in os.listdir(images_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        random.shuffle(image_files)
        split_point = int(len(image_files) * train_ratio)
        
        train_images = image_files[:split_point]
        val_images = image_files[split_point:]
        
        # Move files to respective directories
        for img_file in train_images:
            # Move image
            src_img = os.path.join(images_dir, img_file)
            dst_img = os.path.join("dataset/images/train", img_file)
            shutil.copy2(src_img, dst_img)
            
            # Move corresponding label
            label_file = os.path.splitext(img_file)[0] + '.txt'
            src_label = os.path.join(labels_dir, label_file)
            dst_label = os.path.join("dataset/labels/train", label_file)
            if os.path.exists(src_label):
                shutil.copy2(src_label, dst_label)
        
        for img_file in val_images:
            # Move image
            src_img = os.path.join(images_dir, img_file)
            dst_img = os.path.join("dataset/images/val", img_file)
            shutil.copy2(src_img, dst_img)
            
            # Move corresponding label
            label_file = os.path.splitext(img_file)[0] + '.txt'
            src_label = os.path.join(labels_dir, label_file)
            dst_label = os.path.join("dataset/labels/val", label_file)
            if os.path.exists(src_label):
                shutil.copy2(src_label, dst_label)
        
        print(f"Dataset split complete:")
        print(f"Training images: {len(train_images)}")
        print(f"Validation images: {len(val_images)}")
    
    def create_dataset_yaml(self, output_path="dataset/data.yaml"):
        """Create YOLO dataset configuration file"""
        dataset_config = {
            'path': os.path.abspath('dataset'),
            'train': 'images/train',
            'val': 'images/val',
            'nc': len(self.fruit_classes),
            'names': self.fruit_classes
        }
        
        with open(output_path, 'w') as f:
            yaml.dump(dataset_config, f, default_flow_style=False)
        
        print(f"Dataset YAML created at {output_path}")
    
    def validate_dataset(self, dataset_path="dataset"):
        """Validate dataset structure and annotations"""
        issues = []
        
        for split in ['train', 'val']:
            img_dir = os.path.join(dataset_path, 'images', split)
            label_dir = os.path.join(dataset_path, 'labels', split)
            
            if not os.path.exists(img_dir):
                issues.append(f"Missing directory: {img_dir}")
                continue
                
            if not os.path.exists(label_dir):
                issues.append(f"Missing directory: {label_dir}")
                continue
            
            image_files = [f for f in os.listdir(img_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            
            for img_file in image_files:
                label_file = os.path.splitext(img_file)[0] + '.txt'
                label_path = os.path.join(label_dir, label_file)
                
                if not os.path.exists(label_path):
                    issues.append(f"Missing label file: {label_path}")
                    continue
                
                # Validate label format
                try:
                    with open(label_path, 'r') as f:
                        for line_num, line in enumerate(f, 1):
                            parts = line.strip().split()
                            if len(parts) != 5:
                                issues.append(f"Invalid label format in {label_path}, line {line_num}")
                                continue
                            
                            class_id, x, y, w, h = map(float, parts)
                            
                            if class_id < 0 or class_id >= len(self.fruit_classes):
                                issues.append(f"Invalid class_id {class_id} in {label_path}, line {line_num}")
                            
                            if not (0 <= x <= 1 and 0 <= y <= 1 and 0 <= w <= 1 and 0 <= h <= 1):
                                issues.append(f"Invalid coordinates in {label_path}, line {line_num}")
                
                except Exception as e:
                    issues.append(f"Error reading {label_path}: {e}")
        
        if issues:
            print("Dataset validation issues found:")
            for issue in issues:
                print(f"  - {issue}")
            return False
        else:
            print("Dataset validation passed!")
            return True

def main():
    """Example usage of dataset preparation"""
    preparator = DatasetPreparator()
    
    # Create directory structure
    preparator.create_directory_structure()
    
    # Create dataset YAML
    preparator.create_dataset_yaml()
    
    print("Dataset preparation utilities ready!")
    print("\nNext steps:")
    print("1. Place your images in dataset/raw_data/")
    print("2. Annotate your images or convert from existing format")
    print("3. Run split_dataset() to organize into train/val splits")
    print("4. Run validate_dataset() to check for issues")

if __name__ == "__main__":
    main()
