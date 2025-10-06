"""
Utility functions for reproducibility and hashing
"""
import hashlib
import json
import torch
from pathlib import Path
from typing import Any, Dict, Union
from datetime import datetime


def compute_file_hash(file_path: Union[str, Path], algorithm: str = "sha256") -> str:
    """
    Compute hash of a file
    
    Args:
        file_path: Path to file
        algorithm: Hash algorithm (sha256, md5, etc.)
    
    Returns:
        Hex digest of file hash
    """
    hash_func = hashlib.new(algorithm)
    
    with open(file_path, "rb") as f:
        while chunk := f.read(8192):
            hash_func.update(chunk)
    
    return hash_func.hexdigest()


def compute_model_hash(model_path: Union[str, Path]) -> str:
    """
    Compute hash of a PyTorch model checkpoint
    
    Args:
        model_path: Path to model checkpoint
    
    Returns:
        SHA256 hash of model
    """
    return compute_file_hash(model_path, algorithm="sha256")


def compute_data_hash(data: Union[bytes, str]) -> str:
    """
    Compute hash of input data
    
    Args:
        data: Input data (bytes or string)
    
    Returns:
        SHA256 hash of data
    """
    if isinstance(data, str):
        data = data.encode('utf-8')
    
    return hashlib.sha256(data).hexdigest()


def compute_dict_hash(data_dict: Dict[str, Any]) -> str:
    """
    Compute hash of a dictionary
    
    Args:
        data_dict: Dictionary to hash
    
    Returns:
        SHA256 hash of dictionary
    """
    # Sort keys for consistent hashing
    sorted_json = json.dumps(data_dict, sort_keys=True)
    return compute_data_hash(sorted_json)


def get_timestamp() -> str:
    """
    Get current timestamp in ISO format
    
    Returns:
        ISO formatted timestamp string
    """
    return datetime.now().isoformat()


def set_seed(seed: int = 42):
    """
    Set random seeds for reproducibility
    
    Args:
        seed: Random seed value
    """
    import random
    import numpy as np
    
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False


def save_metadata(
    output_path: Union[str, Path],
    metadata: Dict[str, Any]
):
    """
    Save metadata to JSON file
    
    Args:
        output_path: Path to save metadata
        metadata: Metadata dictionary
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w') as f:
        json.dump(metadata, f, indent=2)


def load_metadata(metadata_path: Union[str, Path]) -> Dict[str, Any]:
    """
    Load metadata from JSON file
    
    Args:
        metadata_path: Path to metadata file
    
    Returns:
        Metadata dictionary
    """
    with open(metadata_path, 'r') as f:
        return json.load(f)
