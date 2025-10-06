"""
Unit tests for text detection models
"""
import pytest
import torch
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from backend.models.text_models import RoBERTaDetector, DeBERTaDetector, get_text_detector


@pytest.fixture
def sample_text():
    """Sample text for testing"""
    return "This is a sample text for testing the AI detection model."


def test_roberta_detector_initialization():
    """Test RoBERTa detector initialization"""
    config_data = {
        'name': 'roberta-base',
        'num_labels': 2,
        'checkpoint_path': None
    }
    
    detector = RoBERTaDetector(
        model_name=config_data['name'],
        num_labels=config_data['num_labels']
    )
    
    assert detector.model_name == 'roberta-base'
    assert detector.num_labels == 2


def test_deberta_detector_initialization():
    """Test DeBERTa detector initialization"""
    config_data = {
        'name': 'microsoft/deberta-base',
        'num_labels': 2,
        'checkpoint_path': None
    }
    
    detector = DeBERTaDetector(
        model_name=config_data['name'],
        num_labels=config_data['num_labels']
    )
    
    assert detector.model_name == 'microsoft/deberta-base'
    assert detector.num_labels == 2


def test_get_text_detector():
    """Test factory function"""
    config_data = {
        'name': 'roberta-base',
        'num_labels': 2
    }
    
    detector = get_text_detector('roberta', config_data)
    assert isinstance(detector, RoBERTaDetector)
    
    config_data['name'] = 'microsoft/deberta-base'
    detector = get_text_detector('deberta', config_data)
    assert isinstance(detector, DeBERTaDetector)


def test_invalid_model_type():
    """Test invalid model type raises error"""
    with pytest.raises(ValueError):
        get_text_detector('invalid', {})


if __name__ == '__main__':
    pytest.main([__file__])
