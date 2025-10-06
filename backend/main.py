"""
FastAPI Backend for ACFS
"""
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any
import sys
from pathlib import Path
import torch
from PIL import Image
import io
import uuid
from datetime import datetime

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from config.settings import settings, config
from config.utils import compute_file_hash, compute_data_hash, get_timestamp
from backend.models.image_models import get_image_detector
from backend.models.text_models import get_text_detector
from backend.forensics.image_forensics import ImageForensics
from backend.forensics.text_forensics import TextForensics
from backend.fusion.fusion_layer import FusionLayer
from backend.reporting.report_generator import ForensicReportGenerator
from transformers import AutoImageProcessor

# Initialize FastAPI app
app = FastAPI(
    title="AI Content Forensics Suite API",
    description="API for detecting AI-generated content in images and text",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.get('api', {}).get('cors_origins', ["*"]),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model instances (loaded on startup)
image_detectors = {}
text_detectors = {}
image_forensics = None
text_forensics = None
fusion_layer = None
report_generator = None
image_processor = None


@app.on_event("startup")
async def startup_event():
    """Load models on startup"""
    global image_detectors, text_detectors, image_forensics, text_forensics
    global fusion_layer, report_generator, image_processor
    
    print("Loading models...")
    
    try:
        # Load image detectors
        if config.get('models', {}).get('image'):
            for model_type in ['vit', 'deit']:
                model_config = config['models']['image'].get(model_type)
                if model_config:
                    try:
                        detector = get_image_detector(model_type, model_config)
                        image_detectors[model_type] = detector
                        print(f"Loaded {model_type} image detector")
                    except Exception as e:
                        print(f"Warning: Could not load {model_type}: {e}")
        
        # Load text detectors
        if config.get('models', {}).get('text'):
            for model_type in ['roberta', 'deberta']:
                model_config = config['models']['text'].get(model_type)
                if model_config:
                    try:
                        detector = get_text_detector(model_type, model_config)
                        text_detectors[model_type] = detector
                        print(f"Loaded {model_type} text detector")
                    except Exception as e:
                        print(f"Warning: Could not load {model_type}: {e}")
        
        # Initialize forensics tools
        image_forensics = ImageForensics()
        text_forensics = TextForensics()
        
        # Initialize fusion layer
        fusion_config = config.get('fusion', {})
        fusion_layer = FusionLayer(
            method=fusion_config.get('method', 'calibrated_average'),
            weights=fusion_config.get('weights')
        )
        
        # Initialize report generator
        report_generator = ForensicReportGenerator(
            output_dir=str(settings.reports_dir)
        )
        
        # Initialize image processor
        image_processor = AutoImageProcessor.from_pretrained("google/vit-base-patch16-224")
        
        print("All models loaded successfully!")
        
    except Exception as e:
        print(f"Error loading models: {e}")
        raise


class AnalysisResponse(BaseModel):
    """Response model for analysis"""
    classification: str
    confidence: float
    fused_score: float
    model_results: Dict[str, Any]
    forensic_results: Dict[str, Any]
    report_id: str
    timestamp: str


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AI Content Forensics Suite API",
        "version": "1.0.0",
        "status": "active"
    }


@app.get("/api/models/status")
async def models_status():
    """Check model loading status"""
    return {
        "image_models": list(image_detectors.keys()),
        "text_models": list(text_detectors.keys()),
        "forensics_loaded": image_forensics is not None and text_forensics is not None,
        "fusion_loaded": fusion_layer is not None,
        "report_generator_loaded": report_generator is not None
    }


