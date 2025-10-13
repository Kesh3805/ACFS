"""
Robustness Evaluator
Evaluates model robustness across different attacks and conditions
"""
import numpy as np
from typing import Dict, List, Tuple, Callable
from dataclasses import dataclass
import json
from pathlib import Path


@dataclass
class RobustnessMetrics:
    """Container for robustness evaluation metrics"""
    attack_name: str
    original_prediction: str
    attacked_prediction: str
    original_confidence: float
    attacked_confidence: float
    prediction_changed: bool
    confidence_drop: float
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            'attack_name': self.attack_name,
            'original_prediction': self.original_prediction,
            'attacked_prediction': self.attacked_prediction,
            'original_confidence': float(self.original_confidence),
            'attacked_confidence': float(self.attacked_confidence),
            'prediction_changed': self.prediction_changed,
            'confidence_drop': float(self.confidence_drop)
        }


class RobustnessEvaluator:
    """
    Evaluates detection robustness across multiple conditions
    
    Metrics:
    - Prediction consistency under attacks
    - Confidence degradation
    - Cross-generator generalization
    - Faithfulness of explanations
    """
    
    def __init__(self):
        """Initialize robustness evaluator"""
        self.results = []
    
    def evaluate_single_attack(
        self,
        original_result: Dict,
        attacked_result: Dict,
        attack_name: str
    ) -> RobustnessMetrics:
        """
        Evaluate a single attack
        
        Args:
            original_result: Prediction on original input
            attacked_result: Prediction on attacked input
            attack_name: Name of the attack
            
        Returns:
            RobustnessMetrics object
        """
        orig_pred = original_result.get('label', 'unknown')
        attack_pred = attacked_result.get('label', 'unknown')
        orig_conf = original_result.get('confidence', 0.0)
        attack_conf = attacked_result.get('confidence', 0.0)
        
        metrics = RobustnessMetrics(
            attack_name=attack_name,
            original_prediction=orig_pred,
            attacked_prediction=attack_pred,
            original_confidence=orig_conf,
            attacked_confidence=attack_conf,
            prediction_changed=(orig_pred != attack_pred),
            confidence_drop=orig_conf - attack_conf
        )
        
        self.results.append(metrics)
        return metrics
    
    def evaluate_attack_suite(
        self,
        predictor: Callable,
        attacks: Dict
    ) -> Dict[str, RobustnessMetrics]:
        """
        Evaluate multiple attacks
        
        Args:
            predictor: Function that takes input and returns prediction dict
            attacks: Dictionary of attack_name: attacked_input
            
        Returns:
            Dictionary of attack_name: RobustnessMetrics
        """
        # Get original prediction
        original_input = attacks.get('original')
        if original_input is None:
            raise ValueError("'original' must be in attacks dictionary")
        
        original_result = predictor(original_input)
        
        # Evaluate each attack
        results = {}
        for attack_name, attacked_input in attacks.items():
            if attack_name == 'original':
                continue
            
            attacked_result = predictor(attacked_input)
            metrics = self.evaluate_single_attack(
                original_result,
                attacked_result,
                attack_name
            )
            results[attack_name] = metrics
        
        return results
    
    def calculate_robustness_score(
        self,
        results: Dict[str, RobustnessMetrics]
    ) -> float:
        """
        Calculate overall robustness score (0-100)
        
        Args:
            results: Dictionary of RobustnessMetrics
            
        Returns:
            Robustness score (higher is better)
        """
        if not results:
            return 0.0
        
        # Count predictions that stayed the same
        consistent = sum(1 for m in results.values() if not m.prediction_changed)
        
        # Calculate average confidence retention
        avg_confidence_retention = np.mean([
            max(0, 1 - m.confidence_drop / 100)
            for m in results.values()
        ])
        
        # Combined score
        consistency_score = (consistent / len(results)) * 50
        confidence_score = avg_confidence_retention * 50
        
        return consistency_score + confidence_score
    
    def generate_robustness_report(
        self,
        results: Dict[str, RobustnessMetrics]
    ) -> Dict:
        """
        Generate comprehensive robustness report
        
        Args:
            results: Dictionary of RobustnessMetrics
            
        Returns:
            Report dictionary
        """
        if not results:
            return {'error': 'No results to report'}
        
        # Calculate statistics
        prediction_changes = sum(1 for m in results.values() if m.prediction_changed)
        avg_confidence_drop = np.mean([m.confidence_drop for m in results.values()])
        max_confidence_drop = max(m.confidence_drop for m in results.values())
        
        # Find most effective attack
        most_effective = max(
            results.items(),
            key=lambda x: x[1].confidence_drop
        )
        
        report = {
            'overall_robustness_score': self.calculate_robustness_score(results),
            'total_attacks': len(results),
            'prediction_changes': prediction_changes,
            'prediction_consistency_rate': (1 - prediction_changes / len(results)) * 100,
            'average_confidence_drop': float(avg_confidence_drop),
            'max_confidence_drop': float(max_confidence_drop),
            'most_effective_attack': {
                'name': most_effective[0],
                'confidence_drop': float(most_effective[1].confidence_drop)
            },
            'detailed_results': {
                name: metrics.to_dict()
                for name, metrics in results.items()
            }
        }
        
        return report
    
    def evaluate_cross_generator_performance(
        self,
        predictor: Callable,
        samples_by_generator: Dict[str, List]
    ) -> Dict:
        """
        Evaluate performance across different AI generators
        
        Args:
            predictor: Prediction function
            samples_by_generator: Dict of generator_name: [samples]
            
        Returns:
            Cross-generator performance report
        """
        results = {}
        
        for generator, samples in samples_by_generator.items():
            predictions = [predictor(sample) for sample in samples]
            
            # Calculate metrics
            ai_predictions = sum(
                1 for p in predictions
                if p.get('label') == 'ai_generated'
            )
            
            avg_confidence = np.mean([
                p.get('confidence', 0) for p in predictions
            ])
            
            results[generator] = {
                'total_samples': len(samples),
                'detected_as_ai': ai_predictions,
                'detection_rate': ai_predictions / len(samples) * 100,
                'average_confidence': float(avg_confidence)
            }
        
        # Calculate generalization score
        detection_rates = [r['detection_rate'] for r in results.values()]
        generalization_score = (
            np.mean(detection_rates) -
            np.std(detection_rates)  # Penalize high variance
        )
        
        return {
            'by_generator': results,
            'generalization_score': float(generalization_score),
            'detection_rate_std': float(np.std(detection_rates))
        }
    
    def save_report(self, report: Dict, output_path: str):
        """
        Save robustness report to file
        
        Args:
            report: Report dictionary
            output_path: Path to save JSON report
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
    
    def compare_models(
        self,
        model_predictors: Dict[str, Callable],
        attacks: Dict
    ) -> Dict:
        """
        Compare robustness of multiple models
        
        Args:
            model_predictors: Dict of model_name: predictor_function
            attacks: Dictionary of attacks
            
        Returns:
            Comparison report
        """
        comparison = {}
        
        for model_name, predictor in model_predictors.items():
            results = self.evaluate_attack_suite(predictor, attacks)
            comparison[model_name] = {
                'robustness_score': self.calculate_robustness_score(results),
                'report': self.generate_robustness_report(results)
            }
        
        # Rank models
        ranked = sorted(
            comparison.items(),
            key=lambda x: x[1]['robustness_score'],
            reverse=True
        )
        
        return {
            'models': comparison,
            'ranking': [
                {
                    'model': name,
                    'score': data['robustness_score']
                }
                for name, data in ranked
            ]
        }
