"""
YOLO Fruit Detection Training Script
"""
import os
import yaml
import torch
from ultralytics import YOLO
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

class FruitDetectionTrainer:
    def __init__(self, config_path="config/train_config.yaml"):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        # Set device
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        print(f"Using device: {self.device}")
        
        # Resolve important paths
        self.repo_root = Path(__file__).resolve().parent.parent
        self.dataset_yaml = self.repo_root / 'dataset' / 'data.yaml'

        # Create output directory
        self.output_dir = Path(self.config['output']['nhandien_fruit']) / self.config['output']['name']
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def initialize_model(self):
        """Initialize YOLO model"""
        model_name = self.config['model']['architecture']
        
        if self.config['model']['pretrained']:
            print(f"Loading pretrained {model_name} model...")
            self.model = YOLO(f"{model_name}.pt")
        else:
            print(f"Creating {model_name} model from scratch...")
            self.model = YOLO(f"{model_name}.yaml")
        
        return self.model
    
    def train(self):
        """Train the YOLO model"""
        if not hasattr(self, 'model'):
            self.initialize_model()
        
        # Training parameters
        train_params = {
            'data': str(self.dataset_yaml),
            'epochs': self.config['training']['epochs'],
            'batch': self.config['training']['batch_size'],
            'lr0': self.config['training']['learning_rate'],
            'momentum': self.config['training']['momentum'],
            'weight_decay': self.config['training']['weight_decay'],
            'warmup_epochs': self.config['training']['warmup_epochs'],
            'warmup_momentum': self.config['training']['warmup_momentum'],
            'warmup_bias_lr': self.config['training']['warmup_bias_lr'],
            'box': self.config['training']['box'],
            'cls': self.config['training']['cls'],
            'dfl': self.config['training']['dfl'],
            'project': self.config['output']['project'],
            'name': self.config['output']['name'],
            'save_period': self.config['output']['save_period'],
            'val': True,
            'plots': True,
            'verbose': True,
            'device': self.device
        }
        
        # Add augmentation parameters
        aug_params = {
            'hsv_h': self.config['augmentation']['hsv_h'],
            'hsv_s': self.config['augmentation']['hsv_s'],
            'hsv_v': self.config['augmentation']['hsv_v'],
            'degrees': self.config['augmentation']['degrees'],
            'translate': self.config['augmentation']['translate'],
            'scale': self.config['augmentation']['scale'],
            'shear': self.config['augmentation']['shear'],
            'perspective': self.config['augmentation']['perspective'],
            'flipud': self.config['augmentation']['flipud'],
            'fliplr': self.config['augmentation']['fliplr'],
            'mosaic': self.config['augmentation']['mosaic'],
            'mixup': self.config['augmentation']['mixup'],
            'copy_paste': self.config['augmentation']['copy_paste']
        }
        
        train_params.update(aug_params)
        
        print("Starting training...")
        print(f"Training parameters: {train_params}")
        
        # Start training
        results = self.model.train(**train_params)
        
        print("Training completed!")
        return results
    
    def evaluate(self, model_path=None):
        """Evaluate the trained model"""
        if model_path:
            self.model = YOLO(model_path)
        elif not hasattr(self, 'model'):
            # Load best model from training
            best_model_path = self.output_dir / 'weights' / 'best.pt'
            if best_model_path.exists():
                self.model = YOLO(str(best_model_path))
            else:
                raise ValueError("No model found for evaluation")
        
        # Run validation
        print("Running model evaluation...")
        results = self.model.val(data=str(self.dataset_yaml))
        
        # Print metrics
        print(f"\nEvaluation Results:")
        print(f"mAP50: {results.box.map50:.4f}")
        print(f"mAP50-95: {results.box.map:.4f}")
        print(f"Precision: {results.box.mp:.4f}")
        print(f"Recall: {results.box.mr:.4f}")
        
        return results
    
    def export_model(self, format='onnx', model_path=None):
        """Export trained model to different formats"""
        if model_path:
            model = YOLO(model_path)
        elif hasattr(self, 'model'):
            model = self.model
        else:
            # Load best model
            best_model_path = self.output_dir / 'weights' / 'best.pt'
            if best_model_path.exists():
                model = YOLO(str(best_model_path))
            else:
                raise ValueError("No model found for export")
        
        print(f"Exporting model to {format} format...")
        export_path = model.export(format=format)
        print(f"Model exported to: {export_path}")
        
        return export_path
    
    def visualize_training_results(self, results_dir=None):
        """Visualize training results"""
        if results_dir is None:
            results_dir = self.output_dir
        else:
            results_dir = Path(results_dir)
        
        # Load results
        results_csv = results_dir / 'results.csv'
        if not results_csv.exists():
            print(f"Results file not found at {results_csv}")
            return
        
        import pandas as pd
        df = pd.read_csv(results_csv)
        
        # Create plots
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Loss plots
        axes[0, 0].plot(df['epoch'], df['train/box_loss'], label='Box Loss')
        axes[0, 0].plot(df['epoch'], df['train/cls_loss'], label='Class Loss')
        axes[0, 0].plot(df['epoch'], df['train/dfl_loss'], label='DFL Loss')
        axes[0, 0].set_title('Training Loss')
        axes[0, 0].set_xlabel('Epoch')
        axes[0, 0].set_ylabel('Loss')
        axes[0, 0].legend()
        axes[0, 0].grid(True)
        
        # Validation metrics
        axes[0, 1].plot(df['epoch'], df['val/box_loss'], label='Val Box Loss')
        axes[0, 1].plot(df['epoch'], df['val/cls_loss'], label='Val Class Loss')
        axes[0, 1].plot(df['epoch'], df['val/dfl_loss'], label='Val DFL Loss')
        axes[0, 1].set_title('Validation Loss')
        axes[0, 1].set_xlabel('Epoch')
        axes[0, 1].set_ylabel('Loss')
        axes[0, 1].legend()
        axes[0, 1].grid(True)
        
        # mAP plots
        axes[1, 0].plot(df['epoch'], df['metrics/mAP50(B)'], label='mAP50')
        axes[1, 0].plot(df['epoch'], df['metrics/mAP50-95(B)'], label='mAP50-95')
        axes[1, 0].set_title('mAP Metrics')
        axes[1, 0].set_xlabel('Epoch')
        axes[1, 0].set_ylabel('mAP')
        axes[1, 0].legend()
        axes[1, 0].grid(True)
        
        # Precision/Recall
        axes[1, 1].plot(df['epoch'], df['metrics/precision(B)'], label='Precision')
        axes[1, 1].plot(df['epoch'], df['metrics/recall(B)'], label='Recall')
        axes[1, 1].set_title('Precision & Recall')
        axes[1, 1].set_xlabel('Epoch')
        axes[1, 1].set_ylabel('Score')
        axes[1, 1].legend()
        axes[1, 1].grid(True)
        
        plt.tight_layout()
        
        # Save plot
        plot_path = results_dir / 'training_results.png'
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        print(f"Training results visualization saved to {plot_path}")
        
        plt.show()

def main():
    """Main training function"""
    print("=== YOLO Fruit Detection Training ===")
    print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Initialize trainer
    trainer = FruitDetectionTrainer()
    
    # Check if dataset exists
    dataset_yaml = Path(__file__).resolve().parent.parent / 'dataset' / 'data.yaml'
    if not dataset_yaml.exists():
        print("Error: Dataset not found!")
        print("Please run data_preparation.py first to prepare your dataset.")
        return
    
    try:
        # Train model
        trainer.train()
        
        # Evaluate model
        trainer.evaluate()
        
        # Export model
        trainer.export_model(format='onnx')
        trainer.export_model(format='torchscript')
        
        # Visualize results
        trainer.visualize_training_results()
        
        print("\n=== Training Completed Successfully! ===")
        print(f"End time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Model saved in: {trainer.output_dir}")
        
    except Exception as e:
        print(f"Training failed with error: {e}")
        raise

if __name__ == "__main__":
    main()
