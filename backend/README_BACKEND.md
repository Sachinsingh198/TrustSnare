# Backend Documentation

## 📁 Folder Structure

```
backend/
├── model_api.py                       # Flask API server
├── enhanced_model_api_optimized.py    # Optimized API (LATEST - USE THIS)
├── enhanced_model_api_fixed.py        # Previous version
├── best_model_AdaBoost.pkl            # Trained ML model
├── gov_website_scaler_best.pkl        # Feature scaler
├── feature_columns.txt                # 13 feature names
├── auto_detected_suspicious_words.txt # 50 suspicious keywords
├── model.ipynb                        # Model training notebook
├── website_history.json               # Auto-created: check history
├── user_feedback.json                 # Auto-created: user corrections
└── README_BACKEND.md                  # Backend guide
```

## 🚀 Quick Start

### Start API Server

```powershell
# Windows
cd backend
python enhanced_model_api_optimized.py

# macOS/Linux
cd backend
python3 enhanced_model_api_optimized.py
```

Expected output:
```
GOVERNMENT WEBSITE CHECKER API - V2.1 OPTIMIZED

Model loaded successfully
Features: 13
Suspicious words: 50

Server starting on http://localhost:5000
Ready to receive requests...
```

## 🔌 API Endpoints

### 1. Check URL
```
POST http://localhost:5000/check-url

Request:
{
  "url": "https://example.com"
}

Response:
{
  "url": "https://example.com",
  "is_fake": false,
  "confidence": 0.95,
  "threat_analysis": {...},
  "recommendations": [...],
  "guidance": {...}
}
```

### 2. Submit Feedback
```
POST http://localhost:5000/feedback

Request:
{
  "url": "https://example.com",
  "verdict": "fake",
  "reason": "Actually phishing"
}

Response:
{
  "success": true,
  "message": "Feedback recorded"
}
```

### 3. Get History
```
GET http://localhost:5000/history

Response:
{
  "total_unique_websites": 42,
  "total_checks": 156,
  "fake_websites": 15,
  "safe_websites": 27,
  "history": {...}
}
```

### 4. Get Stats
```
GET http://localhost:5000/stats

Response:
{
  "total_unique_websites": 42,
  "total_checks": 156,
  "fake_websites": 15,
  "safe_websites": 27,
  "user_corrections": 5
}
```

### 5. Health Check
```
GET http://localhost:5000/health

Response:
{
  "status": "ok",
  "model_loaded": true,
  "version": "2.1",
  "optimization": "fast"
}
```

## 🤖 ML Model

### Model Type
**AdaBoost Classifier** with 13 features

### Accuracy
- **Overall:** 99.94%
- **Precision:** 100%
- **Recall:** 99.61%
- **ROC-AUC:** 1.0

### Features (13)
1. `is_gov_in` - Has .gov.in domain
2. `is_nic_in` - Has .nic.in domain
3. `url_length` - Length of URL
4. `num_dots` - Number of dots
5. `num_hyphens` - Number of hyphens
6. `has_ip_address` - Uses IP instead of domain
7. `is_https` - Uses HTTPS/SSL
8. `has_suspicious_word` - Contains suspicious word
9. `suspicious_word_count` - Count of suspicious words
10. `matches_official_domain` - Matches .gov.in/.nic.in/.mil.in
11. `external_link_ratio` - Ratio of external links
12. `null_link_ratio` - Ratio of null links
13. `num_forms` - Number of forms

### Training Data
- **Dataset:** combined-dataset.csv
- **Samples:** 16,260+
- **Fake URLs:** ~40%
- **Official URLs:** ~60%

### Suspicious Words (50)
verify, login, update, secure, account, winner, lottery, prize, congratulations, confirm, action, required, validate, authenticate, authorize, pending, suspended, urgent, alert, claim, reward, verify-account, update-account, confirm-identity, validate-information, secure-login, official-verify, government-alert, immediate-action, urgent-action, claim-reward, prize-claimed, won-lottery, account-locked, verify-identity, confirm-account, update-credentials, secure-access, authenticate-now, authorize-access, validate-credentials, verify-payment, confirm-payment, update-payment, secure-transaction, account-suspended, verify-address, confirm-address, update-address

## 📊 API Performance

- **Response Time:** <100ms
- **Whitelist Check:** 1ms
- **Model Prediction:** 50ms
- **Recommendations:** 5ms
- **Total:** ~100ms

## 🔒 Security Features

1. **Whitelist:** All .gov.in/.nic.in domains marked SAFE
2. **Rule-Based Overrides:** Known scam patterns blocked
3. **User Feedback:** Improves detection
4. **Async Operations:** Non-blocking file I/O
5. **Caching:** LRU cache for frequent checks

## 📁 Files Generated

### website_history.json
```json
{
  "https://incometax.gov.in": {
    "count": 5,
    "first_checked": "2025-11-18T10:00:00",
    "last_checked": "2025-11-18T10:30:00",
    "verdict": "official"
  }
}
```

### user_feedback.json
```json
{
  "https://fake-site.com": {
    "verdict": "fake",
    "reason": "Actually phishing",
    "corrected_at": "2025-11-18T09:15:00"
  }
}
```

## 🛠️ Troubleshooting

### API won't start
```
Error: Address already in use
Solution: Port 5000 is taken
Kill: netstat -ano | findstr :5000
      taskkill /PID <PID> /F
```

### Model not loading
```
Error: best_model_AdaBoost.pkl not found
Solution: Make sure all pickle files are in backend/ folder
```

### Slow responses
```
Issue: API responses taking >500ms
Solution: Using old version - switch to enhanced_model_api_optimized.py
```

## 📈 Optimization Techniques

1. **Fast Whitelist:** Direct domain matching
2. **Keyword Recommendations:** Pre-computed lookup map
3. **Simplified Analysis:** Reduced computation
4. **Async I/O:** Background file saving
5. **LRU Caching:** Cache recent predictions

## 🔄 API Workflow

```
Request → Whitelist Check
       → User Feedback Check
       → Model Prediction
       → Rule Overrides
       → Recommendations
       → Threat Analysis
       → Save History (async)
       → Return Response
```

## 📚 Model Training

See `model.ipynb` for full training code.

### Steps:
1. Load data
2. Feature engineering
3. Train/test split (80/20)
4. AdaBoost training
5. Hyperparameter tuning
6. Model evaluation
7. Save model

## 🌐 Official Government Domains

15+ services tracked:
- Income Tax
- Aadhaar (UIDAI)
- NREGA
- PM Awas Yojana
- EPFO
- Passport Seva
- Electoral Commission
- Indian Railways
- PAN
- CoWIN
- Ayushman Bharat
- Scholarships
- Ministry of Labour
- Indane Gas
- Bhamashah Yojana

## 🔐 Whitelist Entries

- .gov.in (all)
- .nic.in (all)
- .mil.in (all)
- .ac.in (all)
- 19+ specific domains

---

**For more details, see the main README.md**
