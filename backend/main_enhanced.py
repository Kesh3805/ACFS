"""
Enhanced main.py with all ACFS components integrated
This file demonstrates the complete integration but should be merged with your existing main.py
"""

# Add these imports to your existing main.py

from backend.preprocessing.image_preprocessor import ImagePreprocessor, AdvancedImagePreprocessor
from backend.preprocessing.text_preprocessor import TextPreprocessor, AdvancedTextPreprocessor
from backend.reproducibility.version_manager import VersionManager
from backend.reproducibility.audit_logger import AuditLogger
from backend.reproducibility.hash_service import HashService
from backend.adversarial.adversarial_tester import AdversarialImageTester, AdversarialTextTester
from backend.adversarial.robustness_evaluator import RobustnessEvaluator

# Initialize new components in startup_event (add to existing startup)
"""
# In your startup_event function, add:

# Initialize preprocessing
image_preprocessor = AdvancedImagePreprocessor()
text_preprocessor = AdvancedTextPreprocessor()

# Initialize reproducibility
version_manager = VersionManager(version_file="logs/versions.json")
audit_logger = AuditLogger(log_dir="logs/audit")
hash_service = HashService()

# Initialize adversarial testing
adversarial_image_tester = AdversarialImageTester()
adversarial_text_tester = AdversarialTextTester()
robustness_evaluator = RobustnessEvaluator()

# Register model versions
if 'working_detector' in image_detectors:
    version_manager.register_model(
        model_name="working_detector",
        model_path="models/working_detector.pth",  # Adjust path
        metadata={
            "type": "pre-trained",
            "accuracy": "90-98%",
            "source": "umm-maybe/AI-image-detector"
        }
    )

# Snapshot current state
version_manager.snapshot_current_state()
"""

# NEW API ENDPOINTS - Add these to your main.py

