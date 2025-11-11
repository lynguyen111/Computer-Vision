"""
Example usage of the YOLO Fruit Detection System
This script demonstrates various use cases and workflows
"""
import os
from pathlib import Path

# Import our modules
from src.data_preparation import DatasetPreparator
from src.train import FruitDetectionTrainer
from src.inference import FruitDetectionInference
from src.utils import analyze_dataset, visualize_annotations, download_sample_dataset

def example_dataset_preparation():
    """Example: Prepare dataset for training"""
    print("=== Dataset Preparation Example ===")
    
    # Initialize preparator
    preparator = DatasetPreparator()
    
    # Create directory structure
    preparator.create_directory_structure()
    
    # Create dataset YAML
    preparator.create_dataset_yaml()
    
    # Validate dataset (after you add your data)
    # preparator.validate_dataset()
    
    print("Dataset preparation completed!")

def example_training():
    """Example: Train YOLO model"""
    print("=== Training Example ===")
    
    # Check if dataset exists
    if not os.path.exists('dataset/data.yaml'):
        print("Dataset not found! Please prepare dataset first.")
        return
    
    # Initialize trainer
    trainer = FruitDetectionTrainer()
    
    # Train model
    print("Starting training...")
    trainer.train()
    
    # Evaluate model
    print("Evaluating model...")
    trainer.evaluate()
    
    # Export model to different formats
    print("Exporting model...")
    trainer.export_model(format='onnx')
    trainer.export_model(format='torchscript')
    
    # Visualize training results
    trainer.visualize_training_results()
    
    print("Training completed!")

def example_inference():
    """Example: Run inference on trained model"""
    print("=== Inference Example ===")
    
    # Path to trained model
    model_path = "runs/detect/fruit_detection/weights/best.pt"
    
    if not os.path.exists(model_path):
        print(f"Trained model not found at {model_path}")
        print("Please train a model first using example_training()")
        return
    
    # Initialize inference engine
    detector = FruitDetectionInference(model_path)
    
    # Example 1: Single image prediction
    # detector.predict_image('path/to/your/image.jpg')
    
    # Example 2: Batch prediction
    # detector.predict_batch('path/to/image/directory/')
    
    # Example 3: Video processing
    # detector.predict_video('path/to/video.mp4')
    
    # Example 4: Real-time detection from webcam
    # detector.real_time_detection(source=0)
    
    print("Inference examples ready!")
    print("Uncomment the lines above to test different inference modes")

def example_dataset_analysis():
    """Example: Analyze dataset statistics"""
    print("=== Dataset Analysis Example ===")
    
    if not os.path.exists('dataset/data.yaml'):
        print("Dataset not found! Please prepare dataset first.")
        return
    
    # Load class names
    import yaml
    with open('dataset/data.yaml', 'r') as f:
        data_config = yaml.safe_load(f)
    
    class_names = data_config['names']
    
    # Analyze dataset
    stats = analyze_dataset('dataset', class_names)
    
    print("Dataset analysis completed!")

def example_custom_configuration():
    """Example: Create custom training configuration"""
    print("=== Custom Configuration Example ===")
    
    import yaml
    
    # Custom configuration
    custom_config = {
        'data': {
            'train_images': "dataset/images/train",
            'val_images': "dataset/images/val",
            'train_labels': "dataset/labels/train", 
            'val_labels': "dataset/labels/val",
            'nc': 5,  # Only 5 fruits
            'names': ["apple", "banana", "orange", "grape", "strawberry"]
        },
        'model': {
            'architecture': "yolov8s",  # Use small model
            'pretrained': True
        },
        'training': {
            'epochs': 50,  # Fewer epochs for quick training
            'batch_size': 8,  # Smaller batch size
            'learning_rate': 0.005,  # Lower learning rate
            'momentum': 0.937,
            'weight_decay': 0.0005,
            'warmup_epochs': 3,
            'warmup_momentum': 0.8,
            'warmup_bias_lr': 0.1,
            'box': 7.5,
            'cls': 0.5,
            'dfl': 1.5,
        },
        'augmentation': {
            'hsv_h': 0.015,
            'hsv_s': 0.7,
            'hsv_v': 0.4,
            'degrees': 15.0,  # More rotation
            'translate': 0.1,
            'scale': 0.5,
            'shear': 0.0,
            'perspective': 0.0,
            'flipud': 0.0,
            'fliplr': 0.5,
            'mosaic': 1.0,
            'mixup': 0.1,  # Add mixup augmentation
            'copy_paste': 0.0
        },
        'validation': {
            'save_period': 5,  # Save more frequently
            'val_period': 1,
        },
        'output': {
            'project': "runs/detect",
            'name': "custom_fruit_detection",
            'save_weights': True,
            'save_period': 5
        }
    }
    
    # Save custom configuration
    config_path = "config/custom_config.yaml"
    os.makedirs(os.path.dirname(config_path), exist_ok=True)
    
    with open(config_path, 'w') as f:
        yaml.dump(custom_config, f, default_flow_style=False)
    
    print(f"Custom configuration saved to {config_path}")
    print("You can now use this configuration for training:")
    print(f"trainer = FruitDetectionTrainer('{config_path}')")

def example_visualization():
    """Example: Visualize dataset annotations"""
    print("=== Visualization Example ===")
    
    # Find some sample images and labels
    train_images = Path("dataset/images/train")
    train_labels = Path("dataset/labels/train")
    
    if not train_images.exists() or not train_labels.exists():
        print("Dataset not found! Please prepare dataset first.")
        return
    
    # Get first few images
    image_files = list(train_images.glob("*.jpg")) + list(train_images.glob("*.png"))
    
    if not image_files:
        print("No images found in dataset!")
        return
    
    # Load class names
    import yaml
    with open('dataset/data.yaml', 'r') as f:
        data_config = yaml.safe_load(f)
    
    class_names = data_config['names']
    
    # Visualize first few images
    for i, img_file in enumerate(image_files[:3]):  # Show first 3 images
        label_file = train_labels / f"{img_file.stem}.txt"
        
        if label_file.exists():
            print(f"Visualizing: {img_file.name}")
            visualize_annotations(str(img_file), str(label_file), class_names)
        else:
            print(f"No label found for {img_file.name}")

def main():
    """Main example function - demonstrates complete workflow"""
    print("YOLO Fruit Detection System - Example Usage")
    print("=" * 50)
    
    # Show available functions
    examples = {
        '1': ('Dataset Preparation', example_dataset_preparation),
        '2': ('Dataset Analysis', example_dataset_analysis), 
        '3': ('Visualization', example_visualization),
        '4': ('Custom Configuration', example_custom_configuration),
        '5': ('Model Training', example_training),
        '6': ('Model Inference', example_inference),
        '7': ('Download Info', download_sample_dataset),
        '0': ('Run All (Demo)', None)
    }
    
    print("\nAvailable Examples:")
    for key, (name, _) in examples.items():
        print(f"  {key}. {name}")
    
    choice = input("\nSelect example to run (0-7): ").strip()
    
    if choice == '0':
        # Run demo workflow
        print("\n=== Running Complete Demo Workflow ===")
        example_dataset_preparation()
        print("\n" + "="*50)
        example_custom_configuration()
        print("\n" + "="*50)
        download_sample_dataset()
        print("\nDemo completed! Add your dataset and continue with training.")
        
    elif choice in examples:
        name, func = examples[choice]
        if func:
            print(f"\n=== Running {name} ===")
            func()
        else:
            print("Invalid selection!")
    else:
        print("Invalid choice!")

if __name__ == "__main__":
    main()