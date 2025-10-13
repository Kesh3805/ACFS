"""
Version Manager - Tracks model, dataset, and code versions
"""
import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional
import subprocess


class VersionManager:
    """
    Manages version information for reproducibility
    
    Tracks:
    - Model versions and checksums
    - Dataset versions (via DVC)
    - Code version (Git commit hash)
    - Configuration versions
    """
    
    def __init__(self, version_file: str = "versions.json"):
        """
        Initialize version manager
        
        Args:
            version_file: Path to version tracking file
        """
        self.version_file = Path(version_file)
        self.versions = self._load_versions()
    
    def _load_versions(self) -> Dict:
        """Load existing versions from file"""
        if self.version_file.exists():
            with open(self.version_file, 'r') as f:
                return json.load(f)
        return {
            'models': {},
            'datasets': {},
            'code': {},
            'history': []
        }
    
    def _save_versions(self):
        """Save versions to file"""
        self.version_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.version_file, 'w') as f:
            json.dump(self.versions, f, indent=2)
    
    def get_git_commit_hash(self) -> Optional[str]:
        """
        Get current Git commit hash
        
        Returns:
            Commit hash or None if not in a git repo
        """
        try:
            result = subprocess.run(
                ['git', 'rev-parse', 'HEAD'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                return result.stdout.strip()
        except Exception:
            pass
        return None
    
    def get_git_branch(self) -> Optional[str]:
        """
        Get current Git branch
        
        Returns:
            Branch name or None
        """
        try:
            result = subprocess.run(
                ['git', 'rev-parse', '--abbrev-ref', 'HEAD'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                return result.stdout.strip()
        except Exception:
            pass
        return None
    
    def compute_file_hash(self, file_path: str, algorithm: str = 'sha256') -> str:
        """
        Compute hash of a file
        
        Args:
            file_path: Path to file
            algorithm: Hash algorithm (sha256, md5, sha1)
            
        Returns:
            Hex digest of file hash
        """
        hasher = hashlib.new(algorithm)
        
        with open(file_path, 'rb') as f:
            while chunk := f.read(8192):
                hasher.update(chunk)
        
        return hasher.hexdigest()
    
    def register_model(
        self,
        model_name: str,
        model_path: str,
        metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Register a model version
        
        Args:
            model_name: Name/identifier of the model
            model_path: Path to model file
            metadata: Additional metadata
            
        Returns:
            Version information
        """
        file_hash = self.compute_file_hash(model_path)
        
        version_info = {
            'name': model_name,
            'path': str(model_path),
            'hash': file_hash,
            'algorithm': 'sha256',
            'registered_at': datetime.now().isoformat(),
            'metadata': metadata or {}
        }
        
        self.versions['models'][model_name] = version_info
        self._save_versions()
        
        return version_info
    
    def register_dataset(
        self,
        dataset_name: str,
        dataset_path: Optional[str] = None,
        dvc_hash: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Register a dataset version
        
        Args:
            dataset_name: Name of the dataset
            dataset_path: Path to dataset (optional if using DVC)
            dvc_hash: DVC hash (if using DVC)
            metadata: Additional metadata
            
        Returns:
            Version information
        """
        version_info = {
            'name': dataset_name,
            'path': str(dataset_path) if dataset_path else None,
            'dvc_hash': dvc_hash,
            'registered_at': datetime.now().isoformat(),
            'metadata': metadata or {}
        }
        
        # Compute file hash if path provided
        if dataset_path and Path(dataset_path).exists():
            version_info['hash'] = self.compute_file_hash(dataset_path)
        
        self.versions['datasets'][dataset_name] = version_info
        self._save_versions()
        
        return version_info
    
    def snapshot_current_state(self) -> Dict:
        """
        Create a snapshot of current state (code, models, config)
        
        Returns:
            Snapshot information
        """
        snapshot = {
            'timestamp': datetime.now().isoformat(),
            'git_commit': self.get_git_commit_hash(),
            'git_branch': self.get_git_branch(),
            'models': list(self.versions['models'].keys()),
            'datasets': list(self.versions['datasets'].keys())
        }
        
        # Add to history
        self.versions['history'].append(snapshot)
        self._save_versions()
        
        return snapshot
    
    def get_model_version(self, model_name: str) -> Optional[Dict]:
        """
        Get version info for a specific model
        
        Args:
            model_name: Name of the model
            
        Returns:
            Version information or None
        """
        return self.versions['models'].get(model_name)
    
    def get_dataset_version(self, dataset_name: str) -> Optional[Dict]:
        """
        Get version info for a specific dataset
        
        Args:
            dataset_name: Name of the dataset
            
        Returns:
            Version information or None
        """
        return self.versions['datasets'].get(dataset_name)
    
    def verify_model_integrity(self, model_name: str, model_path: str) -> bool:
        """
        Verify model file matches registered hash
        
        Args:
            model_name: Name of the model
            model_path: Path to model file
            
        Returns:
            True if hash matches, False otherwise
        """
        registered = self.get_model_version(model_name)
        if not registered:
            return False
        
        current_hash = self.compute_file_hash(model_path)
        return current_hash == registered['hash']
    
    def get_reproducibility_info(self) -> Dict:
        """
        Get all information needed for reproducibility
        
        Returns:
            Dictionary with all version information
        """
        return {
            'timestamp': datetime.now().isoformat(),
            'git_commit': self.get_git_commit_hash(),
            'git_branch': self.get_git_branch(),
            'models': self.versions['models'],
            'datasets': self.versions['datasets'],
            'latest_snapshot': self.versions['history'][-1] if self.versions['history'] else None
        }
    
    def export_version_report(self, output_path: str):
        """
        Export version information to a file
        
        Args:
            output_path: Path to output file
        """
        report = self.get_reproducibility_info()
        
        with open(output_path, 'w') as f:
            json.dump(report, f, indent=2)
