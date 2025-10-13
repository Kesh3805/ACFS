# 🎨 ACFS Highlight & Explainability Features

## Overview

ACFS provides **visual explainability** to help users understand **why** the AI detector made its decision. This includes:

1. **🔥 Image Heatmaps** - Shows which regions of an image are AI-suspicious
2. **🎯 Text Highlights** - Shows which words/phrases indicate AI generation

---

## 🖼️ Image Heatmaps (Grad-CAM)

### What It Shows
- **Red/Yellow regions**: Areas the model focused on that indicate AI generation
- **Blue/Green regions**: Less suspicious areas
- **Intensity**: Brightness indicates strength of AI indicators

### How It Works
Uses **Gradient-weighted Class Activation Mapping (Grad-CAM)** to visualize which parts of the image contributed most to the AI detection decision.

### Technical Details
- **Method**: Grad-CAM (Gradient-weighted Class Activation Mapping)
- **Layer**: Last convolutional/normalization layer of the Vision Transformer
- **Output**: Heatmap overlay on original image
- **Implementation**: `backend/explainability/image_explainer.py`

### Example Interpretation

```
Original Image          Heatmap Overlay
┌─────────────┐        ┌─────────────┐
│             │        │  🔴 🔴 🔴   │  ← High AI indicators
│   Photo     │   →    │  🟡 🟢 🟡   │  ← Mixed signals
│             │        │  🔵 🔵 🔵   │  ← Low AI indicators
└─────────────┘        └─────────────┘
```

**What the colors mean:**
- 🔴 **Red**: Strong AI generation indicators (inconsistent lighting, unnatural textures)
- 🟡 **Yellow**: Moderate AI indicators
- 🟢 **Green/Blue**: Natural, human-like features

### Common Patterns in AI Images
- **Backgrounds**: Often show red/yellow (AI struggles with consistent backgrounds)
- **Fine details**: Hands, text, small objects show high activation
- **Faces**: Eyes and teeth may show red if unnaturally perfect
- **Textures**: Repetitive or "too smooth" textures light up red

---

## 📝 Text Highlights (Token Attributions)

### What It Shows
- **Top influential tokens**: Words that most influenced the AI detection
- **Attribution scores**: How much each word contributed (0.0 to 1.0)
- **Color coding**: Visual indicator of AI likelihood

### How It Works
Uses **Integrated Gradients** to calculate how much each token (word/subword) contributed to the final AI detection score.

### Technical Details
- **Method**: Integrated Gradients (IG) or SHAP
- **Target**: AI-generated class (class 1)
- **Baseline**: Zero embedding (all tokens masked)
- **Integration steps**: 50 steps
- **Implementation**: `backend/explainability/text_explainer.py`

### Example Output

```
Top Influential Tokens:
1. 🔴 HIGH 'synergistic' (score: 0.1842)
2. 🔴 HIGH 'paradigm' (score: 0.1523)
3. 🟡 MED 'leverage' (score: 0.0891)
4. 🟡 MED 'holistic' (score: 0.0745)
5. 🟢 LOW 'the' (score: 0.0012)
```

### Interpretation Guide

**🔴 High AI Indicators (score > 0.1):**
- Corporate jargon: "synergistic", "paradigm", "leverage"
- Overly formal: "aforementioned", "aforestated"
- Hedge words: "arguably", "potentially", "conceivably"
- Perfect grammar in unusual contexts

**🟡 Medium AI Indicators (0.05 - 0.1):**
- Transitional phrases: "in conclusion", "furthermore"
- Academic language: "correlation", "methodology"
- Passive constructions: "it was determined that"

**🟢 Low AI Indicators (< 0.05):**
- Common words: "the", "a", "is"
- Natural contractions: "don't", "can't"
- Personal pronouns: "I", "we", "my"
- Conversational language

### Common AI Writing Patterns

**Red Flags (High Scores):**
```
❌ "The synergistic paradigm shift leverages..."
❌ "In conclusion, the aforementioned data suggests..."
❌ "It is important to note that..."
❌ "Furthermore, one must consider..."
```

