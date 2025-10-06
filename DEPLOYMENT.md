# ACFS Deployment Guide

## 🚀 Complete Deployment Instructions

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- Git (for version control)
- Docker (optional, for containerized deployment)
- 8GB+ RAM recommended
- CUDA-capable GPU (optional, but recommended for faster inference)

---

## 📋 Step-by-Step Setup

### Step 1: Clone/Setup Project

```powershell
# If you received this as a zip, extract it
# Navigate to the ACFS directory
cd C:\Users\user\Desktop\ACFS
```

### Step 2: Create Virtual Environment

```powershell
# Create virtual environment
python -m venv venv

# Activate it (Windows PowerShell)
.\venv\Scripts\activate

# You should see (venv) in your terminal prompt
```

### Step 3: Install Dependencies

```powershell
# Upgrade pip
python -m pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt

# This will take 5-10 minutes depending on your internet speed
```

### Step 4: Run Setup Script

```powershell
# Run the automated setup
python setup.py

# When prompted "Download sample models? (y/n):", type 'y' and press Enter
# This will download pre-trained models (may take 10-15 minutes)
```

### Step 5: Verify Installation

```powershell
# Check if models were downloaded
dir models

# You should see:
# - vit_finetuned.pth
# - deit_finetuned.pth
# - roberta_finetuned.pth
# - deberta_finetuned.pth
```

---

## 🏃 Running the Application

### Method 1: Local Development (Recommended for Testing)

**Terminal 1 - Backend:**
```powershell
# Make sure virtual environment is activated
.\venv\Scripts\activate

# Navigate to backend
cd backend

# Start FastAPI server
python main.py

# You should see: "Application startup complete"
# API will be available at http://localhost:8000
```

**Terminal 2 - Frontend (Open a NEW terminal):**
```powershell
# Activate virtual environment
.\venv\Scripts\activate

# Start Streamlit
streamlit run frontend/app.py

# Browser should automatically open to http://localhost:8501
# If not, manually navigate to that URL
```

### Method 2: Docker Deployment (Production-Ready)

```powershell
# Build and start containers
docker-compose -f docker/docker-compose.yml up --build

# Access:
# - Frontend: http://localhost:8501
# - Backend: http://localhost:8000
# - API Docs: http://localhost:8000/docs

# To stop:
# Press Ctrl+C, then run:
docker-compose -f docker/docker-compose.yml down
```

---

## 🧪 Testing the Application

### Test 1: Check API Status

1. Open browser to http://localhost:8000/docs
2. You should see the FastAPI interactive documentation
3. Try the `/api/models/status` endpoint
4. Click "Try it out" → "Execute"
5. You should see a JSON response with loaded models

### Test 2: Analyze Sample Image

**Option A - Via Streamlit UI:**
1. Go to http://localhost:8501
2. Click "Image Analysis" tab
3. Upload any image (JPG or PNG)
4. Click "🔍 Analyze Image"
5. Wait for results (10-30 seconds)
6. View classification, confidence, and forensic analysis

**Option B - Via API (PowerShell):**
```powershell
# Prepare test image
$imagePath = "C:\path\to\your\image.jpg"

# Call API
$uri = "http://localhost:8000/api/analyze/image"
$response = Invoke-RestMethod -Uri $uri -Method Post -InFile $imagePath -ContentType "multipart/form-data"

# View results
$response | ConvertTo-Json -Depth 10
```

### Test 3: Analyze Sample Text

**Via Streamlit UI:**
1. Go to http://localhost:8501
2. Click "Text Analysis" tab
3. Paste or type any text (minimum 10 words)
4. Click "🔍 Analyze Text"
5. Wait for results (5-15 seconds)
6. View classification and forensic analysis

---

## 📊 Understanding Results

### Classification Output

- **AI-Generated**: Content is likely created by AI (score > 0.5)
- **Human-Generated**: Content is likely created by humans (score < 0.5)
- **Confidence**: How certain the system is (0-100%)
- **Fused Score**: Combined score from all detection methods (0-1)

### Model Results

Each model (ViT, DeiT, RoBERTa, DeBERTa) provides:
- **AI Score**: Probability of AI generation
- **Human Score**: Probability of human creation
- Scores sum to 1.0

### Forensic Analysis

**For Images:**
- **ELA (Error Level Analysis)**: Detects compression artifacts
- **EXIF Metadata**: Camera/software information
- **Anomaly Ratio**: Unusual patterns in the image

**For Text:**
- **Perplexity**: Text predictability measure
- **Stylometry**: Writing style characteristics
  - Word count, sentence length
  - Lexical diversity
  - Character patterns

### Report Generation

- Click "Download Forensic Report" to get a PDF
- Report includes:
  - Full analysis results
  - Explainability visualizations
  - Reproducibility hashes
  - Timestamp and metadata

---

## 🎯 Training Your Own Models

### Prepare Training Data

