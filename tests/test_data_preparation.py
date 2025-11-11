"""
Unit tests for data preparation module
"""
import unittest
import tempfile
import os
import shutil
from pathlib import Path
import yaml

from src.data_preparation import DatasetPreparator

class TestDatasetPreparator(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures"""
        self.temp_dir = tempfile.mkdtemp()
        
        # Create test config
        self.config_path = os.path.join(self.temp_dir, 'test_config.yaml')
        test_config = {
            'data': {
                'names': ['apple', 'banana', 'orange']
            }
        }
        
        with open(self.config_path, 'w') as f:
            yaml.dump(test_config, f)
        
        self.preparator = DatasetPreparator(self.config_path)
    
    def test_directory_creation(self):
        """Test dataset directory structure creation"""
        dataset_dir = os.path.join(self.temp_dir, 'test_dataset')
        self.preparator.create_directory_structure(dataset_dir)
        
        # Check if directories were created
        expected_dirs = [
            'images/train', 'images/val',
            'labels/train', 'labels/val',
            'raw_data'
        ]
        
        for dir_path in expected_dirs:
            full_path = os.path.join(dataset_dir, dir_path)
            self.assertTrue(os.path.exists(full_path), f"Directory {full_path} not created")
    
    def test_yaml_creation(self):
        """Test dataset YAML file creation"""
        yaml_path = os.path.join(self.temp_dir, 'test_data.yaml')
        self.preparator.create_dataset_yaml(yaml_path)
        
        self.assertTrue(os.path.exists(yaml_path))
        
        with open(yaml_path, 'r') as f:
            data = yaml.safe_load(f)
        
        self.assertIn('nc', data)
        self.assertIn('names', data)
        self.assertEqual(data['nc'], 3)
        self.assertEqual(len(data['names']), 3)
    
    def tearDown(self):
        """Clean up test fixtures"""
        shutil.rmtree(self.temp_dir)

if __name__ == '__main__':
    unittest.main()