**Natural Writing (Low Scores):**
```
✅ "I think this shows..."
✅ "Here's what I found:"
✅ "Basically, it works like this..."
✅ "We can see from the data..."
```

---

## 🎯 Using Highlights in the Web UI

### Image Analysis
1. Upload an image
2. Click **🔍 Analyze Image**
3. Expand **🔥 AI Detection Heatmap** section
4. View the overlay showing AI-suspicious regions
5. Look for patterns:
   - Red on backgrounds → Likely AI-generated
   - Red on fine details → Check for inconsistencies
   - Mostly blue/green → More likely human-created

### Text Analysis
1. Paste or type text
2. Click **🔍 Analyze Text**
3. Expand **🎯 Important Words & Phrases** section
4. Review top 10 influential tokens
5. Check the color coding:
   - Multiple 🔴 red tokens → Strong AI indicators
   - Mix of colors → Borderline case
   - Mostly 🟢 green → More likely human-written

---

## 📊 API Usage

### Get Image Heatmap

```python
import requests
from PIL import Image
import io

# Prepare image
image = Image.open('photo.jpg')
img_bytes = io.BytesIO()
image.save(img_bytes, format='JPEG')
img_bytes.seek(0)

# Analyze
response = requests.post(
    'http://localhost:8000/api/analyze/image',
    files={'file': ('photo.jpg', img_bytes, 'image/jpeg')}
)

results = response.json()

# Get heatmap data
if 'explainability' in results:
    heatmap = results['explainability']
    print(f"Method: {heatmap['method']}")
    print(f"Status: {heatmap.get('status', 'success')}")
    
    if heatmap.get('heatmap') is not None:
        print("✅ Heatmap available!")
    else:
        print("⚠️ Heatmap not generated")
```

### Get Text Highlights

```python
import requests

text = "Your text here..."

response = requests.post(
    'http://localhost:8000/api/analyze/text',
    params={'text': text}
)

results = response.json()

# Get token attributions
if 'explainability' in results:
    expl = results['explainability']
    print(f"Method: {expl['method']}")
    
    if expl.get('token_attributions'):
        print("\nTop influential tokens:")
        for i, token_data in enumerate(expl['token_attributions'][:10], 1):
            token = token_data['token']
            score = token_data.get('attribution', 0)
            print(f"{i}. '{token}' (score: {score:.4f})")
```

---

## 🔬 Technical Implementation

### Image Explainer (`backend/explainability/image_explainer.py`)

```python
from pytorch_grad_cam import GradCAM

class ImageExplainer:
    def generate_gradcam(self, input_tensor, original_image):
        # Create Grad-CAM object
        cam = GradCAM(
            model=self.model,
            target_layers=[self.target_layer]
        )
        
        # Generate heatmap
        grayscale_cam = cam(input_tensor=input_tensor)
        
        # Overlay on original
        visualization = show_cam_on_image(
            original_image,
            grayscale_cam,
            use_rgb=True
        )
        
        return {
            'heatmap': grayscale_cam,
            'visualization': visualization
        }
```

### Text Explainer (`backend/explainability/text_explainer.py`)

```python
from captum.attr import IntegratedGradients

class TextExplainer:
    def integrated_gradients(self, text, target_class=1):
        # Tokenize
        inputs = self.tokenizer(text, return_tensors="pt")
        
        # Create IG object
        ig = IntegratedGradients(self.forward_func)
        
        # Compute attributions
        attributions = ig.attribute(
            inputs['input_ids'],
            baselines=baseline,
            n_steps=50
        )
        
        # Get token-attribution pairs
        tokens = self.tokenizer.convert_ids_to_tokens(inputs['input_ids'][0])
        
        return {
            'token_attributions': [
                {'token': t, 'attribution': float(a)}
                for t, a in zip(tokens, attributions)
            ]
        }
```

---

## 🎓 Best Practices

