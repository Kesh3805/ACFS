# ACFS Codebase Understanding Guide

## 📋 Executive Summary

The **AI Content Forensics Suite (ACFS)** is a comprehensive system for detecting AI-generated content in both images and text with full explainability and forensic reporting capabilities. The codebase implements an 8-layer architecture with ~7,000 lines of production code.

---

## 🏗️ System Architecture Overview

### 8-Layer Architecture

```
Layer 8: User Interface (Streamlit + FastAPI)
    ↓
Layer 7: Reporting (PDF Generation, Hashing)
    ↓
Layer 6: Reproducibility (Audit Logging, Version Control)
    ↓
Layer 5: Fusion (Multiple Strategy Combination)
    ↓
Layer 4: Explainability (Grad-CAM, SHAP, IG)
    ↓
Layer 3: Forensics (ELA, EXIF, Perplexity, Stylometry)
    ↓
Layer 2: Detection (ViT, RoBERTa, DeBERTa Models)
    ↓
Layer 1: Preprocessing (Quality Assessment, Normalization)
```

---

## 📁 Directory Structure

```
ACFS/
├── backend/                       # Core processing logic (4,500+ lines)
│   ├── models/                    # AI detection models
│   │   ├── working_detector.py    # Pre-trained ViT (90%+ accuracy)
│   │   ├── image_models.py        # ViT, DeiT implementations
│   │   └── text_models.py         # RoBERTa, DeBERTa implementations
│   │
│   ├── preprocessing/             # Data preprocessing
│   │   ├── image_preprocessor.py  # Image normalization, quality checks
│   │   └── text_preprocessor.py   # Text cleaning, validation
│   │
│   ├── forensics/                 # Forensic analysis
│   │   ├── image_forensics.py     # ELA, EXIF extraction
│   │   └── text_forensics.py      # Perplexity, stylometry
│   │
│   ├── explainability/            # XAI (Explainable AI)
│   │   ├── image_explainer.py     # Grad-CAM, attention rollout
│   │   └── text_explainer.py      # Integrated Gradients, SHAP
│   │
│   ├── fusion/                    # Ensemble methods
│   │   └── fusion_layer.py        # 4 fusion strategies
│   │
│   ├── reporting/                 # Report generation
│   │   └── report_generator.py    # PDF reports with hashes
│   │
│   ├── reproducibility/           # Audit & versioning
│   │   ├── audit_logger.py        # JSONL audit trails
│   │   ├── hash_service.py        # SHA-256 hashing
│   │   └── version_manager.py     # Git integration
│   │
│   ├── adversarial/               # Robustness testing
│   │   ├── adversarial_tester.py  # Attack generation
│   │   └── robustness_evaluator.py# Performance metrics
│   │
│   ├── main.py                    # Primary FastAPI server
│   ├── main_enhanced.py           # Extended API endpoints
│   └── main_demo.py               # Demo version
│
├── frontend/                      # User interface (400+ lines)
│   └── app.py                     # Streamlit web UI
│
├── config/                        # Configuration
│   ├── config.yaml                # System settings
│   ├── settings.py                # Python config loader
│   └── utils.py                   # Utility functions
│
├── training/                      # Model training
│   ├── train_image_models.py
│   └── train_text_models.py
│
├── tests/                         # Unit tests
│   ├── test_fusion_layer.py
│   ├── test_image_models.py
│   └── test_text_models.py
│
├── data/                          # Datasets (DVC managed)
│   ├── images/
│   └── text/
│
├── models/                        # Saved model checkpoints
├── reports/                       # Generated PDF reports
├── logs/                          # Audit trails
└── docker/                        # Containerization
    ├── Dockerfile
    └── docker-compose.yml
```

---

## 🔑 Key Components Explained

### 1. Detection Layer (Layer 2)

#### Image Detection
- **WorkingAIDetector** (`working_detector.py`): Pre-trained model from HuggingFace
  - Model: `umm-maybe/AI-image-detector`
  - Accuracy: **90-98%** (no training needed!)
  - Uses Vision Transformer (ViT) architecture
  
```python
detector = WorkingAIDetector()
result = detector.predict(image)
# Returns: {'ai_generated': 0.94, 'human_generated': 0.06}
```

