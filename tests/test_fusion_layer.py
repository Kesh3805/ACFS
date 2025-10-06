"""
Unit tests for fusion layer
"""
import pytest
import numpy as np
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from backend.fusion.fusion_layer import FusionLayer


@pytest.fixture
def sample_predictions():
    """Sample predictions from multiple models"""
    return [
        {'ai_generated': 0.8, 'human_generated': 0.2},
        {'ai_generated': 0.7, 'human_generated': 0.3},
        {'ai_likelihood_score': 0.75}
    ]


def test_fusion_layer_initialization():
    """Test fusion layer initialization"""
    fusion = FusionLayer()
    assert fusion.method == 'calibrated_average'
    assert 'model_primary' in fusion.weights


def test_calibrated_average(sample_predictions):
    """Test calibrated average fusion"""
    fusion = FusionLayer(method='calibrated_average')
    result = fusion.fuse(sample_predictions)
    
    assert 'fused_score' in result
    assert 'classification' in result
    assert 'confidence' in result
    assert 0 <= result['fused_score'] <= 1
    assert 0 <= result['confidence'] <= 1


def test_weighted_average(sample_predictions):
    """Test weighted average fusion"""
    fusion = FusionLayer(method='weighted_average')
    result = fusion.fuse(sample_predictions)
    
    assert 'fused_score' in result
    assert 'classification' in result
    assert result['method'] == 'weighted_average'


def test_voting(sample_predictions):
    """Test voting fusion"""
    fusion = FusionLayer(method='voting')
    result = fusion.fuse(sample_predictions)
    
    assert 'fused_score' in result
    assert 'classification' in result
    assert 'votes' in result
    assert result['method'] == 'voting'


def test_empty_predictions():
    """Test handling of empty predictions"""
    fusion = FusionLayer()
    result = fusion.fuse([])
    
    assert result['fused_score'] == 0.5
    assert result['classification'] == 'Unknown'
    assert 'error' in result


def test_classification_labels(sample_predictions):
    """Test classification labels"""
    fusion = FusionLayer()
    result = fusion.fuse(sample_predictions)
    
    assert result['classification'] in ['AI-Generated', 'Human-Generated']


if __name__ == '__main__':
    pytest.main([__file__])