### For Researchers
1. **Always review highlights** - Don't rely solely on the score
2. **Look for patterns** - Multiple high-attribution tokens suggest AI
3. **Context matters** - Academic writing naturally scores higher
4. **Combine with forensics** - Use ELA, EXIF, perplexity together

### For Auditors
1. **Document findings** - Screenshots of heatmaps are evidence
2. **Check multiple methods** - Use both IG and SHAP for text
3. **Verify with forensics** - Cross-reference with EXIF/metadata
4. **Consider domain** - Technical writing may score differently

### For Developers
1. **Adjust visualization** - Modify color thresholds as needed
2. **Export heatmaps** - Save visualizations for reports
3. **Batch processing** - Process multiple items and compare
4. **Track changes** - Log attribution scores over time

---

## ⚙️ Configuration

### Adjust Heatmap Sensitivity

In `backend/explainability/image_explainer.py`:
```python
# Modify color thresholds
visualization = show_cam_on_image(
    original_image,
    grayscale_cam,
    use_rgb=True,
    colormap=cv2.COLORMAP_JET  # Try different colormaps
)
```

### Adjust Token Attribution Count

In `backend/main.py`:
```python
explainability_results = text_explainer.explain(
    model=primary_detector.model,
    tokenizer=primary_detector.tokenizer,
    text=text,
    method='integrated_gradients',
    top_k=20  # Change this number (default: 20)
)
```

---

## 🐛 Troubleshooting

### Heatmap Not Showing
**Problem**: `explainability.heatmap` is `None`

**Solutions**:
1. Check if model is loaded: `image_explainer` must be initialized
2. Verify target layer: Ensure `target_layer` is set correctly
3. Check CUDA: May fail on CPU-only systems (use `use_cuda=False`)
4. Review logs: Check backend console for error messages

### Token Attributions Empty
**Problem**: `token_attributions` list is empty

**Solutions**:
1. Check if text model loaded: `text_detectors` must have models
2. Verify tokenizer: Ensure tokenizer is available
3. Text too short: Need at least ~10 tokens for meaningful results
4. Fallback to SHAP: If IG fails, SHAP is automatically tried

### Slow Performance
**Problem**: Explainability takes too long

**Solutions**:
1. Reduce integration steps: `n_steps=25` instead of 50
2. Reduce token count: `top_k=10` instead of 20
3. Disable for batch: Skip explainability for bulk processing
4. Use GPU: Ensure CUDA is available and enabled

---

## 📈 Future Enhancements

### Planned Features
- [ ] Export heatmaps as separate images
- [ ] Interactive heatmap zoom/pan
- [ ] Highlighted text with inline color coding
- [ ] Attention visualization for transformers
- [ ] SHAP force plots for text
- [ ] Comparative heatmaps (multiple models)
- [ ] Confidence intervals on attributions

### Advanced XAI Methods
- [ ] LIME for text and images
- [ ] Layer-wise Relevance Propagation (LRP)
- [ ] Attention rollout for ViT models
- [ ] DeepLIFT for fine-grained analysis

---

## 📚 References

**Grad-CAM**:
- Paper: "Grad-CAM: Visual Explanations from Deep Networks via Gradient-based Localization" (Selvaraju et al., 2017)
- Library: `pytorch-grad-cam`

**Integrated Gradients**:
- Paper: "Axiomatic Attribution for Deep Networks" (Sundararajan et al., 2017)
- Library: `captum`

**SHAP**:
- Paper: "A Unified Approach to Interpreting Model Predictions" (Lundberg & Lee, 2017)
- Library: `shap`

---

## ✅ Summary

The highlight features provide **interpretable explanations** for AI detection:

**Images**: 🔥 Heatmaps show suspicious regions
**Text**: 🎯 Token attributions highlight AI-indicative words

These features help you:
- ✅ Understand **why** the model made its decision
- ✅ Validate results with **visual evidence**
- ✅ Identify **specific patterns** in AI-generated content
- ✅ Build **trust** in the detection system

**Try it now**: Run `python demo_highlights.py` to see examples!