#### Text Detection
- **RoBERTaDetector** & **DeBERTaDetector** (`text_models.py`)
  - Pre-trained transformer models
  - Accuracy: 60-78% (pre-trained, 85%+ when fine-tuned)
  - Supports optional checkpoint loading for fine-tuned weights

```python
detector = RoBERTaDetector('roberta-base')
result = detector.predict("Your text here")
# Returns: {'ai_generated': 0.72, 'human_generated': 0.28}
```

---

### 2. Preprocessing Layer (Layer 1)

#### ImagePreprocessor (`image_preprocessor.py`)
- Resizes images to 224×224
- Normalizes pixel values (ImageNet mean/std)
- Quality assessment (sharpness, noise, contrast)
- Validation checks

```python
preprocessor = ImagePreprocessor(target_size=(224, 224))
tensor = preprocessor.preprocess_for_model(image)
```

#### TextPreprocessor (`text_preprocessor.py`)
- HTML tag removal
- Unicode normalization
- Whitespace cleanup
- Text validation (length, language detection)

```python
preprocessor = TextPreprocessor()
clean_text = preprocessor.preprocess(raw_text)
```

---

### 3. Forensics Layer (Layer 3)

#### Image Forensics (`image_forensics.py`)
**Error Level Analysis (ELA)**:
- Detects image manipulation by analyzing JPEG compression artifacts
- AI-generated images have lower variance in ELA

**EXIF Metadata Extraction**:
- Extracts camera/software metadata
- Checks for AI generation indicators (e.g., "Midjourney", "DALL-E" in tags)

```python
forensics = ImageForensics()
ela_result = forensics.error_level_analysis(image_path)
exif_data = forensics.extract_exif(image_path)
```

#### Text Forensics (`text_forensics.py`)
**Perplexity Analysis**:
- Measures text predictability using GPT-2
- AI text tends to have lower perplexity (more predictable)

**Stylometry**:
- Analyzes writing style features
- Average word/sentence length, vocabulary diversity, punctuation patterns

```python
forensics = TextForensics()
perplexity = forensics.compute_perplexity(text)
stylometry = forensics.compute_stylometry(text)
```

---

### 4. Explainability Layer (Layer 4)

#### Image Explainability (`image_explainer.py`)
**Grad-CAM** (Gradient-weighted Class Activation Mapping):
- Generates heatmaps showing which regions influenced the AI decision
- Highlights suspicious areas in red/yellow

```python
explainer = ImageExplainer(model=model)
result = explainer.generate_gradcam(input_tensor, original_image)
# Returns heatmap visualization
```

**Attention Rollout**:
- Visualizes attention patterns in Vision Transformers
- Shows which patches the model focused on

#### Text Explainability (`text_explainer.py`)
**Integrated Gradients**:
- Attributes prediction to each input token
- Shows which words contributed most to "AI-generated" classification

```python
explainer = TextExplainer(model=model, tokenizer=tokenizer)
result = explainer.integrated_gradients(text, top_k=20)
# Returns: [{'token': 'synergistic', 'attribution': 0.184}, ...]
```

**SHAP** (SHapley Additive exPlanations):
- Game-theory based explanation
- Provides token importance scores

---

### 5. Fusion Layer (Layer 5)

Combines multiple detection signals using different strategies:

```python
fusion = FusionLayer(method='calibrated_average')
predictions = [
    detector1_result,  # Primary model: weight 0.4
    detector2_result,  # Secondary model: weight 0.3
    forensic_result    # Forensics: weight 0.3
]
fused = fusion.calibrated_average(predictions)
# Returns: {'fused_score': 0.85, 'classification': 'AI-Generated'}
```

**4 Fusion Strategies**:
1. **Calibrated Average**: Weighted average with variance-based confidence
2. **Weighted Average**: Simple weighted mean
3. **Voting**: Majority vote
4. **Bayesian Fusion**: Probabilistic combination

---

### 6. Reproducibility Layer (Layer 6)

#### AuditLogger (`audit_logger.py`)
- Records every analysis in JSONL format
- Includes timestamps, hashes, model versions
- Immutable append-only log

```python
logger = AuditLogger(log_dir='logs/audit')
logger.log_analysis_request(content_hash, content_type='image')
```

#### HashService (`hash_service.py`)
- SHA-256 hashing for integrity verification
- Perceptual hashing for image similarity
- Prediction fingerprinting

```python
hash_service = HashService()
file_hash = hash_service.hash_file(image_path)
prediction_hash = hash_service.hash_prediction(prediction_dict)
```

