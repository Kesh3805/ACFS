# ACFS System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                               │
│  ┌──────────────────┐              ┌──────────────────────────┐    │
│  │  Streamlit UI    │              │   External Clients       │    │
│  │  (Port 8501)     │              │   (Python/cURL/etc.)     │    │
│  └────────┬─────────┘              └────────┬─────────────────┘    │
└───────────┼────────────────────────────────┼──────────────────────┘
            │                                 │
            └────────────┬────────────────────┘
                         │ HTTP/REST
                         ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      FASTAPI BACKEND (Port 8000)                     │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                      API Endpoints                            │  │
│  │  /api/analyze/image  │  /api/analyze/text  │  /api/report    │  │
│  └──────────────┬──────────────────┬──────────────────┬──────────  │
└─────────────────┼──────────────────┼──────────────────┼─────────────┘
                  │                  │                  │
        ┌─────────▼─────────┐  ┌────▼─────┐  ┌────────▼────────┐
        │                   │  │          │  │                 │
        ▼                   ▼  ▼          ▼  ▼                 ▼
┌───────────────┐   ┌──────────────┐   ┌─────────────┐   ┌──────────┐
│ Detection     │   │  Forensic    │   │ Explainability│   │ Fusion   │
│ Layer         │   │  Analysis    │   │ Layer       │   │ Layer    │
├───────────────┤   ├──────────────┤   ├─────────────┤   ├──────────┤
│ • ViT         │   │ Image:       │   │ Images:     │   │ Combines │
│ • DeiT        │   │  - ELA       │   │  - GradCAM  │   │ signals  │
│ • RoBERTa     │   │  - EXIF      │   │  - Attn     │   │ with     │
│ • DeBERTa     │   │ Text:        │   │ Text:       │   │ weights  │
│               │   │  - Perplexity│   │  - IG       │   │          │
│               │   │  - Stylometry│   │  - SHAP     │   │          │
└───────┬───────┘   └──────┬───────┘   └──────┬──────┘   └────┬─────┘
        │                  │                   │                │
        └──────────────────┴───────────────────┴────────────────┘
                                    │
                                    ▼
                        ┌───────────────────────┐
                        │  Reporting Layer      │
                        │  (ReportLab PDF)      │
                        └───────────────────────┘
                                    │
                                    ▼
                        ┌───────────────────────┐
                        │ Reproducibility       │
                        │ (SHA256 Hashing)      │
                        └───────────────────────┘
```

## Data Flow

### Image Analysis Pipeline

```
Upload Image (JPG/PNG)
        │
        ▼
┌───────────────────┐
│ Image Processor   │ ──► Resize to 224x224
│ (HuggingFace)     │     Normalize
└────────┬──────────┘
         │
         ├──────────────────────┬──────────────────┐
         ▼                      ▼                  ▼
┌────────────────┐     ┌────────────────┐  ┌─────────────┐
│ ViT Model      │     │ DeiT Model     │  │ Forensics   │
│ Prediction     │     │ Prediction     │  │ • ELA       │
│ • AI Score     │     │ • AI Score     │  │ • EXIF      │
│ • Human Score  │     │ • Human Score  │  │ • Score     │
└────────┬───────┘     └────────┬───────┘  └──────┬──────┘
         │                      │                  │
         └──────────────────────┴──────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │ Fusion Layer    │
                       │ • Weighted Avg  │
                       │ • Confidence    │
                       └────────┬────────┘
                                │
         ┌──────────────────────┴─────────────────┐
         ▼                                        ▼
┌─────────────────┐                    ┌──────────────────┐
│ Explainability  │                    │ Report Generator │
│ • Grad-CAM      │                    │ • Classification │
│ • Heatmap       │                    │ • Scores         │
└─────────────────┘                    │ • Forensics      │
                                       │ • Metadata       │
                                       │ • Hashes         │
                                       └──────────────────┘
```

### Text Analysis Pipeline

```
Input Text
    │
    ▼
┌───────────────────┐
│ Tokenizer         │ ──► Tokenize (max 512 tokens)
│ (HuggingFace)     │     Add special tokens
└────────┬──────────┘
         │
         ├──────────────────────┬──────────────────┐
         ▼                      ▼                  ▼
┌────────────────┐     ┌────────────────┐  ┌─────────────┐
│ RoBERTa Model  │     │ DeBERTa Model  │  │ Forensics   │
│ Prediction     │     │ Prediction     │  │ • Perplexity│
│ • AI Score     │     │ • AI Score     │  │ • Stylometry│
│ • Human Score  │     │ • Human Score  │  │ • Score     │
└────────┬───────┘     └────────┬───────┘  └──────┬──────┘
         │                      │                  │
         └──────────────────────┴──────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │ Fusion Layer    │
                       │ • Weighted Avg  │
                       │ • Confidence    │
                       └────────┬────────┘
                                │
         ┌──────────────────────┴─────────────────┐
         ▼                                        ▼
