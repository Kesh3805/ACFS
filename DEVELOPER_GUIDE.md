# AI Content Forensics Suite - Development Guide

## Architecture Overview

The ACFS system is built with a modular architecture consisting of:

### 1. Detection Layer
- **Image Detection**: ViT and DeiT models for binary classification
- **Text Detection**: RoBERTa and DeBERTa models for binary classification
- Models are fine-tuned on AI-generated vs human-generated content

### 2. Forensic Analysis Layer
- **Image Forensics**:
  - Error Level Analysis (ELA): Detects compression artifacts
  - EXIF Metadata: Checks for camera/software signatures
- **Text Forensics**:
  - Perplexity Analysis: Measures text predictability
  - Stylometry: Analyzes writing style features

### 3. Explainability Layer
- **Image Explainability**:
  - Grad-CAM: Gradient-based class activation mapping
  - Attention Rollout: Visualizes transformer attention
- **Text Explainability**:
  - Integrated Gradients: Token-level attribution
  - SHAP: Shapley Additive Explanations

### 4. Fusion Layer
- Combines multiple detection signals using:
  - Calibrated probability averaging
  - Weighted averaging
  - Majority voting
- Provides confidence estimation based on agreement

### 5. Reporting Layer
- Generates PDF forensic reports with:
  - Classification results
  - Model outputs
  - Forensic analysis
  - Explainability visualizations
  - Reproducibility metadata (hashes, timestamps)

## Model Training

### Data Preparation

1. **Image Dataset Structure**:
```
data/
├── images/
│   ├── train/
│   │   ├── ai_generated/    # AI-generated images
│   │   └── human_created/   # Human-created images
│   └── val/
│       ├── ai_generated/
│       └── human_created/
```

2. **Text Dataset Structure**:
```
data/
├── text/
│   ├── train.csv  # Columns: text, label (0=human, 1=ai)
│   └── val.csv
```

### Training Pipeline

1. **Update Training Scripts**:
   - Modify `training/train_image_models.py` to load your image dataset
   - Modify `training/train_text_models.py` to load your text dataset

2. **Configure Hyperparameters**:
   - Edit `config/config.yaml` under `training` section
   - Adjust batch size, learning rate, epochs

3. **Run Training**:
```powershell
python training/train_image_models.py --model vit --epochs 10 --batch-size 32
python training/train_text_models.py --model roberta --epochs 5 --batch-size 16
```

4. **Evaluate Models**:
   - Check logs in `logs/` directory
   - Review metrics in saved metadata JSON files

## Adding Custom Models

### 1. Create Model Class

```python
# backend/models/custom_model.py
from backend.models.image_models import ImageDetectionModel

class CustomDetector(ImageDetectionModel):
    def load_model(self):
        # Load your custom model
        pass
    
    def predict(self, inputs):
        # Implement prediction logic
        pass
```

### 2. Register in Factory

```python
# backend/models/image_models.py
def get_image_detector(model_type, model_config):
    if model_type == 'custom':
        return CustomDetector(...)
```

### 3. Update Configuration

```yaml
# config/config.yaml
models:
  image:
    custom:
      name: "your-model-name"
      checkpoint_path: "models/custom_model.pth"
```

## API Development

### Adding New Endpoints

```python
# backend/main.py
@app.post("/api/analyze/batch")
async def analyze_batch(files: List[UploadFile]):
    # Implement batch analysis
    results = []
    for file in files:
        result = await analyze_image(file)
        results.append(result)
    return results
```

### Custom Response Models

```python
from pydantic import BaseModel

class CustomResponse(BaseModel):
    custom_field: str
    analysis: AnalysisResponse
```

## Frontend Customization

### Adding New Visualizations

```python
# frontend/app.py
import plotly.graph_objects as go

def create_custom_chart(data):
    fig = go.Figure(...)
    return fig

# Use in Streamlit
st.plotly_chart(create_custom_chart(results))
```

### Custom Themes

```python
# frontend/app.py
st.markdown("""
<style>
    .custom-class {
        /* Your CSS */
    }
</style>
""", unsafe_allow_html=True)
```

## Forensic Analysis Customization

### Custom Forensic Check

```python
# backend/forensics/custom_forensics.py
class CustomForensics:
    def analyze(self, input_data):
        # Implement custom forensic analysis
        return {
            'custom_metric': value,
            'ai_likelihood_score': score
        }
```

### Integration

```python
# backend/main.py
custom_forensics = CustomForensics()
custom_result = custom_forensics.analyze(data)
predictions.append(custom_result)
```

## Reproducibility Best Practices

### 1. Model Versioning
- Use DVC to track model versions
- Save model metadata with each checkpoint
- Include training configuration in metadata

### 2. Dataset Versioning
```powershell
dvc add data/images
dvc add data/text
dvc push
```

### 3. Experiment Tracking
- Log all hyperparameters
- Save training metrics
- Track model performance over time

### 4. Report Hashing
- All reports include SHA256 hashes
- Input hash, model hash, dataset hash
- Enables verification and reproduction

## Performance Optimization

### 1. Model Optimization
```python
# Convert model to TorchScript
traced_model = torch.jit.trace(model, example_input)
traced_model.save("model_traced.pt")

# Use mixed precision
from torch.cuda.amp import autocast
with autocast():
    outputs = model(inputs)
```

### 2. Batch Processing
```python
# Process multiple inputs at once
batch_inputs = torch.stack([input1, input2, input3])
batch_outputs = model(batch_inputs)
```

### 3. Caching
```python
# Cache model predictions
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_predict(input_hash):
    return model.predict(input_data)
```

## Testing

### Unit Tests
```powershell
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=backend --cov-report=html
```

### Integration Tests
```python
# tests/test_integration.py
def test_end_to_end_image_analysis():
    # Upload image
    # Analyze
    # Check results
    # Download report
    pass
```

### Performance Tests
```python
import time

def test_inference_speed():
    start = time.time()
    result = model.predict(input)
    duration = time.time() - start
    assert duration < 1.0  # Should complete in < 1 second
```

## Deployment

### Production Considerations

1. **Environment Variables**:
```powershell
# .env
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO
```

2. **Scaling**:
   - Use gunicorn/uvicorn workers
   - Implement request queuing
   - Add load balancing

3. **Monitoring**:
   - Add logging middleware
   - Track API metrics
   - Monitor model performance

4. **Security**:
   - Add authentication
   - Rate limiting
   - Input validation
   - HTTPS/SSL

## Troubleshooting

### Common Errors

1. **Out of Memory**:
   - Reduce batch size
   - Use gradient accumulation
   - Enable mixed precision

2. **Model Loading Issues**:
   - Check checkpoint paths
   - Verify model compatibility
   - Clear cache and reload

3. **API Connection Issues**:
   - Check firewall settings
   - Verify port availability
   - Check CORS configuration

## Contributing

When contributing to ACFS:
1. Follow PEP 8 style guide
2. Add unit tests for new features
3. Update documentation
4. Use type hints
5. Write descriptive commit messages

## Resources

- [PyTorch Documentation](https://pytorch.org/docs/)
- [Transformers Documentation](https://huggingface.co/docs/transformers)
- [Captum Tutorials](https://captum.ai/tutorials/)
- [ReportLab User Guide](https://www.reportlab.com/documentation/)