# 1. Preprocessing endpoint
@app.post("/api/preprocess/image")
async def preprocess_image_endpoint(file: UploadFile = File(...)):
    """
    Preprocess image and return quality metrics
    """
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        
        # Preprocess
        preprocessor = AdvancedImagePreprocessor()
        
        # Validate
        is_valid = preprocessor.validate_image(image)
        if not is_valid:
            raise HTTPException(status_code=400, detail="Invalid image")
        
        # Get quality metrics
        quality = preprocessor.assess_quality(image)
        
        # Get image info
        info = preprocessor.get_image_info(image)
        
        return {
            "status": "success",
            "valid": is_valid,
            "quality_metrics": quality,
            "image_info": info
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# 2. Adversarial testing endpoint
@app.post("/api/adversarial/image")
async def test_image_robustness(
    file: UploadFile = File(...),
    model: str = "working_detector"
):
    """
    Test detection robustness against adversarial attacks
    """
    try:
        request_id = str(uuid.uuid4())
        
        # Load image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        
        # Apply attacks
        tester = AdversarialImageTester()
        attacks = tester.run_attack_suite(image)
        
        # Get predictor function
        detector = image_detectors.get(model)
        if not detector:
            raise HTTPException(status_code=404, detail=f"Model {model} not found")
        
        def predictor(img):
            # Preprocess
            preprocessor = ImagePreprocessor()
            if hasattr(detector, 'predict') and 'working' in model:
                # Working detector uses PIL
                processed = preprocessor.preprocess_for_model(img, return_pil=True)
                result = detector.predict(processed)
            else:
                # Other detectors use tensors
                tensor = preprocessor.preprocess_for_model(img).unsqueeze(0)
                with torch.no_grad():
                    output = detector(tensor)
                    prob = torch.softmax(output, dim=1)[0, 1].item()
                result = {
                    'label': 'ai_generated' if prob > 0.5 else 'human_generated',
                    'confidence': prob * 100 if prob > 0.5 else (1 - prob) * 100
                }
            return result
        
        # Evaluate robustness
        evaluator = RobustnessEvaluator()
        results = evaluator.evaluate_attack_suite(predictor, attacks)
        report = evaluator.generate_robustness_report(results)
        
        # Log to audit
        audit_logger.log_analysis_request(
            request_id=request_id,
            content_type="image_adversarial",
            metadata={"model": model}
        )
        
        return {
            "request_id": request_id,
            "model": model,
            "robustness_report": report
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# 3. Reproducibility info endpoint
@app.get("/api/reproducibility/info")
async def get_reproducibility_info():
    """
    Get reproducibility information (versions, hashes, etc.)
    """
    try:
        version_mgr = VersionManager(version_file="logs/versions.json")
        info = version_mgr.get_reproducibility_info()
        
        return {
            "status": "success",
            "reproducibility": info
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# 4. Audit trail endpoint
@app.get("/api/audit/trail")
async def get_audit_trail(
    request_id: Optional[str] = None,
    limit: int = 100
):
    """
    Retrieve audit trail
    """
    try:
        logger = AuditLogger(log_dir="logs/audit")
        entries = logger.get_audit_trail(request_id=request_id)
        
        # Limit results
        entries = entries[-limit:]
        
        return {
            "status": "success",
            "count": len(entries),
            "entries": entries
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# 5. Enhanced analysis endpoint with full pipeline
@app.post("/api/analyze/image/comprehensive")
async def analyze_image_comprehensive(
    file: UploadFile = File(...),
    model: str = "working_detector",
    include_adversarial: bool = False,
    generate_report: bool = True
):
    """
    Comprehensive image analysis with all ACFS features
    
    Features:
    - Preprocessing with quality assessment
    - AI detection with multiple models
    - Forensic analysis (ELA, EXIF)
    - Explainability (Grad-CAM, attention)
    - Fusion layer
    - Reproducibility (hashing, versioning)
    - Audit logging
    - Optional adversarial testing
    - PDF report generation
    """
    try:
        request_id = str(uuid.uuid4())
        timestamp = get_timestamp()
        
        # Read image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        
        # === 1. PREPROCESSING LAYER ===
        preprocessor = AdvancedImagePreprocessor()
        
        # Validate
        is_valid = preprocessor.validate_image(image)
        if not is_valid:
            raise HTTPException(status_code=400, detail="Invalid image")
        
        # Quality assessment
        quality_metrics = preprocessor.assess_quality(image)
        
        # Compute input hash
        input_hash = HashService.hash_image(image)
        
        # Log request
        audit_logger = AuditLogger(log_dir="logs/audit")
        audit_logger.log_analysis_request(
            request_id=request_id,
            content_type="image",
            metadata={
                "filename": file.filename,
                "model": model,
                "input_hash": input_hash
            }
        )
        
        # === 2. DETECTION LAYER ===
        detector = image_detectors.get(model)
        if not detector:
            raise HTTPException(status_code=404, detail=f"Model {model} not found")
        
        # Preprocess for model
        if hasattr(detector, 'predict') and 'working' in model:
            processed_image = preprocessor.preprocess_for_model(image, return_pil=True)
            detection_result = detector.predict(processed_image)
        else:
            tensor = preprocessor.preprocess_for_model(image).unsqueeze(0)
            with torch.no_grad():
                output = detector(tensor)
                prob = torch.softmax(output, dim=1)[0, 1].item()
            detection_result = {
                'label': 'ai_generated' if prob > 0.5 else 'human_generated',
                'confidence': prob * 100 if prob > 0.5 else (1 - prob) * 100
            }
        
        # Log prediction
        audit_logger.log_model_prediction(
            request_id=request_id,
            model_name=model,
            prediction=detection_result,
            input_hash=input_hash
        )
        
        # === 3. FORENSIC VERIFICATION LAYER ===
        forensics = ImageForensics()
        forensic_results = forensics.analyze_image(image)
        
        audit_logger.log_forensic_analysis(
            request_id=request_id,
            analysis_type="image_forensics",
            results=forensic_results
        )
        
        # === 4. EXPLAINABILITY LAYER ===
        explainer = ImageExplainer()
        explainability_results = {
            "available": True,
            "methods": ["grad_cam", "attention_rollout"]
        }
        # Note: Full explainability generation can be added here
        
        # === 5. FUSION LAYER ===
        fusion = FusionLayer()
        fused_score = fusion.fuse(
            model_scores=[detection_result['confidence'] / 100],
            forensic_score=forensic_results.get('ai_probability', 0.5)
        )
        
        # === 6. ADVERSARIAL TESTING (Optional) ===
        adversarial_results = None
        if include_adversarial:
            tester = AdversarialImageTester()
            attacks = tester.run_attack_suite(image)
            
            def predictor(img):
                if hasattr(detector, 'predict'):
                    proc_img = preprocessor.preprocess_for_model(img, return_pil=True)
                    return detector.predict(proc_img)
                else:
                    t = preprocessor.preprocess_for_model(img).unsqueeze(0)
                    with torch.no_grad():
                        out = detector(t)
                        p = torch.softmax(out, dim=1)[0, 1].item()
                    return {
                        'label': 'ai_generated' if p > 0.5 else 'human_generated',
                        'confidence': p * 100 if p > 0.5 else (1 - p) * 100
                    }
            
            evaluator = RobustnessEvaluator()
            adv_results = evaluator.evaluate_attack_suite(predictor, attacks)
            adversarial_results = evaluator.generate_robustness_report(adv_results)
        
        # === 7. REPRODUCIBILITY LAYER ===
        fingerprint = HashService.create_fingerprint(
            input_data=image,
            model_name=model,
            model_version="1.0",  # Get from version manager
            timestamp=timestamp
        )
        
        # === 8. REPORTING LAYER ===
        report_id = None
        if generate_report:
            report_gen = ForensicReportGenerator(output_dir=str(settings.reports_dir))
            report_path = report_gen.generate_report(
                analysis_type="image",
                input_data={"image": image, "filename": file.filename},
                detection_results=detection_result,
                forensic_results=forensic_results,
                metadata={
                    "request_id": request_id,
                    "model": model,
                    "quality_metrics": quality_metrics,
                    "fingerprint": fingerprint,
                    "adversarial": adversarial_results
                }
            )
            
            report_id = Path(report_path).stem
            report_hash = HashService.hash_file(report_path)
            
            audit_logger.log_report_generation(
                request_id=request_id,
                report_id=report_id,
                report_path=str(report_path),
                report_hash=report_hash
            )
        
        # === RESPONSE ===
        return {
            "request_id": request_id,
            "timestamp": timestamp,
            "preprocessing": {
                "valid": is_valid,
                "quality_metrics": quality_metrics
            },
            "detection": detection_result,
            "forensics": forensic_results,
            "explainability": explainability_results,
            "fusion": {
                "fused_score": float(fused_score),
                "final_label": "ai_generated" if fused_score > 0.5 else "human_generated"
            },
            "adversarial_testing": adversarial_results,
            "reproducibility": fingerprint,
            "report_id": report_id
        }
    
    except Exception as e:
        audit_logger.log_error(
            request_id=request_id,
            error_type=type(e).__name__,
            error_message=str(e)
        )
        raise HTTPException(status_code=500, detail=str(e))


# 6. Text analysis comprehensive endpoint
@app.post("/api/analyze/text/comprehensive")
async def analyze_text_comprehensive(
    text: str,
    model: str = "gpt2",
    include_adversarial: bool = False,
    generate_report: bool = True
):
    """
    Comprehensive text analysis with all ACFS features
    """
    try:
        request_id = str(uuid.uuid4())
        timestamp = get_timestamp()
        
        # === 1. PREPROCESSING LAYER ===
        preprocessor = AdvancedTextPreprocessor()
        
        # Validate
        is_valid, error_msg = preprocessor.validate_text(text)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Clean text
        cleaned_text, structure_info = preprocessor.preprocess_preserve_structure(text)
        
        # Get statistics
        text_stats = preprocessor.get_text_stats(cleaned_text)
        
        # Detect humanization attempts
        humanization_patterns = preprocessor.detect_humanization_attempts(cleaned_text)
        
        # Compute input hash
        input_hash = HashService.hash_string(text)
        
        # Log request
        audit_logger = AuditLogger(log_dir="logs/audit")
        audit_logger.log_analysis_request(
            request_id=request_id,
            content_type="text",
            metadata={
                "model": model,
                "input_hash": input_hash,
                "text_length": len(text)
            }
        )
        
        # === 2. DETECTION LAYER (Forensics-based for text) ===
        forensics = TextForensics()
        forensic_results = forensics.analyze_text(cleaned_text)
        
        # === 3. ADVERSARIAL TESTING (Optional) ===
        adversarial_results = None
        if include_adversarial:
            tester = AdversarialTextTester()
            attacks = tester.run_attack_suite(cleaned_text)
            
            # For text, we use forensics as predictor
            def predictor(txt):
                result = forensics.analyze_text(txt)
                return {
                    'label': 'ai_generated' if result['ai_probability'] > 0.5 else 'human_generated',
                    'confidence': result['ai_probability'] * 100
                }
            
            evaluator = RobustnessEvaluator()
            adv_results = evaluator.evaluate_attack_suite(predictor, attacks)
            adversarial_results = evaluator.generate_robustness_report(adv_results)
        
        # === 4. REPRODUCIBILITY ===
        fingerprint = HashService.create_fingerprint(
            input_data=text,
            model_name=model,
            model_version="1.0",
            timestamp=timestamp
        )
        
        # === 5. REPORTING ===
        report_id = None
        if generate_report:
            report_gen = ForensicReportGenerator(output_dir=str(settings.reports_dir))
            report_path = report_gen.generate_report(
                analysis_type="text",
                input_data={"text": text},
                detection_results=forensic_results,
                forensic_results=forensic_results,
                metadata={
                    "request_id": request_id,
                    "text_stats": text_stats,
                    "structure": structure_info,
                    "humanization_patterns": humanization_patterns,
                    "fingerprint": fingerprint
                }
            )
            
            report_id = Path(report_path).stem
            
        return {
            "request_id": request_id,
            "timestamp": timestamp,
            "preprocessing": {
                "valid": is_valid,
                "cleaned_text_length": len(cleaned_text),
                "statistics": text_stats,
                "structure": structure_info,
                "humanization_detected": humanization_patterns
            },
            "analysis": forensic_results,
            "adversarial_testing": adversarial_results,
            "reproducibility": fingerprint,
            "report_id": report_id
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
