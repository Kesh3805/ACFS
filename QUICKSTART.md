# Quick Start Guide

## Installation

1. **Create Virtual Environment**
```powershell
python -m venv venv
.\venv\Scripts\activate
```

2. **Install Dependencies**
```powershell
pip install -r requirements.txt
```

3. **Initialize DVC (Optional)**
```powershell
dvc init
```

## Running the Application

### Option 1: Local Development

**Start Backend (Terminal 1):**
```powershell
cd backend
python main.py
# Or use uvicorn directly:
# uvicorn main:app --reload
```

**Start Frontend (Terminal 2):**
```powershell
streamlit run frontend/app.py
```

Access the application at:
- Frontend UI: http://localhost:8501
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Option 2: Docker

**Build and Run:**
```powershell
docker-compose -f docker/docker-compose.yml up --build
```

Access at the same URLs as above.

## Training Models

**Train Image Detection Models:**
```powershell
# Train ViT
python training/train_image_models.py --model vit --epochs 10

# Train DeiT
python training/train_image_models.py --model deit --epochs 10
```

**Train Text Detection Models:**
```powershell
# Train RoBERTa
python training/train_text_models.py --model roberta --epochs 5

# Train DeBERTa
python training/train_text_models.py --model deberta --epochs 5
```

**Note:** Before training, you need to:
1. Prepare your dataset of AI-generated vs human-generated content
2. Update the training scripts with your data paths
3. Configure the dataset in `data/` directory

## Testing

Run unit tests:
```powershell
pytest tests/ -v
```

Run specific test file:
```powershell
pytest tests/test_fusion_layer.py -v
```

## API Usage Examples

### Analyze Image (cURL)
```powershell
curl -X POST "http://localhost:8000/api/analyze/image" `
  -F "file=@path/to/image.jpg"
```

### Analyze Text (cURL)
```powershell
curl -X POST "http://localhost:8000/api/analyze/text?text=Your+text+here"
```

### Download Report
```powershell
curl "http://localhost:8000/api/report/{report_id}" -o report.pdf
```

## Project Structure

```
ACFS/
├── backend/              # FastAPI backend
│   ├── models/          # Detection models (ViT, DeiT, RoBERTa, DeBERTa)
│   ├── forensics/       # Forensic analysis (ELA, EXIF, perplexity)
│   ├── explainability/  # Explainability (Grad-CAM, SHAP)
│   ├── fusion/          # Fusion layer
│   ├── reporting/       # PDF report generation
│   └── main.py          # FastAPI application
├── frontend/            # Streamlit UI
│   └── app.py
├── training/            # Training scripts
│   ├── train_image_models.py
│   └── train_text_models.py
├── tests/              # Unit tests
├── config/             # Configuration files
├── docker/             # Docker configuration
├── data/               # Datasets (DVC managed)
├── models/             # Model checkpoints
└── reports/            # Generated reports
```

## Common Issues

### Issue: Models not loading
**Solution:** Ensure model checkpoints exist in `models/` directory or the models will load pre-trained weights from HuggingFace.

### Issue: CUDA/GPU not detected
**Solution:** The application works on CPU. For GPU support, ensure PyTorch CUDA is installed:
```powershell
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### Issue: Port already in use
**Solution:** Change ports in:
- Backend: `uvicorn main:app --port 8001`
- Frontend: `streamlit run app.py --server.port 8502`

## Next Steps

1. **Prepare Training Data:**
   - Collect AI-generated and human-generated images/text
   - Organize in `data/` directory
   - Configure DVC for version control

2. **Fine-tune Models:**
   - Update training scripts with your data paths
   - Run training scripts
   - Evaluate model performance

3. **Customize Configuration:**
   - Edit `config/config.yaml` for your needs
   - Adjust fusion weights
   - Configure forensic analysis parameters

4. **Deploy:**
   - Use Docker for production deployment
   - Configure SSL/HTTPS
   - Set up monitoring and logging

## Additional Resources

- [HuggingFace Transformers](https://huggingface.co/docs/transformers)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [DVC Documentation](https://dvc.org/doc)
