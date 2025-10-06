"""
Fusion layer for combining multiple detection signals
"""
import numpy as np
from typing import Dict, List, Any
from scipy.special import softmax


class FusionLayer:
    """Combines outputs from multiple models and forensic checks"""
    
    def __init__(
        self,
        method: str = "calibrated_average",
        weights: Dict[str, float] = None
    ):
        """
        Initialize fusion layer
        
        Args:
            method: Fusion method ('calibrated_average', 'weighted_average', 'voting')
            weights: Weights for different components
        """
        self.method = method
        self.weights = weights or {
            'model_primary': 0.4,
            'model_secondary': 0.3,
            'forensic_checks': 0.3
        }
        
        # Normalize weights
        total = sum(self.weights.values())
        self.weights = {k: v/total for k, v in self.weights.items()}
    
    def calibrated_average(
        self,
        predictions: List[Dict[str, float]]
    ) -> Dict[str, Any]:
        """
        Calibrated probability averaging
        
        Args:
            predictions: List of prediction dictionaries with 'ai_generated' scores
        
        Returns:
            Fused prediction with confidence
        """
        # Extract AI-generated probabilities
        scores = []
        weights = []
        
        for i, pred in enumerate(predictions):
            score = pred.get('ai_generated', pred.get('ai_likelihood_score', 0.5))
            scores.append(score)
            
            # Assign weights based on position
            if i == 0:
                weights.append(self.weights.get('model_primary', 0.4))
            elif i == 1:
                weights.append(self.weights.get('model_secondary', 0.3))
            else:
                weights.append(self.weights.get('forensic_checks', 0.3) / max(len(predictions) - 2, 1))
        
        # Normalize weights
        weights = np.array(weights)
        weights = weights / weights.sum()
        
        # Compute weighted average
        scores = np.array(scores)
        fused_score = np.sum(scores * weights)
        
        # Compute confidence based on agreement
        variance = np.var(scores)
        confidence = 1.0 - min(variance * 2, 0.5)  # Lower variance = higher confidence
        
        # Determine classification
        classification = "AI-Generated" if fused_score > 0.5 else "Human-Generated"
        
        return {
            'fused_score': float(fused_score),
            'classification': classification,
            'confidence': float(confidence),
            'individual_scores': scores.tolist(),
            'weights_used': weights.tolist(),
            'method': 'calibrated_average'
        }
    
    def weighted_average(
        self,
        predictions: List[Dict[str, float]]
    ) -> Dict[str, Any]:
        """
        Simple weighted average
        
        Args:
            predictions: List of prediction dictionaries
        
        Returns:
            Fused prediction
        """
        scores = []
        for pred in predictions:
            score = pred.get('ai_generated', pred.get('ai_likelihood_score', 0.5))
            scores.append(score)
        
        fused_score = np.mean(scores)
        classification = "AI-Generated" if fused_score > 0.5 else "Human-Generated"
        
        return {
            'fused_score': float(fused_score),
            'classification': classification,
            'confidence': 0.5,
            'individual_scores': scores,
            'method': 'weighted_average'
        }
    
    def voting(
        self,
        predictions: List[Dict[str, float]]
    ) -> Dict[str, Any]:
        """
        Majority voting fusion
        
        Args:
            predictions: List of prediction dictionaries
        
        Returns:
            Fused prediction
        """
        votes = []
        for pred in predictions:
            score = pred.get('ai_generated', pred.get('ai_likelihood_score', 0.5))
            votes.append(1 if score > 0.5 else 0)
        
        ai_votes = sum(votes)
        total_votes = len(votes)
        
        classification = "AI-Generated" if ai_votes > total_votes / 2 else "Human-Generated"
        confidence = abs(ai_votes - total_votes / 2) / (total_votes / 2)
        
        return {
            'fused_score': ai_votes / total_votes,
            'classification': classification,
            'confidence': float(confidence),
            'votes': {'ai_generated': ai_votes, 'human_generated': total_votes - ai_votes},
            'method': 'voting'
        }
    
    def fuse(
        self,
        predictions: List[Dict[str, float]]
    ) -> Dict[str, Any]:
        """
        Fuse predictions using configured method
        
        Args:
            predictions: List of prediction dictionaries
        
        Returns:
            Fused prediction
        """
        if not predictions:
            return {
                'fused_score': 0.5,
                'classification': 'Unknown',
                'confidence': 0.0,
                'error': 'No predictions to fuse'
            }
        
        if self.method == 'calibrated_average':
            return self.calibrated_average(predictions)
        elif self.method == 'weighted_average':
            return self.weighted_average(predictions)
        elif self.method == 'voting':
            return self.voting(predictions)
        else:
            raise ValueError(f"Unknown fusion method: {self.method}")