┌─────────────────┐                    ┌──────────────────┐
│ Explainability  │                    │ Report Generator │
│ • Integrated    │                    │ • Classification │
│   Gradients     │                    │ • Scores         │
│ • Token Scores  │                    │ • Forensics      │
└─────────────────┘                    │ • Metadata       │
                                       │ • Hashes         │
                                       └──────────────────┘
```

## Component Interactions

```
┌─────────────┐
│   Config    │◄─────┐
│   Loader    │      │
└──────┬──────┘      │
       │             │
       ▼             │
┌─────────────┐      │
│   Models    │      │ Load
│  (PyTorch)  │      │ Settings
└──────┬──────┘      │
       │             │
       ▼             │
┌─────────────┐      │
│  Forensics  │      │
│   Tools     │──────┘
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Fusion    │
│   Layer     │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Reporting  │
└─────────────┘
```

## Deployment Architecture

### Docker Deployment

```
┌───────────────────────────────────────────────────────┐
│                    Docker Host                         │
│                                                        │
│  ┌─────────────────────┐  ┌─────────────────────┐   │
│  │ acfs-backend        │  │ acfs-frontend       │   │
│  │ Container           │  │ Container           │   │
│  │                     │  │                     │   │
│  │ FastAPI:8000        │  │ Streamlit:8501      │   │
│  │ Uvicorn Server      │  │                     │   │
│  └──────────┬──────────┘  └──────────┬──────────┘   │
│             │                        │               │
│  ┌──────────┴────────────────────────┴──────────┐   │
│  │         acfs-network (Bridge)                │   │
│  └──────────────────────────────────────────────┘   │
│                                                       │
│  ┌────────────────────────────────────────────────┐ │
│  │              Shared Volumes                    │ │
│  │  • models-data                                 │ │
│  │  • reports-data                                │ │
│  │  • uploads-data                                │ │
│  └────────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────────┘
```

### Production Deployment (Recommended)

```
┌──────────────────────────────────────────────────┐
│                Load Balancer                      │
│                 (nginx/ALB)                       │
└────────────┬─────────────────────┬────────────────┘
             │                     │
    ┌────────▼─────────┐  ┌───────▼─────────┐
    │  Backend Pod 1   │  │  Backend Pod 2  │
    │  (FastAPI)       │  │  (FastAPI)      │
    └────────┬─────────┘  └───────┬─────────┘
             │                     │
             └──────────┬──────────┘
                        │
            ┌───────────▼───────────┐
            │   Shared Storage      │
            │   (S3/NFS)            │
            │   • Models            │
            │   • Reports           │
            └───────────────────────┘
```

## Security Layers

```
┌─────────────────────────────────────────────┐
│              Security Boundary               │
│                                              │
│  ┌────────────────────────────────────────┐ │
│  │ 1. Input Validation                    │ │
│  │    • File type checking                │ │
│  │    • Size limits                       │ │
│  │    • Content sanitization              │ │
│  └────────────────────────────────────────┘ │
│                                              │
│  ┌────────────────────────────────────────┐ │
│  │ 2. Authentication (Future)             │ │
│  │    • API Keys                          │ │
│  │    • OAuth2                            │ │
│  │    • JWT Tokens                        │ │
│  └────────────────────────────────────────┘ │
│                                              │
│  ┌────────────────────────────────────────┐ │
│  │ 3. Rate Limiting                       │ │
│  │    • Request throttling                │ │
│  │    • IP-based limits                   │ │
│  └────────────────────────────────────────┘ │
│                                              │
│  ┌────────────────────────────────────────┐ │
│  │ 4. CORS & HTTPS                        │ │
│  │    • Allowed origins                   │ │
│  │    • SSL/TLS encryption                │ │
│  └────────────────────────────────────────┘ │
└─────────────────────────────────────────────┘
```

## Reproducibility Framework

```
┌──────────────────────────────────────────────┐
│         Reproducibility Components            │
│                                               │
│  Input ──► SHA256 ──► Hash Stored in Report  │
│  Model ──► SHA256 ──► Hash Stored in Report  │
│  Data  ──► DVC    ──► Version Tracked        │
│  Time  ──► ISO    ──► Timestamp Logged       │
│  Env   ──► Docker ──► Containerized          │
│                                               │
│  Result: Fully Reproducible Analysis         │
└──────────────────────────────────────────────┘
```

This architecture ensures:
✓ Modularity - Each component is independent
✓ Scalability - Can add more detection models easily
✓ Reliability - Multiple detection signals combined
✓ Transparency - Full explainability at each layer
✓ Reproducibility - Complete audit trail
✓ Deployability - Docker-ready with orchestration
