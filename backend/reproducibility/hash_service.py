"""
Hash Service - Comprehensive hashing for reproducibility
"""
import hashlib
import json
from typing import Any, Union
from pathlib import Path
import numpy as np
from PIL import Image


class HashService:
    """
    Comprehensive hashing service for ACFS
    
    Provides consistent hashing for:
    - Files
    - Images
    - Text
    - JSON data
    - Model predictions
    """
    
    @staticmethod
    def hash_file(file_path: Union[str, Path], algorithm: str = 'sha256') -> str:
        """
        Compute hash of a file
        
        Args:
            file_path: Path to file
            algorithm: Hash algorithm
            
        Returns:
            Hex digest of file hash
        """
        hasher = hashlib.new(algorithm)
        
        with open(file_path, 'rb') as f:
            while chunk := f.read(8192):
                hasher.update(chunk)
        
        return hasher.hexdigest()
    
    @staticmethod
    def hash_bytes(data: bytes, algorithm: str = 'sha256') -> str:
        """
        Compute hash of bytes
        
        Args:
            data: Bytes to hash
            algorithm: Hash algorithm
            
        Returns:
            Hex digest
        """
        hasher = hashlib.new(algorithm)
        hasher.update(data)
        return hasher.hexdigest()
    
    @staticmethod
    def hash_string(text: str, algorithm: str = 'sha256') -> str:
        """
        Compute hash of string
        
        Args:
            text: Text to hash
            algorithm: Hash algorithm
            
        Returns:
            Hex digest
        """
        return HashService.hash_bytes(text.encode('utf-8'), algorithm)
    
    @staticmethod
    def hash_image(image: Union[Image.Image, np.ndarray], algorithm: str = 'sha256') -> str:
        """
        Compute hash of image
        
        Args:
            image: PIL Image or numpy array
            algorithm: Hash algorithm
            
        Returns:
            Hex digest
        """
        # Convert to bytes
        if isinstance(image, Image.Image):
            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
            image_bytes = image.tobytes()
        elif isinstance(image, np.ndarray):
            image_bytes = image.tobytes()
        else:
            raise ValueError("Image must be PIL Image or numpy array")
        
        return HashService.hash_bytes(image_bytes, algorithm)
    
    @staticmethod
    def hash_json(data: Any, algorithm: str = 'sha256') -> str:
        """
        Compute hash of JSON-serializable data
        
        Args:
            data: JSON-serializable data
            algorithm: Hash algorithm
            
        Returns:
            Hex digest
        """
        # Ensure consistent ordering
        json_str = json.dumps(data, sort_keys=True)
        return HashService.hash_string(json_str, algorithm)
    
    @staticmethod
    def hash_prediction(
        prediction: dict,
        input_hash: str,
        model_version: str,
        algorithm: str = 'sha256'
    ) -> str:
        """
        Compute reproducible hash of a prediction
        
        Args:
            prediction: Prediction dictionary
            input_hash: Hash of input data
            model_version: Model version identifier
            algorithm: Hash algorithm
            
        Returns:
            Hex digest
        """
        combined_data = {
            'prediction': prediction,
            'input_hash': input_hash,
            'model_version': model_version
        }
        
        return HashService.hash_json(combined_data, algorithm)
    
    @staticmethod
    def perceptual_hash(image: Image.Image, hash_size: int = 8) -> str:
        """
        Compute perceptual hash (pHash) for image similarity
        
        Args:
            image: PIL Image
            hash_size: Hash size (default 8x8)
            
        Returns:
            Hex string of perceptual hash
        """
        # Convert to grayscale
        image = image.convert('L')
        
        # Resize to hash_size + 1 for DCT
        image = image.resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
        
        # Convert to numpy array
        pixels = np.array(image, dtype=np.float32)
        
        # Compute DCT
        dct = np.zeros((hash_size, hash_size))
        for i in range(hash_size):
            for j in range(hash_size):
                dct[i, j] = pixels[i:i+2, j].mean()
        
        # Get median
        median = np.median(dct)
        
        # Create hash
        hash_bits = dct > median
        
        # Convert to hex
        hash_int = 0
        for bit in hash_bits.flatten():
            hash_int = (hash_int << 1) | int(bit)
        
        return format(hash_int, 'x')
    
    @staticmethod
    def hamming_distance(hash1: str, hash2: str) -> int:
        """
        Compute Hamming distance between two hashes
        
        Args:
            hash1: First hash (hex string)
            hash2: Second hash (hex string)
            
        Returns:
            Hamming distance
        """
        # Convert to binary
        int1 = int(hash1, 16)
        int2 = int(hash2, 16)
        
        # XOR to find differences
        xor = int1 ^ int2
        
        # Count set bits
        distance = bin(xor).count('1')
        
        return distance
    
    @staticmethod
    def verify_hash(data: Any, expected_hash: str, algorithm: str = 'sha256') -> bool:
        """
        Verify data matches expected hash
        
        Args:
            data: Data to verify
            expected_hash: Expected hash value
            algorithm: Hash algorithm
            
        Returns:
            True if hash matches
        """
        if isinstance(data, str):
            computed_hash = HashService.hash_string(data, algorithm)
        elif isinstance(data, bytes):
            computed_hash = HashService.hash_bytes(data, algorithm)
        elif isinstance(data, (dict, list)):
            computed_hash = HashService.hash_json(data, algorithm)
        elif isinstance(data, (Image.Image, np.ndarray)):
            computed_hash = HashService.hash_image(data, algorithm)
        else:
            computed_hash = HashService.hash_string(str(data), algorithm)
        
        return computed_hash == expected_hash
    
    @staticmethod
    def create_fingerprint(
        input_data: Any,
        model_name: str,
        model_version: str,
        timestamp: str
    ) -> dict:
        """
        Create a complete fingerprint for reproducibility
        
        Args:
            input_data: Input data
            model_name: Name of model
            model_version: Version of model
            timestamp: ISO timestamp
            
        Returns:
            Dictionary with all hashes and metadata
        """
        # Compute input hash
        if isinstance(input_data, str):
            input_hash = HashService.hash_string(input_data)
        elif isinstance(input_data, (Image.Image, np.ndarray)):
            input_hash = HashService.hash_image(input_data)
        else:
            input_hash = HashService.hash_json(input_data)
        
        fingerprint = {
            'input_hash': input_hash,
            'model_name': model_name,
            'model_version': model_version,
            'timestamp': timestamp,
            'algorithm': 'sha256'
        }
        
        # Hash the fingerprint itself
        fingerprint['fingerprint_hash'] = HashService.hash_json(fingerprint)
        
        return fingerprint
