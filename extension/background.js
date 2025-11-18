// ============================================================================
// TRUSTSNARE - Enhanced Background Service Worker with URL Blocking
// Redirects phishing sites to blocked.html in the same tab
// ============================================================================

const API_URL = 'http://localhost:5000';
let urlCache = {};
let blockedTabs = new Set();

console.log("🛡️ TrustSnare Background Service Worker Loaded");

// ============================================================================
// LISTEN FOR WEB REQUEST COMPLETION - CHECK URL ON NAVIGATION
// ============================================================================

if (chrome.webNavigation && chrome.webNavigation.onCommitted) {
    chrome.webNavigation.onCommitted.addListener((details) => {
        if (details.frameId !== 0) return;
        
        const url = details.url;
        const tabId = details.tabId;
        
        if (url.startsWith('chrome://') || 
            url.startsWith('chrome-extension://') ||
            url.includes('blocked.html')) {
            return;
        }
        
        console.log(`🔍 Checking URL: ${url} (Tab: ${tabId})`);
        
        checkUrlWithAPI(url).then(result => {
            if (result.is_fake) {
                console.log(`🚨 PHISHING DETECTED: ${url}`);
                redirectToBlocked(tabId, url, result);
            } else {
                console.log(`✅ SAFE: ${url}`);
                updateBadge(false, result.confidence);
            }
        }).catch(error => {
            console.error('Error checking URL:', error);
        });
    });
} else {
    console.warn('⚠️ webNavigation API not available');
}

// ============================================================================
// REDIRECT TO BLOCKED PAGE
// ============================================================================

function redirectToBlocked(tabId, phishingUrl, threatData) {
    if (blockedTabs.has(tabId)) {
        console.log(`⚠️ Already redirected tab ${tabId}`);
        return;
    }
    
    blockedTabs.add(tabId);
    
    try {
        const blockedPageUrl = chrome.runtime.getURL('blocked.html');
        const threatDataEncoded = encodeURIComponent(JSON.stringify({
            original_url: phishingUrl,
            threat_level: threatData.threat_analysis?.threat_level || 'HIGH',
            threat_score: threatData.threat_analysis?.threat_score || 85,
            threat_factors: threatData.threat_analysis?.threat_factors || [],
            recommendations: threatData.recommendations || [],
            confidence: threatData.confidence
        }));
        
        const redirectUrl = `${blockedPageUrl}?threat=${threatDataEncoded}`;
        
        console.log(`🔀 Redirecting tab ${tabId} to blocked page`);
        
        chrome.tabs.update(tabId, { url: redirectUrl }, (updatedTab) => {
            if (chrome.runtime.lastError) {
                console.error('Error redirecting tab:', chrome.runtime.lastError);
            } else {
                console.log(`✅ Tab ${tabId} redirected successfully`);
                updateBadge(true, threatData.confidence);
            }
        });
    } catch (error) {
        console.error('Error in redirectToBlocked:', error);
        blockedTabs.delete(tabId);
    }
}

// ============================================================================
// LISTEN FOR MESSAGES FROM POPUP AND CONTENT SCRIPTS
// ============================================================================

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'checkUrl') {
        checkUrlWithAPI(request.url)
            .then(result => {
                try {
                    sendResponse(result);
                    
                    if (result.is_fake && sender.tab && sender.tab.id) {
                        if (!blockedTabs.has(sender.tab.id)) {
                            redirectToBlocked(sender.tab.id, request.url, result);
                        }
                    } else {
                        updateBadge(false, result.confidence);
                    }
                } catch (error) {
                    console.error('Error in message response:', error);
                }
            })
            .catch(error => {
                console.error('Error checking URL:', error);
                try {
                    sendResponse({ error: error.message });
                } catch (e) {
                    console.error('Error sending error response:', e);
                }
            });
        return true;
    }
    
    if (request.action === 'openDetails') {
        try {
            const blockedPageUrl = chrome.runtime.getURL('blocked.html');
            const threatDataEncoded = encodeURIComponent(JSON.stringify(request.data));
            
            chrome.tabs.create({
                url: `${blockedPageUrl}?threat=${threatDataEncoded}`
            });
            sendResponse({ success: true });
        } catch (error) {
            console.error('Error in openDetails:', error);
            sendResponse({ error: error.message });
        }
    }
});

// ============================================================================
// CHECK URL WITH TRUSTSNARE API
// ============================================================================

async function checkUrlWithAPI(url) {
    if (urlCache[url]) {
        console.log("✅ Using cached result for:", url);
        return urlCache[url];
    }
    
    try {
        const response = await fetch(`${API_URL}/check-url`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: url })
        });
        
        if (!response.ok) {
            throw new Error(`API Error: ${response.status}`);
        }
        
        const result = await response.json();
        
        urlCache[url] = result;
        setTimeout(() => delete urlCache[url], 3600000);
        
        console.log("🔍 URL Check Result:", { url, is_fake: result.is_fake });
        
        return result;
    } catch (error) {
        console.error('API Error:', error);
        return {
            error: error.message,
            url: url,
            is_fake: false
        };
    }
}

// ============================================================================
// UPDATE EXTENSION BADGE
// ============================================================================

function updateBadge(isFake, confidence) {
    try {
        if (isFake) {
            chrome.action.setBadgeBackgroundColor({ color: '#DC2626' });
            chrome.action.setBadgeText({ text: '⚠️' });
            chrome.action.setTitle({ title: '🚨 PHISHING DETECTED!' });
        } else {
            chrome.action.setBadgeBackgroundColor({ color: '#10B981' });
            chrome.action.setBadgeText({ text: '✓' });
            chrome.action.setTitle({ title: '✅ Safe Website' });
        }
    } catch (error) {
        console.error('Error updating badge:', error);
    }
}

// ============================================================================
// MONITOR TAB CHANGES
// ============================================================================

chrome.tabs.onActivated.addListener((activeInfo) => {
    try {
        chrome.tabs.get(activeInfo.tabId, (tab) => {
            if (tab && tab.url && !tab.url.startsWith('chrome://')) {
                checkUrlWithAPI(tab.url).catch(err => console.error('Error checking tab URL:', err));
            }
        });
    } catch (error) {
        console.error('Error in onActivated:', error);
    }
});

chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
    try {
        if (changeInfo.status === 'complete' && tab && tab.url && !tab.url.startsWith('chrome://')) {
            checkUrlWithAPI(tab.url).catch(err => console.error('Error checking updated tab URL:', err));
        }
    } catch (error) {
        console.error('Error in onUpdated:', error);
    }
});

// ============================================================================
// CLEAN UP WHEN TAB IS CLOSED
// ============================================================================

chrome.tabs.onRemoved.addListener((tabId) => {
    blockedTabs.delete(tabId);
});

// ============================================================================
// STARTUP - CHECK CURRENT TAB
// ============================================================================

chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
    try {
        if (tabs[0] && tabs[0].url && !tabs[0].url.startsWith('chrome://')) {
            checkUrlWithAPI(tabs[0].url).catch(err => console.error('Error checking startup URL:', err));
        }
    } catch (error) {
        console.error('Error in startup check:', error);
    }
});

console.log("✅ TrustSnare Background Service Worker Ready");
console.log("🔀 URL Blocking: ENABLED");
