"""
Unit tests for image detection models
"""
import pytest
import torch
import numpy as np
from PIL import Image
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from backend.models.image_models import ViTDetector, DeiTDetector, get_image_detector
from config.settings import config


@pytest.fixture
def dummy_image():
    """Create a dummy image for testing"""
    return Image.new('RGB', (224, 224), color='red')


@pytest.fixture
def dummy_tensor():
    """Create a dummy tensor for testing"""
    return torch.randn(1, 3, 224, 224)


def test_vit_detector_initialization():
    """Test ViT detector initialization"""
    config_data = {
        'name': 'google/vit-base-patch16-224',
        'num_labels': 2,
        'checkpoint_path': None
    }
    
    detector = ViTDetector(
        model_name=config_data['name'],
        num_labels=config_data['num_labels']
    )
    
    assert detector.model_name == 'google/vit-base-patch16-224'
    assert detector.num_labels == 2


def test_deit_detector_initialization():
    """Test DeiT detector initialization"""
    config_data = {
        'name': 'facebook/deit-small-patch16-224',
        'num_labels': 2,
        'checkpoint_path': None
    }
    
    detector = DeiTDetector(
        model_name=config_data['name'],
        num_labels=config_data['num_labels']
    )
    
    assert detector.model_name == 'facebook/deit-small-patch16-224'
    assert detector.num_labels == 2


def test_get_image_detector():
    """Test factory function"""
    config_data = {
        'name': 'google/vit-base-patch16-224',
        'num_labels': 2
    }
    
    detector = get_image_detector('vit', config_data)
    assert isinstance(detector, ViTDetector)
    
    config_data['name'] = 'facebook/deit-small-patch16-224'
    detector = get_image_detector('deit', config_data)
    assert isinstance(detector, DeiTDetector)


def test_invalid_model_type():
    """Test invalid model type raises error"""
    with pytest.raises(ValueError):
        get_image_detector('invalid', {})


if __name__ == '__main__':
    pytest.main([__file__])
