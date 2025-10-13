"""
Image explainability: Grad-CAM and Attention Rollout
"""
import torch
import torch.nn.functional as F
import numpy as np
import cv2
from typing import Dict, Optional, Tuple
from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.image import show_cam_on_image


class ImageExplainer:
    """Explainability tools for image detection models"""
    
    def __init__(self, model=None, target_layer=None):
        """
        Initialize image explainer
        
        Args:
            model: PyTorch model (optional - can be set later)
            target_layer: Target layer for Grad-CAM (if None, uses last conv layer)
        """
        self.model = model
        self.device = None
        self.target_layer = None
        
        if model is not None:
            self.device = next(model.parameters()).device
            
            # Set target layer
            if target_layer is None:
                self.target_layer = self._get_last_conv_layer()
            else:
                self.target_layer = target_layer
    
    def _get_last_conv_layer(self):
        """Get the last convolutional layer"""
        # For ViT/DeiT, we typically use the last normalization layer
        # This is a simplified version - adjust based on actual model architecture
        for name, module in self.model.named_modules():
            if 'norm' in name.lower() or 'layer_norm' in name.lower():
                last_layer = module
        return last_layer
    
    def generate_gradcam(
        self,
        input_tensor: torch.Tensor,
        original_image: np.ndarray,
        target_class: int = 1
    ) -> Dict[str, np.ndarray]:
        """
        Generate Grad-CAM visualization
        
        Args:
            input_tensor: Preprocessed input tensor
            original_image: Original image as numpy array (RGB, 0-1 range)
            target_class: Target class for CAM (1 for AI-generated)
        
        Returns:
            Dictionary with CAM visualizations
        """
        try:
            # Wrapper for Grad-CAM
            class ModelWrapper(torch.nn.Module):
                def __init__(self, model):
                    super().__init__()
                    self.model = model
                
                def forward(self, x):
                    outputs = self.model(pixel_values=x)
                    return outputs.logits
            
            wrapped_model = ModelWrapper(self.model)
            
            # Create Grad-CAM object
            cam = GradCAM(
                model=wrapped_model,
                target_layers=[self.target_layer],
                use_cuda=torch.cuda.is_available()
            )
            
            # Generate CAM
            grayscale_cam = cam(input_tensor=input_tensor, targets=None)
            grayscale_cam = grayscale_cam[0, :]
            
            # Overlay on original image
            visualization = show_cam_on_image(
                original_image,
                grayscale_cam,
                use_rgb=True
            )
            
            return {
                'heatmap': grayscale_cam,
                'visualization': visualization,
                'method': 'gradcam'
            }
            
        except Exception as e:
            print(f"Error generating Grad-CAM: {e}")
            # Return dummy heatmap
            h, w = original_image.shape[:2]
            return {
                'heatmap': np.ones((h, w)) * 0.5,
                'visualization': (original_image * 255).astype(np.uint8),
                'error': str(e),
                'method': 'gradcam'
            }
    
    def generate_attention_rollout(
        self,
        input_tensor: torch.Tensor,
        original_image: np.ndarray
    ) -> Dict[str, np.ndarray]:
        """
        Generate Attention Rollout visualization for Vision Transformers
        
        Args:
            input_tensor: Preprocessed input tensor
            original_image: Original image as numpy array
        
        Returns:
            Dictionary with attention visualizations
        """
        try:
            # Get attention weights from all layers
            attention_weights = []
            
            def hook_fn(module, input, output):
                # Extract attention weights
                # This is model-specific and may need adjustment
                if hasattr(output, 'attentions') and output.attentions is not None:
                    attention_weights.append(output.attentions)
            
            # Register hooks
            hooks = []
            for name, module in self.model.named_modules():
                if 'attention' in name.lower():
                    hook = module.register_forward_hook(hook_fn)
                    hooks.append(hook)
            
            # Forward pass
            with torch.no_grad():
                _ = self.model(pixel_values=input_tensor)
            
            # Remove hooks
            for hook in hooks:
                hook.remove()
            
            # Compute attention rollout
            if attention_weights:
                # Simplified rollout - multiply attention across layers
                rollout = attention_weights[0]
                for attention in attention_weights[1:]:
                    rollout = torch.matmul(rollout, attention)
                
                # Average over heads and get CLS token attention
                rollout = rollout.mean(dim=1)[0, 0, 1:]  # Skip CLS token
                
                # Reshape to spatial dimensions
                num_patches = int(np.sqrt(rollout.shape[0]))
                rollout = rollout.reshape(num_patches, num_patches)
                rollout = rollout.cpu().numpy()
                
                # Resize to original image size
                h, w = original_image.shape[:2]
                rollout_resized = cv2.resize(rollout, (w, h))
                
                # Normalize
                rollout_resized = (rollout_resized - rollout_resized.min()) / (
                    rollout_resized.max() - rollout_resized.min() + 1e-8
                )
                
                # Create visualization
                heatmap = cv2.applyColorMap(
                    (rollout_resized * 255).astype(np.uint8),
                    cv2.COLORMAP_JET
                )
                visualization = cv2.addWeighted(
                    (original_image * 255).astype(np.uint8),
                    0.5,
                    heatmap,
                    0.5,
                    0
                )
                
                return {
                    'heatmap': rollout_resized,
                    'visualization': visualization,
                    'method': 'attention_rollout'
                }
            else:
                # Fallback to Grad-CAM if attention not available
                return self.generate_gradcam(input_tensor, original_image)
                
        except Exception as e:
            print(f"Error generating attention rollout: {e}")
            return self.generate_gradcam(input_tensor, original_image)
    
    def explain(
        self,
        input_tensor: Optional[torch.Tensor] = None,
        original_image: Optional[np.ndarray] = None,
        model=None,
        image=None,
        method: str = 'gradcam'
    ) -> Dict[str, np.ndarray]:
        """
        Generate explanation visualization
        
        Args:
            input_tensor: Preprocessed input tensor (optional if image provided)
            original_image: Original image as numpy array (optional if image provided)
            model: PyTorch model (optional - uses self.model if not provided)
            image: PIL Image (alternative to input_tensor/original_image)
            method: Explanation method ('gradcam' or 'attention_rollout')
        
        Returns:
            Dictionary with explanation visualizations
        """
        # Set model if provided
        if model is not None:
            original_model = self.model
            self.model = model
            self.device = next(model.parameters()).device
            # Get target layer
            if self.target_layer is None:
                self.target_layer = self._get_last_conv_layer()
        
        try:
            # Handle PIL Image input
            if image is not None:
                from PIL import Image
                # Convert PIL image to numpy array
                if isinstance(image, Image.Image):
                    original_image = np.array(image.convert('RGB')).astype(np.float32) / 255.0
                    # Resize to expected input size
                    original_image = cv2.resize(original_image, (224, 224))
                    
                    # Create input tensor
                    from torchvision import transforms
                    transform = transforms.Compose([
                        transforms.Resize((224, 224)),
                        transforms.ToTensor(),
                        transforms.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5])
                    ])
                    input_tensor = transform(image).unsqueeze(0).to(self.device)
            
            # Validate inputs
            if input_tensor is None or original_image is None:
                raise ValueError("Must provide either (input_tensor and original_image) or image")
            
            # Generate explanation
            if method.lower() == 'gradcam':
                result = self.generate_gradcam(input_tensor, original_image)
            elif method.lower() == 'attention_rollout':
                result = self.generate_attention_rollout(input_tensor, original_image)
            else:
                raise ValueError(f"Unknown method: {method}")
        
        finally:
            # Restore original model if it was temporarily changed
            if model is not None:
                self.model = original_model
                if original_model is not None:
                    self.device = next(original_model.parameters()).device
        
        return result
