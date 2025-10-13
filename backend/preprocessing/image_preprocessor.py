"""
Image Preprocessing Layer
Handles cleaning, normalization, and format conversion for images
"""
import numpy as np
import cv2
from PIL import Image
from typing import Tuple, Optional, Union
import torch
from torchvision import transforms


class ImagePreprocessor:
    """
    Comprehensive image preprocessing for forensic analysis
    
    Features:
    - Format conversion (RGBA → RGB, grayscale → RGB)
    - Size normalization (resize to target dimensions)
    - Color space conversion
    - Pixel value normalization
    - Tensor conversion for model input
    """
    
    def __init__(
        self,
        target_size: Tuple[int, int] = (224, 224),
        normalize: bool = True,
        mean: Tuple[float, float, float] = (0.485, 0.456, 0.406),
        std: Tuple[float, float, float] = (0.229, 0.224, 0.225)
    ):
        """
        Initialize image preprocessor
        
        Args:
            target_size: Target dimensions for resizing (H, W)
            normalize: Whether to normalize pixel values
            mean: Mean values for normalization (ImageNet defaults)
            std: Standard deviation for normalization (ImageNet defaults)
        """
        self.target_size = target_size
        self.normalize = normalize
        self.mean = mean
        self.std = std
        
        # Define transformation pipeline
        transform_list = [
            transforms.Resize(target_size),
            transforms.ToTensor()
        ]
        
        if normalize:
            transform_list.append(
                transforms.Normalize(mean=mean, std=std)
            )
        
        self.transform = transforms.Compose(transform_list)
    
    def preprocess_for_display(self, image: Union[np.ndarray, Image.Image]) -> np.ndarray:
        """
        Preprocess image for display purposes (heatmaps, overlays)
        
        Args:
            image: Input image (numpy array or PIL Image)
            
        Returns:
            Preprocessed image as numpy array (H, W, 3) in RGB, values 0-255
        """
        # Convert to PIL if numpy
        if isinstance(image, np.ndarray):
            image = Image.fromarray(image)
        
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Resize to target size
        image = image.resize(self.target_size, Image.Resampling.LANCZOS)
        
        # Convert to numpy array
        image_array = np.array(image, dtype=np.uint8)
        
        return image_array
    
    def preprocess_for_model(
        self,
        image: Union[np.ndarray, Image.Image],
        return_pil: bool = False
    ) -> Union[torch.Tensor, Image.Image]:
        """
        Preprocess image for model inference
        
        Args:
            image: Input image (numpy array or PIL Image)
            return_pil: If True, return PIL Image instead of tensor
            
        Returns:
            Preprocessed image as torch.Tensor (C, H, W) or PIL Image
        """
        # Convert to PIL if numpy
        if isinstance(image, np.ndarray):
            # Handle different numpy formats
            if image.dtype == np.float32 or image.dtype == np.float64:
                # Float array, scale to 0-255
                image = (image * 255).astype(np.uint8)
            
            # Convert BGR to RGB if from OpenCV
            if len(image.shape) == 3 and image.shape[2] == 3:
                # Check if likely BGR (OpenCV format)
                image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            image = Image.fromarray(image)
        
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Return PIL if requested
        if return_pil:
            return image.resize(self.target_size, Image.Resampling.LANCZOS)
        
        # Apply transformations
        tensor = self.transform(image)
        
        return tensor
    
    def preprocess_batch(
        self,
        images: list
    ) -> torch.Tensor:
        """
        Preprocess a batch of images
        
        Args:
            images: List of images (numpy arrays or PIL Images)
            
        Returns:
            Batch tensor (B, C, H, W)
        """
        tensors = [self.preprocess_for_model(img) for img in images]
        batch = torch.stack(tensors, dim=0)
        return batch
    
    def denormalize(self, tensor: torch.Tensor) -> np.ndarray:
        """
        Denormalize a tensor back to displayable image
        
        Args:
            tensor: Normalized tensor (C, H, W)
            
        Returns:
            Image array (H, W, C) with values 0-255
        """
        if self.normalize:
            # Reverse normalization
            mean = torch.tensor(self.mean).view(3, 1, 1)
            std = torch.tensor(self.std).view(3, 1, 1)
            tensor = tensor * std + mean
        
        # Clamp values to [0, 1]
        tensor = torch.clamp(tensor, 0, 1)
        
        # Convert to numpy and transpose
        image = tensor.permute(1, 2, 0).numpy()
        
        # Scale to 0-255
        image = (image * 255).astype(np.uint8)
        
        return image
    
    def validate_image(self, image: Union[np.ndarray, Image.Image]) -> bool:
        """
        Validate image format and dimensions
        
        Args:
            image: Input image
            
        Returns:
            True if valid, False otherwise
        """
        try:
            if isinstance(image, np.ndarray):
                # Check dimensions
                if len(image.shape) < 2 or len(image.shape) > 3:
                    return False
                
                # Check if too small
                if image.shape[0] < 32 or image.shape[1] < 32:
                    return False
                
            elif isinstance(image, Image.Image):
                # Check size
                if image.size[0] < 32 or image.size[1] < 32:
                    return False
            else:
                return False
            
            return True
            
        except Exception:
            return False
    
    def get_image_info(self, image: Union[np.ndarray, Image.Image]) -> dict:
        """
        Get image metadata
        
        Args:
            image: Input image
            
        Returns:
            Dictionary with image information
        """
        if isinstance(image, np.ndarray):
            return {
                'shape': image.shape,
                'dtype': str(image.dtype),
                'size_bytes': image.nbytes,
                'format': 'numpy_array'
            }
        elif isinstance(image, Image.Image):
            return {
                'size': image.size,
                'mode': image.mode,
                'format': image.format,
                'type': 'PIL_Image'
            }
        else:
            return {'error': 'Unknown image type'}


