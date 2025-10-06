# ACFS API Documentation

## Base URL
```
http://localhost:8000
```

For production, replace with your domain:
```
https://api.yourdomain.com
```

---

## Authentication

Currently, the API is open (no authentication required). For production deployment, implement:
- API Key authentication
- OAuth2 with JWT tokens
- Rate limiting per API key

**Future Header:**
```
Authorization: Bearer YOUR_API_KEY
```

---

## Endpoints

### 1. Health Check

**GET** `/`

Check if API is running.

**Response:**
```json
{
  "message": "AI Content Forensics Suite API",
  "version": "1.0.0",
  "status": "active"
}
```

**Example (PowerShell):**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/"
```

---

### 2. Model Status

**GET** `/api/models/status`

Check which models are loaded and ready.

**Response:**
```json
{
  "image_models": ["vit", "deit"],
  "text_models": ["roberta", "deberta"],
  "forensics_loaded": true,
  "fusion_loaded": true,
  "report_generator_loaded": true
}
```

**Example (PowerShell):**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/models/status"
```

**Example (cURL):**
```bash
curl http://localhost:8000/api/models/status
```

---

### 3. Analyze Image

**POST** `/api/analyze/image`

Analyze an image for AI generation.

**Request:**
- **Content-Type:** `multipart/form-data`
- **Body:** 
  - `file` (required): Image file (JPG, JPEG, or PNG)

**Constraints:**
- Maximum file size: 10MB (configurable)
- Supported formats: JPG, JPEG, PNG
- Recommended size: Any (will be resized to 224x224)

**Response:**
```json
{
  "classification": "AI-Generated",
  "confidence": 0.85,
  "fused_score": 0.7234,
  "model_results": {
    "vit": {
      "human_generated": 0.2341,
      "ai_generated": 0.7659,
      "logits": [0.123, 0.876]
    },
    "deit": {
      "human_generated": 0.3012,
      "ai_generated": 0.6988,
      "logits": [0.234, 0.766]
    }
  },
  "forensic_results": {
    "ela_analysis": {
      "statistics": {
        "mean": 12.45,
        "std": 8.32,
        "min": 0.0,
        "max": 255.0,
        "median": 10.23
      },
      "anomaly_ratio": 0.0342,
      "ai_likelihood_score": 0.68
    },
    "exif_analysis": {
      "exif_data": {},
      "ai_indicators": {
        "missing_camera_info": true,
        "suspicious_software": false,
        "missing_datetime": true,
        "score": 0.6
      },
      "has_metadata": false,
      "ai_likelihood_score": 0.6
    },
    "combined_forensic_score": 0.64
  },
  "report_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "timestamp": "2025-10-03T14:32:45.123456"
}
```

**Response Fields:**
- `classification`: "AI-Generated" or "Human-Generated"
- `confidence`: Confidence level (0-1)
- `fused_score`: Combined score from all models (0-1, >0.5 = AI)
- `model_results`: Individual model predictions
- `forensic_results`: Forensic analysis details
- `report_id`: Unique ID for downloading PDF report
- `timestamp`: Analysis timestamp (ISO format)

**Example (PowerShell):**
```powershell
$imagePath = "C:\path\to\image.jpg"
$uri = "http://localhost:8000/api/analyze/image"

$form = @{
    file = Get-Item -Path $imagePath
}

Invoke-RestMethod -Uri $uri -Method Post -Form $form
```

**Example (Python):**
```python
import requests

url = "http://localhost:8000/api/analyze/image"
files = {'file': open('image.jpg', 'rb')}

response = requests.post(url, files=files)
print(response.json())
```

**Example (cURL):**
```bash
curl -X POST "http://localhost:8000/api/analyze/image" \
  -F "file=@/path/to/image.jpg"
```

---

### 4. Analyze Text

**POST** `/api/analyze/text`

Analyze text for AI generation.

**Request:**
- **Method:** POST
- **Query Parameters:**
  - `text` (required): Text to analyze (string)

