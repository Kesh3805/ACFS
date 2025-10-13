"""
Image forensic analysis: ELA and EXIF metadata extraction
"""
import cv2
import numpy as np
from PIL import Image
import exifread
from typing import Dict, Any, Optional
from io import BytesIO
from pathlib import Path


class ImageForensics:
    """Image forensic analysis tools"""
    
    def __init__(self, quality: int = 95, scale: int = 10):
        """
        Initialize image forensics
        
        Args:
            quality: JPEG quality for ELA (default: 95)
            scale: ELA amplification scale (default: 10)
        """
        self.quality = quality
        self.scale = scale
    
    def error_level_analysis(self, image_path: str) -> Dict[str, Any]:
        """
        Perform Error Level Analysis (ELA)
        
        Args:
            image_path: Path to image file
        
        Returns:
            Dictionary containing ELA results and statistics
        """
        try:
            # Load original image
            original = Image.open(image_path)
            
            # Convert to RGB if needed
            if original.mode != 'RGB':
                original = original.convert('RGB')
            
            # Save with specified quality
            temp_buffer = BytesIO()
            original.save(temp_buffer, format='JPEG', quality=self.quality)
            temp_buffer.seek(0)
            
            # Load recompressed image
            compressed = Image.open(temp_buffer)
            
            # Calculate difference
            original_array = np.array(original).astype(np.float32)
            compressed_array = np.array(compressed).astype(np.float32)
            
            # Compute error level
            ela_image = np.abs(original_array - compressed_array) * self.scale
            ela_image = np.clip(ela_image, 0, 255).astype(np.uint8)
            
            # Calculate statistics
            ela_stats = {
                'mean': float(np.mean(ela_image)),
                'std': float(np.std(ela_image)),
                'min': float(np.min(ela_image)),
                'max': float(np.max(ela_image)),
                'median': float(np.median(ela_image))
            }
            
            # Detect anomalies (regions with high error levels)
            threshold = ela_stats['mean'] + 2 * ela_stats['std']
            anomaly_ratio = float(np.sum(ela_image > threshold) / ela_image.size)
            
            return {
                'ela_image': ela_image.tolist() if hasattr(ela_image, 'tolist') else ela_image,
                'statistics': ela_stats,
                'anomaly_ratio': anomaly_ratio,
                'ai_likelihood_score': self._compute_ai_likelihood(ela_stats, anomaly_ratio)
            }
            
        except Exception as e:
            print(f"Error performing ELA: {e}")
            return {
                'error': str(e),
                'ai_likelihood_score': 0.5  # Neutral score on error
            }
    
    def _compute_ai_likelihood(self, stats: Dict[str, float], anomaly_ratio: float) -> float:
        """
        Compute AI generation likelihood based on ELA
        
        Args:
            stats: ELA statistics
            anomaly_ratio: Ratio of anomalous pixels
        
        Returns:
            AI likelihood score [0, 1]
        """
        # AI-generated images typically have:
        # - Lower ELA variance (more uniform compression artifacts)
        # - Lower anomaly ratios (consistent generation)
        
        # Normalize factors
        std_factor = min(stats['std'] / 50.0, 1.0)  # Lower std -> higher AI likelihood
        anomaly_factor = min(anomaly_ratio * 10, 1.0)  # Lower anomaly -> higher AI likelihood
        
        # Combine factors (inverted for AI likelihood)
        ai_score = 1.0 - (0.6 * std_factor + 0.4 * anomaly_factor)
        
        return float(np.clip(ai_score, 0.0, 1.0))
    
    def extract_exif(self, image_path: str) -> Dict[str, Any]:
        """
        Extract EXIF metadata from image
        
        Args:
            image_path: Path to image file
        
        Returns:
            Dictionary containing EXIF data
        """
        try:
            with open(image_path, 'rb') as f:
                tags = exifread.process_file(f, details=False)
            
            # Extract relevant fields
            exif_data = {}
            for tag, value in tags.items():
                if not tag.startswith('JPEGThumbnail'):
                    exif_data[tag] = str(value)
            
            # Check for AI-generation indicators
            ai_indicators = self._check_ai_indicators(exif_data)
            
            return {
                'exif_data': exif_data,
                'ai_indicators': ai_indicators,
                'has_metadata': len(exif_data) > 0,
                'ai_likelihood_score': ai_indicators['score']
            }
            
        except Exception as e:
            print(f"Error extracting EXIF: {e}")
            return {
                'error': str(e),
                'exif_data': {},
                'ai_indicators': {'score': 0.5},
                'has_metadata': False,
                'ai_likelihood_score': 0.5
            }
    
    def _check_ai_indicators(self, exif_data: Dict[str, str]) -> Dict[str, Any]:
        """
        Check EXIF data for AI generation indicators
        
        Args:
            exif_data: Extracted EXIF data
        
        Returns:
            Dictionary with AI indicators
        """
        indicators = {
            'missing_camera_info': True,
            'suspicious_software': False,
            'missing_datetime': True,
            'score': 0.5
        }
        
        # Check for camera make/model
        if 'Image Make' in exif_data or 'Image Model' in exif_data:
            indicators['missing_camera_info'] = False
        
        # Check for suspicious software tags
        software_keywords = ['ai', 'stable diffusion', 'midjourney', 'dall-e', 'generator']
        if 'Image Software' in exif_data:
            software = exif_data['Image Software'].lower()
            indicators['suspicious_software'] = any(kw in software for kw in software_keywords)
        
        # Check for datetime
        if 'Image DateTime' in exif_data or 'EXIF DateTimeOriginal' in exif_data:
            indicators['missing_datetime'] = False
        
        # Calculate AI likelihood score
        score = 0.3  # Base score
        if indicators['missing_camera_info']:
            score += 0.3
        if indicators['suspicious_software']:
            score += 0.4
        if indicators['missing_datetime']:
            score += 0.1
        
        indicators['score'] = min(score, 1.0)
        
        return indicators
    
    def analyze_image(self, image_path: str) -> Dict[str, Any]:
        """
        Perform complete forensic analysis on image
        
        Args:
            image_path: Path to image file
        
        Returns:
            Complete forensic analysis results
        """
        ela_results = self.error_level_analysis(image_path)
        exif_results = self.extract_exif(image_path)
        
        # Combine scores
        combined_score = (
            0.5 * ela_results.get('ai_likelihood_score', 0.5) +
            0.5 * exif_results.get('ai_likelihood_score', 0.5)
        )
        
        return {
            'ela_analysis': ela_results,
            'exif_analysis': exif_results,
            'combined_forensic_score': combined_score
        }