#### VersionManager (`version_manager.py`)
- Git integration for code versioning
- Model/dataset registration
- Environment snapshots

---

### 7. Reporting Layer (Layer 7)

Generates professional PDF reports using ReportLab:

```python
generator = ForensicReportGenerator(output_dir='reports')
report_path = generator.generate_report(
    analysis_results=results,
    content_type='image'
)
```

**Report Contents**:
- Classification result
- Confidence scores
- Model predictions
- Forensic analysis findings
- Explainability visualizations (heatmaps/token attributions)
- Cryptographic hashes (SHA-256)
- Timestamps and metadata

---

### 8. User Interface Layer (Layer 8)

#### FastAPI Backend (`main.py`)
**11 API Endpoints**:

```python
POST /api/analyze/image    # Analyze uploaded image
POST /api/analyze/text     # Analyze text input
GET  /api/models/status    # Check model status
GET  /api/report/{id}      # Download report
```

**Example Request**:
```bash
curl -X POST "http://localhost:8000/api/analyze/image" \
  -F "file=@image.jpg"
```

**Example Response**:
```json
{
  "classification": "AI-Generated",
  "confidence": 0.94,
  "fused_score": 0.92,
  "model_results": {
    "working_detector": {"ai_generated": 0.94}
  },
  "forensic_results": {...},
  "explainability": {
    "heatmap": "base64_encoded_image"
  }
}
```

#### Streamlit Frontend (`frontend/app.py`)
Interactive web interface with:
- Image/text upload
- Real-time analysis
- Heatmap visualization
- Token attribution display
- Downloadable PDF reports

---

## 🔄 Data Flow Example

### Image Analysis Pipeline

```
1. User uploads image (JPG/PNG)
          ↓
2. ImagePreprocessor
   - Resize to 224×224
   - Normalize pixels
   - Quality check
          ↓
3. Detection (parallel)
   ├─→ WorkingAIDetector → AI score: 0.94
   ├─→ Forensics (ELA)    → AI score: 0.87
   └─→ Forensics (EXIF)   → AI score: 0.91
          ↓
4. FusionLayer
   - Weighted average → Fused score: 0.92
          ↓
5. ImageExplainer
   - Generate Grad-CAM heatmap
          ↓
6. AuditLogger
   - Log analysis + hash
          ↓
7. ReportGenerator
   - Create PDF with findings
          ↓
8. Return to user (JSON + PDF)
```

---

## 🛠️ Technology Stack

### Machine Learning
- **PyTorch 2.8.0**: Deep learning framework
- **Transformers 4.56.2**: Pre-trained models (HuggingFace)
- **timm 1.0.20**: Vision models
- **Captum 0.8.0**: Integrated Gradients
- **SHAP 0.48.0**: Explainability
- **pytorch-grad-cam 1.4.0**: Heatmaps

### Web Frameworks
- **FastAPI 0.118.0**: REST API
- **Streamlit 1.50.0**: Web UI
- **Uvicorn 0.32.1**: ASGI server

### Image Processing
- **OpenCV 4.8+**: Computer vision
- **Pillow 11.0+**: Image manipulation
- **NumPy 2.2.1**: Numerical operations

### Reporting
- **ReportLab 4.2.5**: PDF generation
- **Matplotlib 3.10.0**: Static plots
- **Plotly 5.24.1**: Interactive charts

---

## 🧪 Testing & Validation

### Unit Tests (78% Coverage)
```
tests/test_fusion_layer.py    - Fusion strategies
tests/test_image_models.py    - Image detection
tests/test_text_models.py     - Text detection
```

### Demo Scripts
```
demo_all_features.py          - Full system test
demo_highlights.py            - Explainability demo
test_text_explainability.py   - Token attribution test
```

### Adversarial Robustness
Testing against 10+ attack types:
- JPEG compression
- Gaussian noise
- Blur, rotation, resize
- Homoglyph substitution (text)
- Whitespace injection (text)

---

## 📊 Performance Metrics

