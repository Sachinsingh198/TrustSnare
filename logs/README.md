# 📊 Logs Folder

This folder stores application logs for debugging and monitoring.

## 📁 Folder Contents

### api.log
**API Server Logs**
- Server startup/shutdown
- Request/response logging
- Error messages
- Performance metrics
- Model loading info

Example:
```
[2025-11-18 10:00:00] INFO: GOVERNMENT WEBSITE CHECKER API - V2.1 OPTIMIZED
[2025-11-18 10:00:00] INFO: Model loaded successfully
[2025-11-18 10:00:05] POST /check-url - https://example.com
[2025-11-18 10:00:05] Response: SAFE (95ms)
[2025-11-18 10:00:10] POST /feedback - https://phishing.com marked FAKE
```

### dashboard.log
**Streamlit Dashboard Logs**
- Page loads
- User interactions
- Page navigation
- Errors/warnings
- Session info

Example:
```
[2025-11-18 10:10:00] INFO: Dashboard started on http://localhost:8501
[2025-11-18 10:10:05] Page loaded: Home
[2025-11-18 10:10:15] Page changed to: Check URL
[2025-11-18 10:10:20] URL checked: https://example.com
[2025-11-18 10:10:21] Result: SAFE
```

### extension.log
**Chrome Extension Logs**
- URL detection events
- API calls
- Page blocks
- Badge updates
- Extension errors

Example:
```
[2025-11-18 10:05:00] URL detected: https://example.com
[2025-11-18 10:05:01] API call: check-url
[2025-11-18 10:05:02] API response: SAFE
[2025-11-18 10:05:02] Badge updated: GREEN
[2025-11-18 10:05:05] URL detected: https://phishing.com
[2025-11-18 10:05:06] API response: FAKE
[2025-11-18 10:05:06] BLOCK: Redirecting to blocked.html
```

## 🔍 How to Enable Logging

### API Server

Edit `enhanced_model_api_optimized.py`:
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    handlers=[
        logging.FileHandler('logs/api.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
logger.info("Message here")
```

### Dashboard

Edit `app.py`:
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    handlers=[
        logging.FileHandler('logs/dashboard.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
logger.info("Page loaded")
```

### Extension

In `background.js`:
```javascript
// Enable logging to Chrome console
const log = (message, data = null) => {
    console.log(`[TrustSnare] ${message}`, data);
};

log("URL detected", { url: window.location.href });
```

## 📊 Log Levels

| Level | Meaning | Example |
|-------|---------|---------|
| DEBUG | Detailed info | Variable values |
| INFO | General info | Server started |
| WARNING | Warning | Slow response |
| ERROR | Error occurred | API timeout |
| CRITICAL | Critical issue | Model failed |

## 🧹 Log Rotation

### Auto-rotate logs when they exceed 10MB:

```python
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler(
    'logs/api.log',
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5            # Keep 5 backups
)
```

## 📈 Monitoring

### Check API logs:
```bash
tail -f logs/api.log
```

### Watch for errors:
```bash
grep ERROR logs/*.log
```

### Check performance:
```bash
grep "Response:" logs/api.log | awk '{print $NF}' | sort -n
```

## 🔐 Privacy

- Logs don't contain personal user data
- Only URLs and timestamps stored
- Consider clearing old logs periodically
- For sensitive deployments, implement log encryption

## 📁 Log Retention

**Recommended:**
- Keep logs for 30 days
- Archive older logs
- Delete after 90 days
- Compress archived logs

## 🆘 Using Logs for Debugging

### API not responding:
```bash
grep ERROR logs/api.log
grep "Model not loaded" logs/api.log
```

### Extension not detecting:
Check `extension.log` for:
- Failed API calls
- Wrong response format
- Timeout errors

### Dashboard crashes:
Check `dashboard.log` for:
- Python errors
- Import issues
- Configuration problems

## 📊 Log Analysis Tips

1. **Find errors:** `grep ERROR logs/*.log`
2. **Find timeouts:** `grep timeout logs/api.log`
3. **Count events:** `wc -l logs/*.log`
4. **Search by time:** `grep "10:00:" logs/api.log`
5. **Export for analysis:** `cat logs/api.log > analysis.txt`

## 🔄 Clearing Logs

```bash
# Clear all logs
rm logs/*.log

# Clear specific log
rm logs/api.log

# Archive logs
tar -czf logs-2025-11.tar.gz logs/
rm logs/*.log
```

## 📝 Best Practices

1. ✅ Log important events
2. ✅ Include timestamps
3. ✅ Use appropriate log levels
4. ✅ Rotate logs regularly
5. ✅ Archive old logs
6. ✅ Monitor for errors
7. ✅ Don't log sensitive data

---

**Note:** Logs are local and never sent to external servers.

Last Updated: November 2025
