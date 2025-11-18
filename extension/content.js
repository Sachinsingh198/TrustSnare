// ============================================================================
// TRUSTSNARE - Content Script
// Runs on every webpage to detect and warn about phishing sites
// ============================================================================

console.log("🛡️ TrustSnare Content Script Loaded");

// ============================================================================
// CHECK CURRENT PAGE ON LOAD
// ============================================================================

(async function() {
    try {
        const currentUrl = window.location.href;
        
        // Send message to background script to check URL
        chrome.runtime.sendMessage(
            { action: 'checkUrl', url: currentUrl },
            (response) => {
                if (response && response.is_fake) {
                    showWarningBanner(response);
                }
            }
        );
    } catch (error) {
        console.error("Error in TrustSnare content script:", error);
    }
})();

// ============================================================================
// SHOW WARNING BANNER ON PHISHING SITES
// ============================================================================

function showWarningBanner(data) {
    // Create banner container
    const banner = document.createElement('div');
    banner.id = 'trustsnare-warning-banner';
    banner.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        width: 100%;
        background: linear-gradient(135deg, #DC2626 0%, #991B1B 100%);
        color: white;
        padding: 16px 20px;
        z-index: 999999;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
        border-bottom: 4px solid #B91C1C;
    `;
    
    // Banner content
    const threatLevel = data.threat_analysis?.threat_level || 'HIGH';
    const threatScore = data.threat_analysis?.threat_score || 85;
    
    banner.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center; max-width: 1200px; margin: 0 auto;">
            <div style="flex: 1;">
                <div style="font-weight: 600; font-size: 16px; margin-bottom: 4px;">
                    🚨 WARNING: Potential Phishing Website Detected
                </div>
                <div style="font-size: 13px; opacity: 0.95;">
                    Threat Level: <strong>${threatLevel}</strong> | Risk Score: <strong>${threatScore}/100</strong>
                </div>
            </div>
            <div style="display: flex; gap: 10px;">
                <button id="trustsnare-learn-more" style="
                    background: rgba(255, 255, 255, 0.2);
                    border: 1px solid white;
                    color: white;
                    padding: 8px 16px;
                    border-radius: 4px;
                    cursor: pointer;
                    font-size: 12px;
                    font-weight: 600;
                ">Learn More</button>
                <button id="trustsnare-close" style="
                    background: rgba(255, 255, 255, 0.1);
                    border: none;
                    color: white;
                    padding: 8px 12px;
                    border-radius: 4px;
                    cursor: pointer;
                    font-size: 18px;
                ">✕</button>
            </div>
        </div>
    `;
    
    // Insert banner at top
    document.body.insertBefore(banner, document.body.firstChild);
    
    // Add margin to body to accommodate banner
    const oldMargin = document.body.style.marginTop;
    document.body.style.marginTop = '70px';
    
    // Close button functionality
    document.getElementById('trustsnare-close').addEventListener('click', () => {
        banner.remove();
        document.body.style.marginTop = oldMargin;
    });
    
    // Learn more button
    document.getElementById('trustsnare-learn-more').addEventListener('click', () => {
        chrome.runtime.sendMessage({ action: 'openDetails', data: data });
    });
}

// ============================================================================
// MONITOR LINKS - WARN BEFORE CLICKING SUSPICIOUS LINKS
// ============================================================================

document.addEventListener('click', (e) => {
    const link = e.target.closest('a');
    if (!link) return;
    
    const href = link.getAttribute('href');
    if (!href || !href.startsWith('http')) return;
    
    // Check if link is suspicious
    chrome.runtime.sendMessage(
        { action: 'checkUrl', url: href },
        (response) => {
            if (response && response.is_fake) {
                e.preventDefault();
                e.stopPropagation();
                
                // Show warning
                alert(`⚠️ WARNING: This link may lead to a phishing website.\n\nURL: ${href}\n\nAre you sure you want to continue?`);
            }
        }
    );
}, true);

// ============================================================================
// LISTEN FOR MESSAGES FROM POPUP
// ============================================================================

chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'highlightSuspiciousElements') {
        highlightSuspiciousElements();
        sendResponse({ success: true });
    }
});

function highlightSuspiciousElements() {
    // Highlight form inputs on potentially phishing sites
    const inputs = document.querySelectorAll('input[type="password"], input[type="email"]');
    inputs.forEach(input => {
        input.style.border = '2px solid #DC2626';
        input.title = '⚠️ Be careful entering personal information on this site!';
    });
}

console.log("✅ TrustSnare Content Script Ready");
