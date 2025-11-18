# TrustSnare Extension Documentation

## 📁 Folder Structure

```
extension/
├── manifest.json           # Extension configuration
├── background.js           # Service worker
├── content.js              # Content script
├── popup.html              # Popup UI
├── popup.js                # Popup logic
├── blocked.html            # Blocked page
├── blocked-script.js       # Blocked page script
├── icon16.jpg              # Icon 16x16
├── icon48.jpg              # Icon 48x48
├── icon128.jpg             # Icon 128x128
└── README_EXTENSION.md     # Extension guide
```

## 🚀 Installation

### Method 1: Load from Folder (Development)

1. Open `chrome://extensions/`
2. Enable "Developer mode" (top right)
3. Click "Load unpacked"
4. Select the `extension/` folder
5. Done! ✅

### Method 2: Chrome Web Store (Production)

Coming soon...

## 🔧 How It Works

### 1. Page Load Detection
- Extension detects when user navigates to new URL
- Triggered by `chrome.webNavigation.onCommitted`

### 2. URL Check
- Sends URL to API: `POST http://localhost:5000/check-url`
- API responds in <100ms with result

### 3. Decision
- If SAFE: Show green badge ✅
- If FAKE: Redirect to blocked.html

### 4. Blocked Page
- Shows threat analysis
- Lists official alternatives
- Provides guidance (Do's & Don'ts)
- Options to proceed or report

## 📄 Files Explained

### manifest.json
Extension configuration:
- Name: TrustSnare
- Version: 2.0
- Permissions: webNavigation, tabs, storage
- Icons: 16x16, 48x48, 128x128

### background.js (Service Worker)
**Responsibilities:**
- Listen for page navigation
- Check URLs with API
- Redirect to blocked.html if fake
- Update badge color
- Manage caching
- Handle messages from content script

**Key Functions:**
- `checkUrlWithAPI()` - Call API
- `redirectToBlocked()` - Redirect to blocked page
- `updateBadge()` - Update badge
- `chrome.webNavigation.onCommitted` - Page load listener

### content.js (Content Script)
**Responsibilities:**
- Show warning banner on phishing sites
- Monitor links before clicking
- Highlight suspicious elements
- Communicate with background script

**Key Functions:**
- `showWarningBanner()` - Display warning
- `highlightSuspiciousElements()` - Highlight forms
- `document.addEventListener('click')` - Link monitor

### popup.html
Popup UI when user clicks extension icon:
- Shows current website status
- Green ✅ or Red ⚠️ badge
- Quick info about the site
- Link to full dashboard

### blocked.html
Blocked page shown for phishing sites:
- Threat analysis (Level, Score, Factors)
- Official recommendations (Top 3)
- Guidance (Do's & Don'ts)
- Action buttons (Home, Report, Proceed)

## 🎨 Badge Colors

| Badge | Meaning | Action |
|-------|---------|--------|
| ✅ Green | Safe website | Allow access |
| ⚠️ Red | Phishing detected | Block & redirect |
| ⚪ Gray | Checking... | In progress |

## 🔒 Security Features

1. **Whitelist Check** - .gov.in domains never blocked
2. **Rule-Based Overrides** - Known scams always blocked
3. **API Communication** - Secure HTTPS (when available)
4. **Caching** - Prevent repeated API calls
5. **User Control** - Proceed anyway option with warning

## 📊 Permissions Used

| Permission | Why | Notes |
|------------|-----|-------|
| webNavigation | Detect page loads | Required for checking |
| tabs | Get active tab info | Required for redirection |
| activeTab | Access current tab | Required for badge |
| scripting | Run content script | Required for banner |
| storage | Store cache | Optional, for performance |
| webRequest | Monitor network | For future enhancement |

## 🧪 Testing

### Test 1: Safe Website
```
1. Visit: https://incometax.gov.in
2. Expected: Green ✅ badge
3. Status: Should show "Safe"
```

### Test 2: Fake Website
```
1. Visit: https://phishing-incometax.com
2. Expected: Red ⚠️ badge
3. Page: Should redirect to blocked.html
4. Shows: Recommendations & threat analysis
```

### Test 3: Unknown Website
```
1. Visit: https://google.com
2. Expected: Green ✅ badge (official)
3. Time: Should load within 1 second
```

## 🐛 Troubleshooting

### Extension not detecting websites

**Problem:** Extension icon not updating

**Solution:**
1. Check API is running (`localhost:5000`)
2. Check internet connection
3. Refresh page with F5
4. Restart Chrome

### Blocked page not showing

**Problem:** Phishing site not redirecting

**Solution:**
1. Verify API is responding
2. Check `background.js` logs
3. Extension must be enabled
4. Try different phishing URL

### Badge always gray

**Problem:** Checking never completes

**Solution:**
1. API timeout issue
2. Check Flask server status
3. Verify port 5000
4. Check network issues

## 📱 Popup Interface

When user clicks extension icon:

```
┌─────────────────────────────┐
│  TrustSnare                 │
├─────────────────────────────┤
│                             │
│  Status: ✅ SAFE            │
│                             │
│  Website: google.com        │
│  Confidence: 99%            │
│  Threat Level: LOW          │
│                             │
│  [Open Dashboard]           │
│  [Report Phishing]          │
│  [Settings]                 │
│                             │
└─────────────────────────────┘
```

## 🔄 Data Flow

```
User visits website
        ↓
background.js detects URL
        ↓
Sends to API: /check-url
        ↓
API responds: is_fake + recommendations
        ↓
If SAFE: Show green badge
If FAKE: Redirect to blocked.html
        ↓
blocked.html displays recommendations
        ↓
User can:
  - Close page
  - Click official link
  - Report site
  - Proceed anyway
```

## 🎯 Official Websites Checked

Extension recognizes 15+ official government services automatically:
- Income Tax
- Aadhaar
- NREGA
- PM Awas
- EPFO
- Passport
- Elections
- Railways
- PAN
- CoWIN
- Ayushman
- Scholarships
- Labour
- Gas Subsidy
- Bhamashah

## ⚙️ Configuration

In `background.js`:
```javascript
const API_URL = 'http://localhost:5000';
```

Change if API runs on different port/server.

## 📈 Performance

- Detection: Instant on page load
- API call: <100ms
- Response: <200ms total
- Badge update: <50ms

## 🔐 Data Privacy

- No personal data collected
- No browsing history stored
- Cache cleared on close
- Local processing only
- No cloud transmission

## 📚 Developer Guide

### To modify extension:

1. Edit files in `extension/` folder
2. No build process needed (pure JavaScript)
3. Save files
4. Go to `chrome://extensions/`
5. Click refresh icon on TrustSnare
6. Changes apply instantly

### To debug:

1. Right-click extension icon
2. Select "Manage extension"
3. Click "Details"
4. Click "Inspect views: background page"
5. Use Chrome DevTools

---

**For more details, see the main README.md**
