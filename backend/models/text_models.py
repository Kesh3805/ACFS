"""
Text detection models: RoBERTa and DeBERTa
"""
import torch
import torch.nn as nn
from transformers import (
    RobertaForSequenceClassification,
    DebertaForSequenceClassification,
    AutoTokenizer
)
from typing import Dict, List


class TextDetectionModel:
    """Base class for text detection models"""
    
    def __init__(self, model_name: str, num_labels: int = 2, checkpoint_path: str = None):
        """
        Initialize text detection model
        
        Args:
            model_name: HuggingFace model name
            num_labels: Number of output labels (2 for binary classification)
            checkpoint_path: Path to fine-tuned checkpoint
        """
        self.model_name = model_name
        self.num_labels = num_labels
        self.checkpoint_path = checkpoint_path
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = None
        self.tokenizer = None
        
    def load_model(self):
        """Load model (to be implemented by subclasses)"""
        raise NotImplementedError
    
    def predict(self, text: str) -> Dict[str, float]:
        """
        Make prediction on input text
        
        Args:
            text: Input text to analyze
        
        Returns:
            Dictionary with prediction scores
        """
        raise NotImplementedError


class RoBERTaDetector(TextDetectionModel):
    """RoBERTa for AI-generated text detection"""
    
    def load_model(self):
        """Load RoBERTa model"""
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = RobertaForSequenceClassification.from_pretrained(
                self.model_name,
                num_labels=self.num_labels
            )
            
            # Load fine-tuned weights if available (optional)
            if self.checkpoint_path:
                try:
                    import os
                    if os.path.exists(self.checkpoint_path):
                        checkpoint = torch.load(self.checkpoint_path, map_location=self.device)
                        self.model.load_state_dict(checkpoint['model_state_dict'])
                        print(f"✅ Loaded fine-tuned RoBERTa weights from {self.checkpoint_path}")
                    else:
                        print(f"⚠️ Fine-tuned weights not found at {self.checkpoint_path}")
                        print(f"   Using pre-trained RoBERTa (may have lower accuracy)")
                except Exception as e:
                    print(f"⚠️ Could not load fine-tuned weights: {e}")
                    print(f"   Using pre-trained RoBERTa")
            
            self.model.to(self.device)
            self.model.eval()
            print(f"✅ RoBERTa model loaded successfully")
            
        except Exception as e:
            print(f"❌ Error loading RoBERTa model: {e}")
            raise
    
    def predict(self, text: str, max_length: int = 512) -> Dict[str, float]:
        """
        Predict if text is AI-generated
        
        Args:
            text: Input text
            max_length: Maximum token length
        
        Returns:
            Dictionary with class probabilities
        """
        with torch.no_grad():
            # Tokenize input
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                max_length=max_length,
                padding="max_length",
                truncation=True
            )
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Get predictions
            outputs = self.model(**inputs)
            logits = outputs.logits
            probs = torch.softmax(logits, dim=-1)
            
            return {
                "human_written": probs[0][0].item(),
                "ai_generated": probs[0][1].item(),
                "logits": logits[0].cpu().numpy().tolist(),
                "tokens": self.tokenizer.convert_ids_to_tokens(inputs['input_ids'][0])
            }


class DeBERTaDetector(TextDetectionModel):
    """DeBERTa for AI-generated text detection"""
    
    def load_model(self):
        """Load DeBERTa model"""
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = DebertaForSequenceClassification.from_pretrained(
                self.model_name,
                num_labels=self.num_labels
            )
            
            # Load fine-tuned weights if available (optional)
            if self.checkpoint_path:
                try:
                    import os
                    if os.path.exists(self.checkpoint_path):
                        checkpoint = torch.load(self.checkpoint_path, map_location=self.device)
                        self.model.load_state_dict(checkpoint['model_state_dict'])
                        print(f"✅ Loaded fine-tuned DeBERTa weights from {self.checkpoint_path}")
                    else:
                        print(f"⚠️ Fine-tuned weights not found at {self.checkpoint_path}")
                        print(f"   Using pre-trained DeBERTa (may have lower accuracy)")
                except Exception as e:
                    print(f"⚠️ Could not load fine-tuned weights: {e}")
                    print(f"   Using pre-trained DeBERTa")
            
            self.model.to(self.device)
            self.model.eval()
            print(f"✅ DeBERTa model loaded successfully")
            
        except Exception as e:
            print(f"❌ Error loading DeBERTa model: {e}")
            raise
    
    def predict(self, text: str, max_length: int = 512) -> Dict[str, float]:
        """
        Predict if text is AI-generated
        
        Args:
            text: Input text
            max_length: Maximum token length
        
        Returns:
            Dictionary with class probabilities
        """
        with torch.no_grad():
            # Tokenize input
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                max_length=max_length,
                padding="max_length",
                truncation=True
            )
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # Get predictions
            outputs = self.model(**inputs)
            logits = outputs.logits
            probs = torch.softmax(logits, dim=-1)
            
            return {
                "human_written": probs[0][0].item(),
                "ai_generated": probs[0][1].item(),
                "logits": logits[0].cpu().numpy().tolist(),
                "tokens": self.tokenizer.convert_ids_to_tokens(inputs['input_ids'][0])
            }


def get_text_detector(model_type: str, model_config: Dict) -> TextDetectionModel:
    """
    Factory function to get text detector
    
    Args:
        model_type: Type of model ('roberta' or 'deberta')
        model_config: Model configuration dictionary
    
    Returns:
        TextDetectionModel instance
    """
    if model_type.lower() == "roberta":
        detector = RoBERTaDetector(
            model_name=model_config['name'],
            num_labels=model_config['num_labels'],
            checkpoint_path=model_config.get('checkpoint_path')
        )
    elif model_type.lower() == "deberta":
        detector = DeBERTaDetector(
            model_name=model_config['name'],
            num_labels=model_config['num_labels'],
            checkpoint_path=model_config.get('checkpoint_path')
        )
    else:
        raise ValueError(f"Unknown model type: {model_type}")
    
    detector.load_model()
    return detector