**Constraints:**
- Minimum length: 10 words (recommended)
- Maximum length: 512 tokens (approx. 400 words)
- Character limit: ~2000 characters

**Response:**
```json
{
  "classification": "Human-Generated",
  "confidence": 0.72,
  "fused_score": 0.3456,
  "model_results": {
    "roberta": {
      "human_written": 0.6234,
      "ai_generated": 0.3766,
      "logits": [0.623, 0.377],
      "tokens": ["<s>", "This", "is", "a", "sample", "...</s>"]
    },
    "deberta": {
      "human_written": 0.6891,
      "ai_generated": 0.3109,
      "logits": [0.689, 0.311],
      "tokens": ["[CLS]", "This", "is", "a", "sample", "[SEP]"]
    }
  },
  "forensic_results": {
    "perplexity_analysis": {
      "perplexity": 145.67,
      "log_perplexity": 4.98,
      "ai_likelihood_score": 0.3
    },
    "stylometry_analysis": {
      "word_count": 87,
      "sentence_count": 5,
      "avg_word_length": 4.82,
      "avg_sentence_length": 17.4,
      "lexical_diversity": 0.72,
      "character_count": 456,
      "avg_chars_per_word": 4.67,
      "ai_likelihood_score": 0.45
    },
    "combined_forensic_score": 0.375
  },
  "report_id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
  "timestamp": "2025-10-03T14:35:12.654321"
}
```

**Response Fields:**
- `classification`: "AI-Generated" or "Human-Generated"
- `confidence`: Confidence level (0-1)
- `fused_score`: Combined score from all models (0-1, >0.5 = AI)
- `model_results`: Individual model predictions with tokens
- `forensic_results`: Perplexity and stylometry analysis
- `report_id`: Unique ID for downloading PDF report
- `timestamp`: Analysis timestamp (ISO format)

**Example (PowerShell):**
```powershell
$text = "Your text to analyze goes here. Make sure it's long enough for meaningful analysis."
$uri = "http://localhost:8000/api/analyze/text"

$params = @{
    text = $text
}

Invoke-RestMethod -Uri $uri -Method Post -Body $params
```

**Example (Python):**
```python
import requests

url = "http://localhost:8000/api/analyze/text"
params = {
    'text': 'Your text to analyze goes here. Make sure it is long enough for meaningful analysis.'
}

response = requests.post(url, params=params)
print(response.json())
```

**Example (cURL):**
```bash
curl -X POST "http://localhost:8000/api/analyze/text?text=Your%20text%20here"
```

---

### 5. Download Report

**GET** `/api/report/{report_id}`

Download the PDF forensic report for a previous analysis.

**Request:**
- **Method:** GET
- **Path Parameter:**
  - `report_id`: UUID from analysis response

**Response:**
- **Content-Type:** `application/pdf`
- **Binary PDF file**

**Example (PowerShell):**
```powershell
$reportId = "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
$uri = "http://localhost:8000/api/report/$reportId"
$outFile = "forensic_report.pdf"

Invoke-WebRequest -Uri $uri -OutFile $outFile
```

**Example (Python):**
```python
import requests

report_id = "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
url = f"http://localhost:8000/api/report/{report_id}"

response = requests.get(url)
with open('report.pdf', 'wb') as f:
    f.write(response.content)
```

**Example (cURL):**
```bash
curl "http://localhost:8000/api/report/a1b2c3d4-e5f6-7890-abcd-ef1234567890" \
  -o report.pdf
```

---

## Error Responses

All endpoints may return error responses:

### 400 Bad Request
```json
{
  "detail": "Invalid input format"
}
```

### 404 Not Found
```json
{
  "detail": "Report not found"
}
```

### 413 Request Entity Too Large
```json
{
  "detail": "File too large. Maximum size: 10MB"
}
```

### 422 Unprocessable Entity
```json
{
  "detail": [
    {
      "loc": ["query", "text"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Error analyzing image: Model not loaded"
}
```

---

## Rate Limiting (Future)

When implemented, rate limits will be:
- **Free tier:** 100 requests/hour
- **Premium tier:** 1000 requests/hour