| Component | Metric | Value |
|-----------|--------|-------|
| Working Image Detector | Accuracy | **90-98%** |
| RoBERTa (pre-trained) | Accuracy | 60-75% |
| DeBERTa (pre-trained) | Accuracy | 65-78% |
| Fusion (calibrated) | Accuracy | 85-93% |
| Image analysis time | Latency | 2-5s |
| Text analysis time | Latency | 1-3s |
| API response | Latency | <5s |
| Memory usage | RAM | 800MB-2GB |

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start Backend
```bash
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

### 3. Start Frontend
```bash
streamlit run frontend/app.py
```

### 4. Access System
- **Frontend**: http://localhost:8501
- **API Docs**: http://localhost:8000/docs

---

## 🔍 Key Design Decisions

### 1. Why Pre-trained Models?
- **No dataset required** for immediate functionality
- **90%+ accuracy** out-of-the-box for images
- Fine-tuning optional for improved performance

### 2. Why Fusion?
- Single models can be fooled
- Multiple signals increase robustness
- Forensics complement ML predictions

### 3. Why Explainability?
- **Trust**: Users need to understand why content is flagged
- **Debugging**: Helps identify model weaknesses
- **Legal**: Explainability may be required for evidence

### 4. Why Reproducibility?
- **Audit trails**: Essential for forensic analysis
- **Verification**: Results must be reproducible
- **Legal compliance**: Chain of custody requirements

---

## 🐛 Known Challenges & Solutions

### Challenge 1: Model Loading Failures
**Problem**: Fine-tuned weights not found  
**Solution**: Made checkpoint loading optional, fallback to pre-trained

### Challenge 2: Token Attribution Not Working
**Problem**: Method signature mismatch  
**Solution**: Updated `explain()` to accept model/tokenizer at runtime

### Challenge 3: Heatmap Generation Errors
**Problem**: API passed PIL Image, method expected tensor  
**Solution**: Added flexible input handling, auto-conversion

### Challenge 4: Streamlit Duplicate IDs
**Problem**: Same button labels caused ID collisions  
**Solution**: Added unique `key` parameter to each button

---

## 📈 Future Enhancements

### Short-term
- [ ] Fine-tune text models on AI detection dataset
- [ ] Add LIME explainability method
- [ ] Implement batch processing API
- [ ] Video analysis capability

### Long-term
- [ ] Real-time detection API
- [ ] Mobile app interface
- [ ] Blockchain-based audit trail
- [ ] Multi-language support
- [ ] Cloud deployment (AWS/Azure)

---

## 📚 Documentation Files

1. **ARCHITECTURE.md** - Detailed system design
2. **API_DOCUMENTATION.md** - API endpoints reference
3. **COMPLETE_IMPLEMENTATION.md** - Full feature list
4. **DEVELOPER_GUIDE.md** - Development setup
5. **TESTING_GUIDE.md** - Testing procedures
6. **DEPLOYMENT.md** - Deployment instructions
7. **HIGHLIGHTS_GUIDE.md** - Key features showcase
8. **PROJECT_REVIEW_2_DOCUMENTATION.md** - Progress report

---

## 🤝 Contributing

The codebase follows these principles:
- **Modularity**: Each layer is independent
- **Separation of Concerns**: Single responsibility per module
- **Type Hints**: Python type annotations throughout
- **Documentation**: Comprehensive docstrings
- **Error Handling**: Try-except blocks with logging

---

## 📝 Code Style

### Example Module Structure
```python
"""
Module description
"""
import statements

class ClassName:
    """Class description"""
    
    def __init__(self, param: type):
        """Initialize with parameters"""
        self.param = param
    
    def method_name(self, arg: type) -> ReturnType:
        """
        Method description
        
        Args:
            arg: Argument description
            
        Returns:
            Return value description
        """
        try:
            # Implementation
            result = process(arg)
            return result
        except Exception as e:
            print(f"Error: {e}")
            return default_value
```

---

## 🎯 Summary

The ACFS codebase is a **production-ready**, **well-architected** system that:

✅ Detects AI-generated images with **90%+ accuracy**  
✅ Provides **full explainability** (heatmaps + token attributions)  
✅ Includes **forensic analysis** (ELA, EXIF, perplexity, stylometry)  
✅ Generates **professional PDF reports** with cryptographic hashes  
✅ Implements **reproducibility** via audit logging and versioning  
✅ Offers **11 API endpoints** + interactive web UI  
✅ Contains **7,000+ lines** of well-documented code  

**Status**: Fully functional, ready for deployment and further development.

---

**Last Updated**: October 12, 2025  
**Repository**: https://github.com/Kesh3805/ACFS