class AdvancedImagePreprocessor(ImagePreprocessor):
    """
    Extended preprocessor with augmentation and quality assessment
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Add augmentation transforms for robustness testing
        self.augmentation_transform = transforms.Compose([
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.RandomRotation(degrees=5),
            transforms.ColorJitter(brightness=0.1, contrast=0.1),
        ])
    
    def assess_quality(self, image: Union[np.ndarray, Image.Image]) -> dict:
        """
        Assess image quality metrics
        
        Args:
            image: Input image
            
        Returns:
            Dictionary with quality metrics
        """
        # Convert to numpy if needed
        if isinstance(image, Image.Image):
            image_array = np.array(image)
        else:
            image_array = image
        
        # Convert to grayscale for analysis
        if len(image_array.shape) == 3:
            gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
        else:
            gray = image_array
        
        # Calculate quality metrics
        quality = {
            'sharpness': self._calculate_sharpness(gray),
            'brightness': float(np.mean(gray)),
            'contrast': float(np.std(gray)),
            'dimensions': image_array.shape[:2],
            'aspect_ratio': image_array.shape[1] / image_array.shape[0]
        }
        
        return quality
    
    def _calculate_sharpness(self, gray_image: np.ndarray) -> float:
        """
        Calculate image sharpness using Laplacian variance
        
        Args:
            gray_image: Grayscale image
            
        Returns:
            Sharpness score (higher = sharper)
        """
        laplacian = cv2.Laplacian(gray_image, cv2.CV_64F)
        sharpness = laplacian.var()
        return float(sharpness)
    
    def preprocess_with_augmentation(
        self,
        image: Union[np.ndarray, Image.Image]
    ) -> torch.Tensor:
        """
        Preprocess with random augmentation (for robustness testing)
        
        Args:
            image: Input image
            
        Returns:
            Augmented tensor
        """
        # Convert to PIL
        if isinstance(image, np.ndarray):
            image = Image.fromarray(image)
        
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Apply augmentation
        image = self.augmentation_transform(image)
        
        # Apply standard preprocessing
        tensor = self.transform(image)
        
        return tensor