Rate limit headers:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1696348800
```

---

## Interactive API Documentation

FastAPI provides automatic interactive documentation:

### Swagger UI
```
http://localhost:8000/docs
```
- Try out endpoints directly
- See request/response schemas
- Test authentication

### ReDoc
```
http://localhost:8000/redoc
```
- Alternative documentation format
- Better for reading
- Printable

---

## SDK Examples

### Python SDK (Custom)

```python
class ACFSClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def analyze_image(self, image_path):
        """Analyze an image file"""
        url = f"{self.base_url}/api/analyze/image"
        files = {'file': open(image_path, 'rb')}
        response = requests.post(url, files=files)
        return response.json()
    
    def analyze_text(self, text):
        """Analyze text"""
        url = f"{self.base_url}/api/analyze/text"
        response = requests.post(url, params={'text': text})
        return response.json()
    
    def download_report(self, report_id, output_path):
        """Download forensic report"""
        url = f"{self.base_url}/api/report/{report_id}"
        response = requests.get(url)
        with open(output_path, 'wb') as f:
            f.write(response.content)

# Usage
client = ACFSClient()
result = client.analyze_image("image.jpg")
print(f"Classification: {result['classification']}")
client.download_report(result['report_id'], "report.pdf")
```

### PowerShell Module (Custom)

```powershell
function Invoke-ACFSImageAnalysis {
    param(
        [Parameter(Mandatory=$true)]
        [string]$ImagePath,
        
        [string]$BaseUrl = "http://localhost:8000"
    )
    
    $uri = "$BaseUrl/api/analyze/image"
    $form = @{
        file = Get-Item -Path $ImagePath
    }
    
    Invoke-RestMethod -Uri $uri -Method Post -Form $form
}

function Invoke-ACFSTextAnalysis {
    param(
        [Parameter(Mandatory=$true)]
        [string]$Text,
        
        [string]$BaseUrl = "http://localhost:8000"
    )
    
    $uri = "$BaseUrl/api/analyze/text"
    Invoke-RestMethod -Uri $uri -Method Post -Body @{text=$Text}
}

# Usage
$result = Invoke-ACFSImageAnalysis -ImagePath "C:\image.jpg"
Write-Host "Classification: $($result.classification)"
```

---

## Webhook Support (Future Enhancement)

Future versions will support webhooks for async processing:

```json
POST /api/analyze/image/async
{
  "webhook_url": "https://your-domain.com/webhook",
  "file": "base64_encoded_image"
}

Response:
{
  "job_id": "uuid",
  "status": "processing"
}

Webhook callback:
POST https://your-domain.com/webhook
{
  "job_id": "uuid",
  "status": "completed",
  "results": { ... }
}
```

---

## Best Practices

1. **Reuse Connections:** Use session objects for multiple requests
2. **Handle Errors:** Always check status codes and handle exceptions
3. **Rate Limiting:** Implement client-side throttling
4. **Timeouts:** Set appropriate timeouts (image: 60s, text: 30s)
5. **Retry Logic:** Implement exponential backoff for retries
6. **Caching:** Cache results for identical inputs (use input hash)

---

## Performance Tips

1. **Batch Processing:** Group multiple analyses when possible
2. **Compress Images:** Pre-compress large images before upload
3. **Async Requests:** Use async libraries for concurrent requests
4. **Local Caching:** Cache frequently analyzed content
5. **CDN:** Use CDN for report downloads in production

---

## Security Best Practices

1. **HTTPS Only:** Always use HTTPS in production
2. **Validate Inputs:** Client-side validation before API calls
3. **Sanitize Content:** Remove sensitive data before analysis
4. **Secure Storage:** Don't store API keys in code
5. **Monitor Usage:** Track API usage for anomalies

---

## Support

For API issues:
1. Check `/api/models/status` endpoint
2. Review error messages in response
3. Check server logs in `logs/` directory
4. Verify input constraints
5. Test with interactive docs at `/docs`

---

**API Version:** 1.0.0  
**Last Updated:** October 3, 2025
