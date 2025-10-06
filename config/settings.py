"""
Configuration loader for ACFS
"""
import os
import yaml
from pathlib import Path
from typing import Any, Dict
from pydantic import BaseModel
from pydantic_settings import BaseSettings


class ModelConfig(BaseModel):
    """Model configuration"""
    name: str
    num_labels: int
    checkpoint_path: str


class Settings(BaseSettings):
    """Application settings"""
    
    # Paths
    base_dir: Path = Path(__file__).parent.parent
    config_file: Path = base_dir / "config" / "config.yaml"
    models_dir: Path = base_dir / "models"
    data_dir: Path = base_dir / "data"
    reports_dir: Path = base_dir / "reports"
    uploads_dir: Path = base_dir / "uploads"
    logs_dir: Path = base_dir / "logs"
    
    # API settings
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    max_file_size_mb: int = 10
    
    # Reproducibility
    seed: int = 42
    
    class Config:
        env_file = ".env"
        case_sensitive = False


def load_config() -> Dict[str, Any]:
    """Load configuration from YAML file"""
    settings = Settings()
    
    # Create necessary directories
    for directory in [settings.models_dir, settings.data_dir, 
                     settings.reports_dir, settings.uploads_dir, 
                     settings.logs_dir]:
        directory.mkdir(parents=True, exist_ok=True)
    
    # Load YAML config
    if settings.config_file.exists():
        with open(settings.config_file, 'r') as f:
            config = yaml.safe_load(f)
    else:
        config = {}
    
    return config


# Global settings instance
settings = Settings()
config = load_config()