@app.post("/api/analyze/image", response_model=AnalysisResponse)
async def analyze_image(file: UploadFile = File(...)):
    """
    Analyze image for AI generation
    
    Args:
        file: Uploaded image file
    
    Returns:
        Analysis results
    """
    try:
        # Read image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        
        # Save temporary file
        temp_path = settings.uploads_dir / f"{uuid.uuid4()}_{file.filename}"
        image.save(temp_path)
        
        # Compute input hash
        input_hash = compute_file_hash(temp_path)
        
        # Preprocess image
        inputs = image_processor(images=image, return_tensors="pt")
        
        # Get predictions from both models
        model_results = {}
        predictions = []
        
        for model_name, detector in image_detectors.items():
            result = detector.predict(inputs['pixel_values'])
            model_results[model_name] = result
            predictions.append(result)
        
        # Forensic analysis
        forensic_results = image_forensics.analyze_image(str(temp_path))
        predictions.append({'ai_likelihood_score': forensic_results['combined_forensic_score']})
        
        # Fusion
        fused_result = fusion_layer.fuse(predictions)
        
        # Generate report
        metadata = {
            'input_hash': input_hash,
            'model_hash': 'model_hash_placeholder',
            'dataset_hash': 'dataset_hash_placeholder',
            'timestamp': get_timestamp(),
            'version': '1.0.0'
        }
        
        report_id = str(uuid.uuid4())
        report_path = report_generator.generate_report(
            analysis_results={
                'classification': fused_result['classification'],
                'confidence': fused_result['confidence'],
                'fused_score': fused_result['fused_score'],
                'content_type': 'image'
            },
            model_results=model_results,
            forensic_results=forensic_results,
            metadata=metadata,
            output_filename=f"report_{report_id}.pdf"
        )
        
        # Clean up temp file
        temp_path.unlink()
        
        return AnalysisResponse(
            classification=fused_result['classification'],
            confidence=fused_result['confidence'],
            fused_score=fused_result['fused_score'],
            model_results=model_results,
            forensic_results=forensic_results,
            report_id=report_id,
            timestamp=get_timestamp()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing image: {str(e)}")


@app.post("/api/analyze/text", response_model=AnalysisResponse)
async def analyze_text(text: str):
    """
    Analyze text for AI generation
    
    Args:
        text: Input text to analyze
    
    Returns:
        Analysis results
    """
    try:
        # Compute input hash
        input_hash = compute_data_hash(text)
        
        # Get predictions from both models
        model_results = {}
        predictions = []
        
        for model_name, detector in text_detectors.items():
            result = detector.predict(text)
            model_results[model_name] = result
            predictions.append(result)
        
        # Forensic analysis
        forensic_results = text_forensics.analyze_text(text)
        predictions.append({'ai_likelihood_score': forensic_results['combined_forensic_score']})
        
        # Fusion
        fused_result = fusion_layer.fuse(predictions)
        
        # Generate report
        metadata = {
            'input_hash': input_hash,
            'model_hash': 'model_hash_placeholder',
            'dataset_hash': 'dataset_hash_placeholder',
            'timestamp': get_timestamp(),
            'version': '1.0.0'
        }
        
        report_id = str(uuid.uuid4())
        report_path = report_generator.generate_report(
            analysis_results={
                'classification': fused_result['classification'],
                'confidence': fused_result['confidence'],
                'fused_score': fused_result['fused_score'],
                'content_type': 'text'
            },
            model_results=model_results,
            forensic_results=forensic_results,
            metadata=metadata,
            output_filename=f"report_{report_id}.pdf"
        )
        
        return AnalysisResponse(
            classification=fused_result['classification'],
            confidence=fused_result['confidence'],
            fused_score=fused_result['fused_score'],
            model_results=model_results,
            forensic_results=forensic_results,
            report_id=report_id,
            timestamp=get_timestamp()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing text: {str(e)}")


@app.get("/api/report/{report_id}")
async def download_report(report_id: str):
    """
    Download forensic report
    
    Args:
        report_id: Report UUID
    
    Returns:
        PDF file
    """
    report_path = settings.reports_dir / f"report_{report_id}.pdf"
    
    if not report_path.exists():
        raise HTTPException(status_code=404, detail="Report not found")
    
    return FileResponse(
        path=str(report_path),
        filename=f"forensic_report_{report_id}.pdf",
        media_type="application/pdf"
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
