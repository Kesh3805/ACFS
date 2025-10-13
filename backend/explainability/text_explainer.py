"""
Text explainability: Integrated Gradients and SHAP
"""
import torch
import numpy as np
from captum.attr import IntegratedGradients, LayerIntegratedGradients
from typing import Dict, List, Tuple, Optional
import shap


class TextExplainer:
    """Explainability tools for text detection models"""
    
    def __init__(self, model=None, tokenizer=None):
        """
        Initialize text explainer
        
        Args:
            model: PyTorch model (optional - can be set later)
            tokenizer: HuggingFace tokenizer (optional - can be set later)
        """
        self.model = model
        self.tokenizer = tokenizer
        self.device = None
        
        if model is not None:
            self.device = next(model.parameters()).device
    
    def integrated_gradients(
        self,
        text: str,
        target_class: int = 1,
        n_steps: int = 50,
        top_k: int = 20
    ) -> Dict[str, any]:
        """
        Compute Integrated Gradients for text
        
        Args:
            text: Input text
            target_class: Target class (1 for AI-generated)
            n_steps: Number of integration steps
            top_k: Number of top tokens to return
        
        Returns:
            Dictionary with attribution scores
        """
        try:
            # Tokenize input
            inputs = self.tokenizer(
                text,
                return_tensors="pt",
                max_length=512,
                padding="max_length",
                truncation=True
            )
            input_ids = inputs['input_ids'].to(self.device)
            attention_mask = inputs['attention_mask'].to(self.device)
            
            # Define forward function
            def forward_func(input_ids):
                outputs = self.model(
                    input_ids=input_ids,
                    attention_mask=attention_mask
                )
                return outputs.logits[:, target_class]
            
            # Create Integrated Gradients object
            ig = IntegratedGradients(forward_func)
            
            # Compute attributions
            baseline = torch.zeros_like(input_ids)
            attributions = ig.attribute(
                input_ids,
                baselines=baseline,
                n_steps=n_steps,
                return_convergence_delta=False
            )
            
            # Get token attributions
            attributions = attributions.sum(dim=-1).squeeze(0)
            attributions = attributions.cpu().detach().numpy()
            
            # Get tokens
            tokens = self.tokenizer.convert_ids_to_tokens(input_ids[0])
            
            # Create token-attribution pairs
            token_attributions = []
            for token, attr in zip(tokens, attributions):
                if token not in ['<pad>', '<s>', '</s>', '[PAD]', '[CLS]', '[SEP]']:
                    token_attributions.append({
                        'token': token,
                        'attribution': float(attr)
                    })
            
            # Sort by absolute attribution
            token_attributions.sort(key=lambda x: abs(x['attribution']), reverse=True)
            
            return {
                'method': 'integrated_gradients',
                'token_attributions': token_attributions[:top_k],
                'all_attributions': token_attributions,
                'n_steps': n_steps
            }
            
        except Exception as e:
            print(f"Error computing Integrated Gradients: {e}")
            return {
                'error': str(e),
                'method': 'integrated_gradients',
                'token_attributions': []
            }
    
    def shap_analysis(
        self,
        text: str,
        max_samples: int = 100,
        top_k: int = 20
    ) -> Dict[str, any]:
        """
        Compute SHAP values for text
        
        Args:
            text: Input text
            max_samples: Maximum number of samples for SHAP
            top_k: Number of top tokens to return
        
        Returns:
            Dictionary with SHAP values
        """
        try:
            # Create prediction function
            def predict_fn(texts):
                predictions = []
                for t in texts:
                    inputs = self.tokenizer(
                        t,
                        return_tensors="pt",
                        max_length=512,
                        padding="max_length",
                        truncation=True
                    )
                    inputs = {k: v.to(self.device) for k, v in inputs.items()}
                    
                    with torch.no_grad():
                        outputs = self.model(**inputs)
                        probs = torch.softmax(outputs.logits, dim=-1)
                        predictions.append(probs[0].cpu().numpy())
                
                return np.array(predictions)
            
            # Create explainer (using simple masker for text)
            # Note: This is a simplified version. For production, consider using
            # shap.Explainer with a proper masker
            explainer = shap.Explainer(predict_fn, self.tokenizer)
            
            # Compute SHAP values
            shap_values = explainer([text])
            
            # Extract token importances for AI-generated class (class 1)
            tokens = text.split()[:top_k]  # Simplified tokenization
            values = shap_values.values[0][:, 1][:len(tokens)]
            
            # Create token-value pairs
            token_values = []
            for token, value in zip(tokens, values):
                token_values.append({
                    'token': token,
                    'shap_value': float(value)
                })
            
            # Sort by absolute SHAP value
            token_values.sort(key=lambda x: abs(x['shap_value']), reverse=True)
            
            return {
                'method': 'shap',
                'token_values': token_values[:top_k],
                'all_values': token_values
            }
            
        except Exception as e:
            print(f"Error computing SHAP: {e}")
            # Fallback to Integrated Gradients
            print("Falling back to Integrated Gradients...")
            return self.integrated_gradients(text, top_k=top_k)
    
    def explain(
        self,
        text: str,
        model=None,
        tokenizer=None,
        method: str = 'integrated_gradients',
        top_k: int = 20
    ) -> Dict[str, any]:
        """
        Generate explanation for text classification
        
        Args:
            text: Input text
            model: PyTorch model (optional - uses self.model if not provided)
            tokenizer: HuggingFace tokenizer (optional - uses self.tokenizer if not provided)
            method: Explanation method ('integrated_gradients' or 'shap')
            top_k: Number of top tokens to return
        
        Returns:
            Dictionary with explanation
        """
        # Temporarily set model and tokenizer if provided
        original_model = self.model
        original_tokenizer = self.tokenizer
        
        if model is not None:
            self.model = model
            self.device = next(model.parameters()).device
        if tokenizer is not None:
            self.tokenizer = tokenizer
        
        try:
            if method.lower() == 'integrated_gradients':
                result = self.integrated_gradients(text, top_k=top_k)
            elif method.lower() == 'shap':
                result = self.shap_analysis(text, top_k=top_k)
            else:
                raise ValueError(f"Unknown method: {method}")
        finally:
            # Restore original model and tokenizer
            self.model = original_model
            self.tokenizer = original_tokenizer
            if original_model is not None:
                self.device = next(original_model.parameters()).device
        
        return result
