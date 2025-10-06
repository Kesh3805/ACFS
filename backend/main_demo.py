"""
ACFS Demo Backend - Simplified version for quick testing
This version returns mock predictions without loading heavy ML models
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
import hashlib
import json
import random
from datetime import datetime
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

app = FastAPI(title="ACFS Demo API", version="1.0.0-demo")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TextRequest(BaseModel):
    text: str

@app.on_event("startup")
async def startup_event():
    """Initialize demo mode"""
    print("=" * 60)
    print("🎭 ACFS DEMO MODE - Running without ML models")
    print("=" * 60)
    print("✅ API is ready at http://localhost:8000")
    print("📚 Docs available at http://localhost:8000/docs")
    print("=" * 60)

@app.get("/")
async def root():
    """Health check"""
    return {
        "status": "running",
        "mode": "demo",
        "message": "ACFS Demo API - Mock predictions only",
        "endpoints": {
            "docs": "/docs",
            "image_analysis": "/api/analyze/image",
            "text_analysis": "/api/analyze/text",
            "model_status": "/api/models/status"
        }
    }

@app.get("/api/models/status")
async def get_model_status():
    """Return mock model status"""
    return {
        "mode": "demo",
        "models": {
            "vit": {"status": "mock", "loaded": True},
            "deit": {"status": "mock", "loaded": True},
            "roberta": {"status": "mock", "loaded": True},
            "deberta": {"status": "mock", "loaded": True}
        },
        "message": "Running in demo mode with mock predictions"
    }

@app.post("/api/analyze/image")
async def analyze_image(file: UploadFile = File(...)):
    """Analyze image with mock predictions"""
    try:
        # Read file
        contents = await file.read()
        
        # Generate mock hash
        file_hash = hashlib.sha256(contents).hexdigest()
        
        # Generate deterministic but varying results based on hash
        random.seed(int(file_hash[:8], 16))
        
        # Mock predictions
        ai_prob = random.uniform(0.3, 0.95)
        vit_score = ai_prob + random.uniform(-0.15, 0.15)
        deit_score = ai_prob + random.uniform(-0.15, 0.15)
        
        vit_score = max(0.0, min(1.0, vit_score))
        deit_score = max(0.0, min(1.0, deit_score))
        
        # Mock forensics
        ela_score = random.uniform(0.2, 0.8)
        has_exif = random.choice([True, False])
        
        result = {
            "classification": "AI-Generated" if ai_prob > 0.5 else "Human-Created",
            "confidence": float(ai_prob),
            "final_score": float(ai_prob),
            "models": {
                "vit": {
                    "prediction": "AI-Generated" if vit_score > 0.5 else "Human-Created",
                    "confidence": float(vit_score),
                    "ai_probability": float(vit_score)
                },
                "deit": {
                    "prediction": "AI-Generated" if deit_score > 0.5 else "Human-Created",
                    "confidence": float(deit_score),
                    "ai_probability": float(deit_score)
                }
            },
            "forensics": {
                "ela": {
                    "ai_likelihood": float(ela_score),
                    "anomaly_score": float(ela_score),
                    "details": "Mock ELA analysis"
                },
                "exif": {
                    "has_metadata": has_exif,
                    "ai_indicators": random.choice([
                        ["Missing camera info"],
                        ["Suspicious software tag"],
                        []
                    ]),
                    "metadata": {
                        "DateTime": datetime.now().strftime("%Y:%m:%d %H:%M:%S")
                    } if has_exif else {}
                }
            },
            "explainability": {
                "method": "mock_gradcam",
                "description": "Mock visualization - install full version for real explanations"
            },
            "metadata": {
                "filename": file.filename,
                "size_bytes": len(contents),
                "hash": file_hash,
                "timestamp": datetime.now().isoformat(),
                "mode": "demo"
            }
        }
        
        return JSONResponse(content=result)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.post("/api/analyze/text")
async def analyze_text(request: TextRequest):
    """Analyze text with mock predictions"""
    try:
        text = request.text
        
        if len(text) < 10:
            raise HTTPException(status_code=400, detail="Text must be at least 10 characters")
        
        # Generate mock hash
        text_hash = hashlib.sha256(text.encode()).hexdigest()
        
        # Generate deterministic results
        random.seed(int(text_hash[:8], 16))
        
        # Mock predictions
        ai_prob = random.uniform(0.3, 0.95)
        roberta_score = ai_prob + random.uniform(-0.15, 0.15)
        deberta_score = ai_prob + random.uniform(-0.15, 0.15)
        
        roberta_score = max(0.0, min(1.0, roberta_score))
        deberta_score = max(0.0, min(1.0, deberta_score))
        
        # Mock forensics
        perplexity = random.uniform(15, 150)
        avg_word_len = sum(len(w) for w in text.split()) / max(len(text.split()), 1)
        
        result = {
            "classification": "AI-Generated" if ai_prob > 0.5 else "Human-Written",
            "confidence": float(ai_prob),
            "final_score": float(ai_prob),
            "models": {
                "roberta": {
                    "prediction": "AI-Generated" if roberta_score > 0.5 else "Human-Written",
                    "confidence": float(roberta_score),
                    "ai_probability": float(roberta_score)
                },
                "deberta": {
                    "prediction": "AI-Generated" if deberta_score > 0.5 else "Human-Written",
                    "confidence": float(deberta_score),
                    "ai_probability": float(deberta_score)
                }
            },
            "forensics": {
                "perplexity": {
                    "value": float(perplexity),
                    "ai_score": float(1.0 / (1 + perplexity / 50)),
                    "interpretation": "Lower perplexity suggests AI generation"
                },
                "stylometry": {
                    "avg_word_length": float(avg_word_len),
                    "avg_sentence_length": float(len(text.split()) / max(text.count('.'), 1)),
                    "lexical_diversity": random.uniform(0.3, 0.8),
                    "ai_score": random.uniform(0.3, 0.7)
                }
            },
            "explainability": {
                "method": "mock_attribution",
                "top_tokens": [
                    {"token": word, "score": random.uniform(0.1, 0.9)}
                    for word in text.split()[:5]
                ],
                "description": "Mock token attribution - install full version for real explanations"
            },
            "metadata": {
                "text_length": len(text),
                "word_count": len(text.split()),
                "hash": text_hash,
                "timestamp": datetime.now().isoformat(),
                "mode": "demo"
            }
        }
        
        return JSONResponse(content=result)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
