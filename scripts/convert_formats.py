"""
Script to convert between different annotation formats
"""
import json
import xml.etree.ElementTree as ET
from pathlib import Path
import argparse
import yaml
import cv2

def coco_to_yolo(coco_json, output_dir, images_dir):
    """Convert COCO format to YOLO format"""
    with open(coco_json, 'r') as f:
        coco_data = json.load(f)
    
    # Create output directory
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Create image info mapping
    image_info = {img['id']: img for img in coco_data['images']}
    
    # Process annotations
    for ann in coco_data['annotations']:
        image_id = ann['image_id']
        image_data = image_info[image_id]
        
        # Get image dimensions
        img_width = image_data['width']
        img_height = image_data['height']
        
        # Convert bbox
        x, y, width, height = ann['bbox']
        center_x = (x + width / 2) / img_width
        center_y = (y + height / 2) / img_height
        norm_width = width / img_width
        norm_height = height / img_height
        
        # Create label file
        image_name = image_data['file_name']
        label_name = Path(image_name).stem + '.txt'
        label_path = output_dir / label_name
        
        # Write YOLO annotation
        with open(label_path, 'a') as f:
            f.write(f"{ann['category_id']} {center_x:.6f} {center_y:.6f} {norm_width:.6f} {norm_height:.6f}\n")
    
    print(f"Converted COCO to YOLO format in {output_dir}")

def pascal_voc_to_yolo(xml_dir, output_dir, class_names):
    """Convert Pascal VOC XML format to YOLO format"""
    xml_dir = Path(xml_dir)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    class_to_id = {name: idx for idx, name in enumerate(class_names)}
    
    for xml_file in xml_dir.glob('*.xml'):
        tree = ET.parse(xml_file)
        root = tree.getroot()
        
        # Get image dimensions
        size = root.find('size')
        img_width = int(size.find('width').text)
        img_height = int(size.find('height').text)
        
        # Create label file
        label_file = output_dir / f"{xml_file.stem}.txt"
        
        with open(label_file, 'w') as f:
            for obj in root.findall('object'):
                class_name = obj.find('name').text
                if class_name not in class_to_id:
                    continue
                
                class_id = class_to_id[class_name]
                
                bbox = obj.find('bndbox')
                xmin = int(bbox.find('xmin').text)
                ymin = int(bbox.find('ymin').text)
                xmax = int(bbox.find('xmax').text)
                ymax = int(bbox.find('ymax').text)
                
                # Convert to YOLO format
                center_x = (xmin + xmax) / 2 / img_width
                center_y = (ymin + ymax) / 2 / img_height
                width = (xmax - xmin) / img_width
                height = (ymax - ymin) / img_height
                
                f.write(f"{class_id} {center_x:.6f} {center_y:.6f} {width:.6f} {height:.6f}\n")
    
    print(f"Converted Pascal VOC to YOLO format in {output_dir}")

def yolo_to_coco(images_dir, labels_dir, output_json, class_names):
    """Convert YOLO format to COCO format"""
    images_dir = Path(images_dir)
    labels_dir = Path(labels_dir)
    
    coco_data = {
        'images': [],
        'annotations': [],
        'categories': []
    }
    
    # Add categories
    for i, class_name in enumerate(class_names):
        coco_data['categories'].append({
            'id': i,
            'name': class_name,
            'supercategory': 'fruit'
        })
    
    annotation_id = 1
    
    # Process images
    for img_id, img_file in enumerate(images_dir.glob('*.jpg'), 1):
        # Load image to get dimensions
        img = cv2.imread(str(img_file))
        if img is None:
            continue
            
        h, w = img.shape[:2]
        
        # Add image info
        coco_data['images'].append({
            'id': img_id,
            'file_name': img_file.name,
            'width': w,
            'height': h
        })
        
        # Process labels
        label_file = labels_dir / f"{img_file.stem}.txt"
        if label_file.exists():
            with open(label_file, 'r') as f:
                for line in f:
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
                        
                        coco_data['annotations'].append({
                            'id': annotation_id,
                            'image_id': img_id,
                            'category_id': int(class_id),
                            'bbox': [x1, y1, width, height],
                            'area': width * height,
                            'iscrowd': 0
                        })
                        
                        annotation_id += 1
    
    # Save COCO format
    with open(output_json, 'w') as f:
        json.dump(coco_data, f, indent=2)
    
    print(f"Converted YOLO to COCO format: {output_json}")

def main():
    parser = argparse.ArgumentParser(description="Convert annotation formats")
    parser.add_argument("--format", choices=['coco2yolo', 'voc2yolo', 'yolo2coco'], 
                       required=True, help="Conversion format")
    parser.add_argument("--input", required=True, help="Input file/directory")
    parser.add_argument("--output", required=True, help="Output directory/file")
    parser.add_argument("--images", help="Images directory (for some conversions)")
    parser.add_argument("--classes", nargs="+", help="Class names")
    
    args = parser.parse_args()
    
    if args.format == 'coco2yolo':
        coco_to_yolo(args.input, args.output, args.images)
    elif args.format == 'voc2yolo':
        if not args.classes:
            print("Error: --classes required for VOC to YOLO conversion")
            return
        pascal_voc_to_yolo(args.input, args.output, args.classes)
    elif args.format == 'yolo2coco':
        if not args.classes or not args.images:
            print("Error: --classes and --images required for YOLO to COCO conversion")
            return
        yolo_to_coco(args.images, args.input, args.output, args.classes)

if __name__ == "__main__":
    main()