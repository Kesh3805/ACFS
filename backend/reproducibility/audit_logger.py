"""
Audit Logger - Comprehensive logging for forensic analysis
"""
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
import hashlib


class AuditLogger:
    """
    Comprehensive audit logging for ACFS operations
    
    Logs:
    - All analysis requests
    - Model predictions
    - User actions
    - System events
    - Errors and warnings
    """
    
    def __init__(
        self,
        log_dir: str = "logs/audit",
        log_level: int = logging.INFO
    ):
        """
        Initialize audit logger
        
        Args:
            log_dir: Directory for audit logs
            log_level: Logging level
        """
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Setup logger
        self.logger = logging.getLogger('acfs_audit')
        self.logger.setLevel(log_level)
        
        # File handler for audit log
        audit_file = self.log_dir / f"audit_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.FileHandler(audit_file)
        file_handler.setLevel(log_level)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        
        # JSON audit trail
        self.audit_trail_file = self.log_dir / "audit_trail.jsonl"
    
    def _compute_hash(self, data: Any) -> str:
        """
        Compute hash of data for audit trail
        
        Args:
            data: Data to hash
            
        Returns:
            SHA-256 hash
        """
        if isinstance(data, (dict, list)):
            data_str = json.dumps(data, sort_keys=True)
        else:
            data_str = str(data)
        
        return hashlib.sha256(data_str.encode()).hexdigest()
    
    def _write_audit_entry(self, entry: Dict):
        """
        Write entry to audit trail (JSONL format)
        
        Args:
            entry: Audit entry dictionary
        """
        with open(self.audit_trail_file, 'a') as f:
            f.write(json.dumps(entry) + '\n')
    
    def log_analysis_request(
        self,
        request_id: str,
        content_type: str,
        user_id: Optional[str] = None,
        metadata: Optional[Dict] = None
    ):
        """
        Log an analysis request
        
        Args:
            request_id: Unique request identifier
            content_type: Type of content (image/text)
            user_id: User identifier (optional)
            metadata: Additional metadata
        """
        entry = {
            'event_type': 'analysis_request',
            'timestamp': datetime.now().isoformat(),
            'request_id': request_id,
            'content_type': content_type,
            'user_id': user_id,
            'metadata': metadata or {}
        }
        
        entry['hash'] = self._compute_hash(entry)
        
        self._write_audit_entry(entry)
        self.logger.info(f"Analysis request: {request_id} ({content_type})")
    
    def log_model_prediction(
        self,
        request_id: str,
        model_name: str,
        prediction: Dict,
        input_hash: str,
        model_version: Optional[str] = None
    ):
        """
        Log a model prediction
        
        Args:
            request_id: Request identifier
            model_name: Name of the model used
            prediction: Prediction results
            input_hash: Hash of input data
            model_version: Model version
        """
        entry = {
            'event_type': 'model_prediction',
            'timestamp': datetime.now().isoformat(),
            'request_id': request_id,
            'model_name': model_name,
            'model_version': model_version,
            'prediction': prediction,
            'input_hash': input_hash
        }
        
        entry['hash'] = self._compute_hash(entry)
        
        self._write_audit_entry(entry)
        self.logger.info(f"Prediction: {request_id} - {model_name} - {prediction.get('label', 'N/A')}")
    
    def log_forensic_analysis(
        self,
        request_id: str,
        analysis_type: str,
        results: Dict
    ):
        """
        Log forensic analysis results
        
        Args:
            request_id: Request identifier
            analysis_type: Type of forensic analysis
            results: Analysis results
        """
        entry = {
            'event_type': 'forensic_analysis',
            'timestamp': datetime.now().isoformat(),
            'request_id': request_id,
            'analysis_type': analysis_type,
            'results': results
        }
        
        entry['hash'] = self._compute_hash(entry)
        
        self._write_audit_entry(entry)
        self.logger.info(f"Forensic analysis: {request_id} - {analysis_type}")
    
    def log_report_generation(
        self,
        request_id: str,
        report_id: str,
        report_path: str,
        report_hash: str
    ):
        """
        Log report generation
        
        Args:
            request_id: Request identifier
            report_id: Report identifier
            report_path: Path to generated report
            report_hash: SHA-256 hash of report
        """
        entry = {
            'event_type': 'report_generation',
            'timestamp': datetime.now().isoformat(),
            'request_id': request_id,
            'report_id': report_id,
            'report_path': report_path,
            'report_hash': report_hash
        }
        
        entry['hash'] = self._compute_hash(entry)
        
        self._write_audit_entry(entry)
        self.logger.info(f"Report generated: {report_id}")
    
    def log_error(
        self,
        request_id: str,
        error_type: str,
        error_message: str,
        stack_trace: Optional[str] = None
    ):
        """
        Log an error
        
        Args:
            request_id: Request identifier
            error_type: Type of error
            error_message: Error message
            stack_trace: Stack trace (optional)
        """
        entry = {
            'event_type': 'error',
            'timestamp': datetime.now().isoformat(),
            'request_id': request_id,
            'error_type': error_type,
            'error_message': error_message,
            'stack_trace': stack_trace
        }
        
        entry['hash'] = self._compute_hash(entry)
        
        self._write_audit_entry(entry)
        self.logger.error(f"Error: {request_id} - {error_type} - {error_message}")
    
    def log_user_action(
        self,
        user_id: str,
        action: str,
        details: Optional[Dict] = None
    ):
        """
        Log a user action
        
        Args:
            user_id: User identifier
            action: Action performed
            details: Additional details
        """
        entry = {
            'event_type': 'user_action',
            'timestamp': datetime.now().isoformat(),
            'user_id': user_id,
            'action': action,
            'details': details or {}
        }
        
        entry['hash'] = self._compute_hash(entry)
        
        self._write_audit_entry(entry)
        self.logger.info(f"User action: {user_id} - {action}")
    
    def get_audit_trail(
        self,
        request_id: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> list:
        """
        Retrieve audit trail entries
        
        Args:
            request_id: Filter by request ID
            start_date: Filter by start date
            end_date: Filter by end date
            
        Returns:
            List of audit entries
        """
        if not self.audit_trail_file.exists():
            return []
        
        entries = []
        
        with open(self.audit_trail_file, 'r') as f:
            for line in f:
                try:
                    entry = json.loads(line.strip())
                    
                    # Apply filters
                    if request_id and entry.get('request_id') != request_id:
                        continue
                    
                    if start_date or end_date:
                        entry_time = datetime.fromisoformat(entry['timestamp'])
                        if start_date and entry_time < start_date:
                            continue
                        if end_date and entry_time > end_date:
                            continue
                    
                    entries.append(entry)
                except json.JSONDecodeError:
                    continue
        
        return entries
    
    def verify_audit_integrity(self, entry: Dict) -> bool:
        """
        Verify integrity of an audit entry
        
        Args:
            entry: Audit entry
            
        Returns:
            True if integrity verified
        """
        stored_hash = entry.get('hash')
        if not stored_hash:
            return False
        
        # Remove hash for recomputation
        entry_copy = entry.copy()
        entry_copy.pop('hash', None)
        
        computed_hash = self._compute_hash(entry_copy)
        
        return stored_hash == computed_hash
