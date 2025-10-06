"""
Text forensic analysis: Stylometry and perplexity
"""
import numpy as np
import torch
from transformers import GPT2LMHeadModel, GPT2TokenizerFast
from typing import Dict, List, Any
import re
from collections import Counter


class TextForensics:
    """Text forensic analysis tools"""
    
    def __init__(self, perplexity_model: str = "gpt2"):
        """
        Initialize text forensics
        
        Args:
            perplexity_model: Model to use for perplexity calculation
        """
        self.perplexity_model_name = perplexity_model
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # Load perplexity model
        try:
            self.tokenizer = GPT2TokenizerFast.from_pretrained(perplexity_model)
            self.model = GPT2LMHeadModel.from_pretrained(perplexity_model)
            self.model.to(self.device)
            self.model.eval()
        except Exception as e:
            print(f"Warning: Could not load perplexity model: {e}")
            self.tokenizer = None
            self.model = None
    
    def compute_perplexity(self, text: str) -> Dict[str, float]:
        """
        Compute perplexity of text
        
        Args:
            text: Input text
        
        Returns:
            Dictionary with perplexity metrics
        """
        if self.model is None or self.tokenizer is None:
            return {
                'perplexity': 0.0,
                'ai_likelihood_score': 0.5,
                'error': 'Model not loaded'
            }
        
        try:
            # Tokenize
            encodings = self.tokenizer(text, return_tensors='pt')
            input_ids = encodings.input_ids.to(self.device)
            
            # Calculate perplexity
            with torch.no_grad():
                outputs = self.model(input_ids, labels=input_ids)
                loss = outputs.loss
                perplexity = torch.exp(loss).item()
            
            # AI-generated text typically has lower perplexity
            # Human text: perplexity usually 50-500+
            # AI text: perplexity usually 10-100
            ai_score = self._perplexity_to_ai_score(perplexity)
            
            return {
                'perplexity': perplexity,
                'log_perplexity': np.log(perplexity),
                'ai_likelihood_score': ai_score
            }
            
        except Exception as e:
            print(f"Error computing perplexity: {e}")
            return {
                'perplexity': 0.0,
                'ai_likelihood_score': 0.5,
                'error': str(e)
            }
    
    def _perplexity_to_ai_score(self, perplexity: float) -> float:
        """
        Convert perplexity to AI likelihood score
        
        Args:
            perplexity: Perplexity value
        
        Returns:
            AI likelihood score [0, 1]
        """
        # Lower perplexity -> higher AI likelihood
        # Using sigmoid-like transformation
        if perplexity < 20:
            return 0.9
        elif perplexity < 50:
            return 0.7
        elif perplexity < 100:
            return 0.5
        elif perplexity < 200:
            return 0.3
        else:
            return 0.1
    
    def compute_stylometry(self, text: str) -> Dict[str, Any]:
        """
        Compute stylometric features
        
        Args:
            text: Input text
        
        Returns:
            Dictionary with stylometric features
        """
        try:
            # Basic text statistics
            words = re.findall(r'\b\w+\b', text.lower())
            sentences = re.split(r'[.!?]+', text)
            sentences = [s.strip() for s in sentences if s.strip()]
            
            if not words:
                return {
                    'error': 'No words found in text',
                    'ai_likelihood_score': 0.5
                }
            
            # Calculate features
            features = {
                'word_count': len(words),
                'sentence_count': len(sentences),
                'avg_word_length': np.mean([len(w) for w in words]),
                'avg_sentence_length': len(words) / max(len(sentences), 1),
                'lexical_diversity': len(set(words)) / len(words),
                'character_count': len(text),
                'avg_chars_per_word': len(text.replace(' ', '')) / len(words)
            }
            
            # Calculate AI likelihood based on stylometry
            ai_score = self._stylometry_to_ai_score(features)
            features['ai_likelihood_score'] = ai_score
            
            return features
            
        except Exception as e:
            print(f"Error computing stylometry: {e}")
            return {
                'error': str(e),
                'ai_likelihood_score': 0.5
            }
    
    def _stylometry_to_ai_score(self, features: Dict[str, float]) -> float:
        """
        Convert stylometric features to AI likelihood score
        
        Args:
            features: Stylometric features
        
        Returns:
            AI likelihood score [0, 1]
        """
        # AI-generated text tends to have:
        # - More consistent word length (4-6 chars)
        # - More consistent sentence length (15-25 words)
        # - Higher lexical diversity initially
        
        score = 0.5  # Base score
        
        # Check average word length
        if 4.5 <= features['avg_word_length'] <= 5.5:
            score += 0.1
        
        # Check sentence length consistency
        if 15 <= features['avg_sentence_length'] <= 25:
            score += 0.15
        
        # Check lexical diversity
        if features['lexical_diversity'] > 0.7:
            score += 0.15
        elif features['lexical_diversity'] < 0.4:
            score -= 0.1
        
        return float(np.clip(score, 0.0, 1.0))
    
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """
        Perform complete forensic analysis on text
        
        Args:
            text: Input text
        
        Returns:
            Complete forensic analysis results
        """
        perplexity_results = self.compute_perplexity(text)
        stylometry_results = self.compute_stylometry(text)
        
        # Combine scores
        combined_score = (
            0.6 * perplexity_results.get('ai_likelihood_score', 0.5) +
            0.4 * stylometry_results.get('ai_likelihood_score', 0.5)
        )
        
        return {
            'perplexity_analysis': perplexity_results,
            'stylometry_analysis': stylometry_results,
            'combined_forensic_score': combined_score
        }
