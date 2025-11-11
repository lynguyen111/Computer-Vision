"""
Script to download sample fruit dataset for testing
"""
import os
import requests
import zipfile
from pathlib import Path
import argparse

def download_file(url, filename):
    """Download file from URL"""
    print(f"Downloading {filename}...")
    response = requests.get(url, stream=True)
    response.raise_for_status()
    
    with open(filename, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    
    print(f"Downloaded {filename}")

def extract_zip(zip_path, extract_to):
    """Extract zip file"""
    print(f"Extracting {zip_path}...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)
    print(f"Extracted to {extract_to}")

def download_sample_dataset():
    """Download sample fruit dataset"""
    # Create data directory
    data_dir = Path("sample_data")
    data_dir.mkdir(exist_ok=True)
    
    print("=== Sample Dataset Download ===")
    print("This script will help you get started with sample data.")
    print("\nRecommended datasets:")
    print("1. Fruit Images for Object Detection (Kaggle)")
    print("2. Open Images Dataset (Google)")
    print("3. COCO Dataset (subset with fruits)")
    
    print("\nTo get started:")
    print("1. Visit https://www.kaggle.com/mbkinaci/fruit-images-for-object-detection")
    print("2. Download the dataset")
    print("3. Extract to sample_data/ directory")
    print("4. Run data preparation script")
    
    # Create sample structure
    sample_dirs = [
        "sample_data/images",
        "sample_data/annotations"
    ]
    
    for dir_path in sample_dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    # Create sample README
    readme_content = """
# Sample Dataset

This directory should contain your fruit detection dataset.

## Structure:
```
sample_data/
├── images/          # Raw images
├── annotations/     # Annotation files (COCO, YOLO, etc.)
└── README.md       # This file
```

## Getting Data:

### Option 1: Kaggle Dataset
1. Visit: https://www.kaggle.com/mbkinaci/fruit-images-for-object-detection
2. Download and extract here

### Option 2: Custom Dataset
1. Collect fruit images
2. Annotate using labelImg or similar tool
3. Convert to YOLO format

### Option 3: Use Roboflow
1. Visit: https://roboflow.com/
2. Search for fruit detection datasets
3. Download in YOLO format
"""
    
    with open("sample_data/README.md", "w") as f:
        f.write(readme_content)
    
    print(f"\nSample data structure created in {data_dir}/")
    print("Please add your dataset files and run the data preparation script.")

def main():
    parser = argparse.ArgumentParser(description="Download sample fruit dataset")
    parser.add_argument("--auto", action="store_true", help="Auto download if available")
    
    args = parser.parse_args()
    
    download_sample_dataset()

if __name__ == "__main__":
    main()