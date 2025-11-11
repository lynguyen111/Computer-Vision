# Makefile for YOLO Fruit Detection System

.PHONY: install setup train evaluate test clean help

# Default target
help:
	@echo "Available commands:"
	@echo "  install     - Install dependencies"
	@echo "  setup       - Set up project structure"
	@echo "  train       - Train the model"
	@echo "  evaluate    - Evaluate trained model"
	@echo "  test        - Run unit tests"
	@echo "  clean       - Clean generated files"
	@echo "  help        - Show this help message"

# Install dependencies
install:
	python -m pip install -r requirements.txt

# Set up project structure
setup:
	python src/data_preparation.py
	python scripts/download_sample_data.py

# Train model
train:
	python src/train.py

# Evaluate model
evaluate:
	python scripts/evaluate_model.py --model runs/detect/fruit_detection/weights/best.pt

# Run tests
test:
	python -m pytest tests/ -v

# Clean generated files
clean:
	rm -rf runs/
	rm -rf results/
	rm -rf __pycache__/
	rm -rf src/__pycache__/
	rm -rf tests/__pycache__/
	rm -rf *.pyc
	rm -rf .pytest_cache/

# Quick start - complete workflow
quickstart: install setup
	@echo "Project setup complete!"
	@echo "Next steps:"
	@echo "1. Add your dataset to dataset/ directory"
	@echo "2. Run 'make train' to train the model"
	@echo "3. Run 'make evaluate' to evaluate results"