"""
Image detection models: ViT and DeiT
"""
import torch
import torch.nn as nn
from transformers import ViTForImageClassification, AutoModelForImageClassification
from typing import Dict, Tuple
import timm


class ImageDetectionModel:
    """Base class for image detection models"""
    
    def __init__(self, model_name: str, num_labels: int = 2, checkpoint_path: str = None):
        """
        Initialize image detection model
        
        Args:
            model_name: HuggingFace model name or timm model name
            num_labels: Number of output labels (2 for binary classification)
            checkpoint_path: Path to fine-tuned checkpoint
        """
        self.model_name = model_name
        self.num_labels = num_labels
        self.checkpoint_path = checkpoint_path
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        
    def load_model(self):
        """Load model (to be implemented by subclasses)"""
        raise NotImplementedError
    
    def predict(self, inputs: torch.Tensor) -> Dict[str, float]:
        """
        Make prediction on input
        
        Args:
            inputs: Preprocessed image tensor
        
        Returns:
            Dictionary with prediction scores
        """
        raise NotImplementedError


class ViTDetector(ImageDetectionModel):
    """Vision Transformer for AI-generated image detection"""
    
    def load_model(self):
        """Load ViT model"""
        try:
            self.model = ViTForImageClassification.from_pretrained(
                self.model_name,
                num_labels=self.num_labels,
                ignore_mismatched_sizes=True
            )
            
            # Load fine-tuned weights if available
            if self.checkpoint_path:
                checkpoint = torch.load(self.checkpoint_path, map_location=self.device)
                self.model.load_state_dict(checkpoint['model_state_dict'])
            
            self.model.to(self.device)
            self.model.eval()
            
        except Exception as e:
            print(f"Error loading ViT model: {e}")
            raise
    
    def predict(self, inputs: torch.Tensor) -> Dict[str, float]:
        """
        Predict if image is AI-generated
        
        Args:
            inputs: Preprocessed image tensor [batch, channels, height, width]
        
        Returns:
            Dictionary with class probabilities
        """
        with torch.no_grad():
            inputs = inputs.to(self.device)
            outputs = self.model(pixel_values=inputs)
            logits = outputs.logits
            probs = torch.softmax(logits, dim=-1)
            
            return {
                "human_generated": probs[0][0].item(),
                "ai_generated": probs[0][1].item(),
                "logits": logits[0].cpu().numpy().tolist()
            }


class DeiTDetector(ImageDetectionModel):
    """Data-efficient Image Transformer for AI-generated image detection"""
    
    def load_model(self):
        """Load DeiT model"""
        try:
            self.model = AutoModelForImageClassification.from_pretrained(
                self.model_name,
                num_labels=self.num_labels,
                ignore_mismatched_sizes=True
            )
            
            # Load fine-tuned weights if available
            if self.checkpoint_path:
                checkpoint = torch.load(self.checkpoint_path, map_location=self.device)
                self.model.load_state_dict(checkpoint['model_state_dict'])
            
            self.model.to(self.device)
            self.model.eval()
            
        except Exception as e:
            print(f"Error loading DeiT model: {e}")
            raise
    
    def predict(self, inputs: torch.Tensor) -> Dict[str, float]:
        """
        Predict if image is AI-generated
        
        Args:
            inputs: Preprocessed image tensor [batch, channels, height, width]
        
        Returns:
            Dictionary with class probabilities
        """
        with torch.no_grad():
            inputs = inputs.to(self.device)
            outputs = self.model(pixel_values=inputs)
            logits = outputs.logits
            probs = torch.softmax(logits, dim=-1)
            
            return {
                "human_generated": probs[0][0].item(),
                "ai_generated": probs[0][1].item(),
                "logits": logits[0].cpu().numpy().tolist()
            }


def get_image_detector(model_type: str, model_config: Dict) -> ImageDetectionModel:
    """
    Factory function to get image detector
    
    Args:
        model_type: Type of model ('vit' or 'deit')
        model_config: Model configuration dictionary
    
    Returns:
        ImageDetectionModel instance
    """
    if model_type.lower() == "vit":
        detector = ViTDetector(
            model_name=model_config['name'],
            num_labels=model_config['num_labels'],
            checkpoint_path=model_config.get('checkpoint_path')
        )
    elif model_type.lower() == "deit":
        detector = DeiTDetector(
            model_name=model_config['name'],
            num_labels=model_config['num_labels'],
            checkpoint_path=model_config.get('checkpoint_path')
        )
    else:
        raise ValueError(f"Unknown model type: {model_type}")
    
    detector.load_model()
    return detector