**For Images:**
```
data/images/
├── train/
│   ├── ai_generated/      # Put AI-generated images here
│   │   ├── img001.jpg
│   │   ├── img002.jpg
│   │   └── ...
│   └── human_created/     # Put human-created images here
│       ├── img001.jpg
│       ├── img002.jpg
│       └── ...
└── val/
    ├── ai_generated/
    └── human_created/
```

**For Text:**
Create CSV files in `data/text/`:
```csv
text,label
"This is AI-generated text...",1
"This is human-written text...",0
```

### Train Models

```powershell
# Train ViT image model
python training/train_image_models.py --model vit --epochs 10 --batch-size 32

# Train RoBERTa text model
python training/train_text_models.py --model roberta --epochs 5 --batch-size 16

# Monitor training in logs/
```

### Evaluate Performance

After training, check:
- `models/vit_metadata.json` - Training metrics
- `models/roberta_metadata.json` - Training metrics
- Logs in `logs/` directory

---

## 🔧 Troubleshooting

### Problem: "Module not found" errors

**Solution:**
```powershell
# Ensure virtual environment is activated
.\venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt
```

### Problem: "Port 8000 already in use"

**Solution:**
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F

# Or use different port
uvicorn backend.main:app --port 8001
```

### Problem: "CUDA out of memory"

**Solution:**
```powershell
# The system works on CPU - GPU is optional
# If using GPU and getting OOM errors:
# 1. Reduce batch size in config.yaml
# 2. Use CPU instead:
#    Set CUDA_VISIBLE_DEVICES="" in environment
```

### Problem: Backend won't start

**Solution:**
```powershell
# Check Python version
python --version  # Should be 3.10+

# Check if all dependencies installed
pip list | findstr torch
pip list | findstr transformers
pip list | findstr fastapi

# Try running with verbose logging
cd backend
uvicorn main:app --log-level debug
```

### Problem: Models take too long to load

**Solution:**
- First startup takes 5-10 minutes to download models from HuggingFace
- Subsequent startups are much faster (30-60 seconds)
- Consider using the provided model checkpoints to skip downloads

---

## 📈 Performance Optimization

### For Faster Inference

1. **Use GPU:**
   ```powershell
   # Install CUDA-enabled PyTorch
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
   ```

2. **Reduce Model Size:**
   - Use quantized models
   - Use smaller variants (e.g., DeiT-Tiny instead of DeiT-Small)

3. **Batch Processing:**
   - Analyze multiple images/texts at once
   - Modify API to accept batches

### For Production Deployment

1. **Use Gunicorn:**
   ```powershell
   pip install gunicorn
   gunicorn backend.main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

2. **Enable Caching:**
   - Cache model predictions
   - Use Redis for distributed caching

3. **Load Balancing:**
   - Deploy multiple backend instances
   - Use nginx as reverse proxy

---

## 🔒 Security Considerations

### For Production Use

1. **Add Authentication:**
   - Implement API key authentication
   - Use OAuth2 for user management

2. **Input Validation:**
   - Limit file sizes (configured in config.yaml)
   - Validate file types
   - Sanitize text inputs

3. **Rate Limiting:**
   ```python
   from slowapi import Limiter
   limiter = Limiter(key_func=get_remote_address)
   app.state.limiter = limiter
   ```

4. **HTTPS:**
   - Use SSL certificates
   - Configure reverse proxy (nginx)

---

## 📝 Next Steps

1. **Collect Training Data:**
   - Gather diverse AI-generated samples
   - Collect corresponding human-created content
   - Aim for balanced dataset (50/50 split)

2. **Fine-tune Models:**
   - Train on your specific use case
   - Evaluate on held-out test set
   - Iterate and improve

3. **Customize Forensic Analysis:**
   - Add domain-specific checks
   - Adjust fusion layer weights
   - Implement custom explainability

4. **Deploy to Production:**
   - Use Docker for consistency
   - Set up monitoring and logging
   - Implement CI/CD pipeline

5. **Integrate with Existing Systems:**
   - Use API endpoints
   - Build custom clients
   - Create automation workflows

---

## 📚 Additional Resources

- **Documentation:** See README.md, QUICKSTART.md, DEVELOPER_GUIDE.md
- **API Reference:** http://localhost:8000/docs (when running)
- **Issues & Support:** Check logs in `logs/` directory
- **Model Hub:** https://huggingface.co/models
- **Community Forums:** PyTorch, HuggingFace, FastAPI communities

---

## ✅ Deployment Checklist

- [ ] Python 3.10+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed from requirements.txt
- [ ] Setup script completed successfully
- [ ] Model checkpoints present in models/
- [ ] Backend starts without errors
- [ ] Frontend accessible in browser
- [ ] Sample analysis completed successfully
- [ ] Reports generated correctly
- [ ] Tests passing (optional: run pytest)

---

**Congratulations! Your AI Content Forensics Suite is now ready to use! 🎉**

For questions or issues, refer to the troubleshooting section above or check the developer guide.
