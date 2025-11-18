// TrustSnare Popup Script - V2.0 with AI Features
// Full implementation of website recommender and threat analysis

const API_URL = 'http://localhost:5000';

// DOM Elements
const checkBtn = document.getElementById('checkBtn');
const urlInput = document.getElementById('urlInput');
const statusDisplay = document.getElementById('statusDisplay');
const threatSection = document.getElementById('threatSection');
const threatFactors = document.getElementById('threatFactors');
const recommendationsSection = document.getElementById('recommendationsSection');
const recommendationsList = document.getElementById('recommendationsList');
const guidanceSection = document.getElementById('guidanceSection');
const guidanceContent = document.getElementById('guidanceContent');
const actionButtonsSection = document.getElementById('actionButtonsSection');
const reportBtn = document.getElementById('reportBtn');
const goBackBtn = document.getElementById('goBackBtn');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    getCurrentTabUrl();
    setupEventListeners();
});

// Get current tab URL
async function getCurrentTabUrl() {
    const tabs = await chrome.tabs.query({ active: true, currentWindow: true });
    const currentUrl = tabs[0]?.url;
    
    if (currentUrl && !currentUrl.startsWith('chrome://')) {
        urlInput.value = currentUrl;
        checkCurrentUrl(currentUrl);
    }
}

// Setup event listeners
function setupEventListeners() {
    checkBtn.addEventListener('click', () => {
        const url = urlInput.value.trim();
        if (url) {
            checkCurrentUrl(url);
        }
    });

    urlInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            const url = urlInput.value.trim();
            if (url) {
                checkCurrentUrl(url);
            }
        }
    });

    reportBtn.addEventListener('click', () => {
        chrome.tabs.create({ url: 'https://www.cybercrime.gov.in' });
    });

    goBackBtn.addEventListener('click', () => {
        chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
            chrome.tabs.goBack(tabs[0].id);
        });
    });
}

// Main URL checking function
async function checkCurrentUrl(url) {
    showLoading();
    
    try {
        const response = await fetch(`${API_URL}/check-url`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: url })
        });

        if (!response.ok) throw new Error('API Error');
        
        const result = await response.json();
        displayResult(result);
        
    } catch (error) {
        console.error('Error:', error);
        showError('Unable to connect to TrustSnare API. Make sure it\'s running.');
    }
}

// Show loading state
function showLoading() {
    statusDisplay.className = 'status-box loading';
    statusDisplay.innerHTML = `
        <div class="status-header">
            <div class="status-icon"><span class="spinner"></span></div>
            <div class="status-info">
                <h2>Analyzing...</h2>
                <p>Running AI threat analysis</p>
            </div>
        </div>
    `;
    threatSection.style.display = 'none';
    recommendationsSection.style.display = 'none';
    guidanceSection.style.display = 'none';
    actionButtonsSection.style.display = 'none';
}

// Show error state
function showError(message) {
    statusDisplay.className = 'status-box warning';
    statusDisplay.innerHTML = `
        <div class="status-header">
            <div class="status-icon">⚠️</div>
            <div class="status-info">
                <h2>Error</h2>
                <p>${message}</p>
            </div>
        </div>
    `;
}

// Display results
function displayResult(result) {
    const { is_fake, confidence, threat_analysis, recommendations, guidance } = result;

    // Update status
    updateStatusDisplay(is_fake, confidence);

    // Update threat analysis
    if (threat_analysis) {
        updateThreatAnalysis(threat_analysis);
    }

    // Update recommendations
    if (recommendations && recommendations.length > 0) {
        updateRecommendations(recommendations);
    }

    // Update guidance
    if (guidance) {
        updateGuidance(guidance);
    }

    // Show/hide sections
    threatSection.style.display = 'block';
    
    if (recommendations && recommendations.length > 0) {
        recommendationsSection.style.display = 'block';
    }
    
    if (guidance) {
        guidanceSection.style.display = 'block';
    }

    if (is_fake) {
        actionButtonsSection.style.display = 'block';
    }
}

// Update status display
function updateStatusDisplay(isFake, confidence) {
    let className, icon, title, description;

    if (isFake) {
        const threatLevel = getThreatLevel(confidence);
        
        if (threatLevel === 'CRITICAL') {
            className = 'danger';
            icon = '🚨';
            title = 'CRITICAL: Phishing Detected';
            description = 'This is almost certainly a phishing/scam website';
        } else if (threatLevel === 'HIGH') {
            className = 'danger';
            icon = '⚠️';
            title = 'WARNING: Suspicious Website';
            description = 'This website appears to be fake or malicious';
        } else {
            className = 'warning';
            icon = '⚡';
            title = 'CAUTION: Needs Verification';
            description = 'This website has suspicious characteristics';
        }
    } else {
        className = 'safe';
        icon = '✅';
        title = 'Safe - Official Website';
        description = 'This appears to be a legitimate government website';
    }

    statusDisplay.className = `status-box ${className}`;
    statusDisplay.innerHTML = `
        <div class="status-header">
            <div class="status-icon">${icon}</div>
            <div class="status-info">
                <h2>${title}</h2>
                <p>${description} (${(confidence * 100).toFixed(1)}% confident)</p>
            </div>
        </div>
    `;
}

// Get threat level
function getThreatLevel(confidence) {
    if (confidence > 0.9) return 'CRITICAL';
    if (confidence > 0.75) return 'HIGH';
    if (confidence > 0.6) return 'MEDIUM';
    return 'LOW';
}

// Update threat analysis
function updateThreatAnalysis(threatAnalysis) {
    const { threat_level, threat_score, threat_factors } = threatAnalysis;

    // Update gauge
    const gaugeFill = document.getElementById('gaugeFill');
    const gaugeText = document.getElementById('gaugeText');
    
    gaugeFill.style.width = `${threat_score}%`;
    gaugeText.textContent = `${threat_score}/100`;

    // Update threat level color
    if (threat_score < 25) {
        gaugeFill.style.background = 'linear-gradient(90deg, #10B981, #34D399)';
    } else if (threat_score < 50) {
        gaugeFill.style.background = 'linear-gradient(90deg, #F59E0B, #FBBF24)';
    } else if (threat_score < 75) {
        gaugeFill.style.background = 'linear-gradient(90deg, #EF4444, #F87171)';
    } else {
        gaugeFill.style.background = 'linear-gradient(90deg, #DC2626, #EF4444)';
    }

    // Update threat factors
    threatFactors.innerHTML = threat_factors.map(factor => `
        <div class="factor-item">
            <div class="factor-icon">✗</div>
            <div>${factor}</div>
        </div>
    `).join('');
}

// Update recommendations
function updateRecommendations(recommendations) {
    recommendationsList.innerHTML = recommendations.map((rec, index) => `
        <div class="recommendation-item">
            <div class="rec-title">${index + 1}. ${rec.service}</div>
            <div class="rec-url">${rec.url}</div>
            <div class="rec-score">✓ ${rec.similarity_score}% match</div>
        </div>
    `).join('');
}

// Update guidance
function updateGuidance(guidance) {
    const { action, message, dos, donts } = guidance;

    let html = `<div style="margin-bottom: 10px;">`;
    html += `<p style="font-size: 12px; color: #475569; margin-bottom: 8px;">${message}</p>`;

    if (donts && donts.length > 0) {
        html += `<div style="margin-bottom: 8px;">`;
        html += `<strong style="font-size: 11px; color: #DC2626;">❌ DON'T:</strong>`;
        donts.forEach(d => {
            html += `<div style="font-size: 11px; color: #475569; margin-left: 8px; margin-top: 4px;">• ${d}</div>`;
        });
        html += `</div>`;
    }

    if (dos && dos.length > 0) {
        html += `<div>`;
        html += `<strong style="font-size: 11px; color: #10B981;">✓ DO:</strong>`;
        dos.forEach(d => {
            html += `<div style="font-size: 11px; color: #475569; margin-left: 8px; margin-top: 4px;">• ${d}</div>`;
        });
        html += `</div>`;
    }

    html += `</div>`;
    guidanceContent.innerHTML = html;
}

// Test function - remove before production
async function testAPI() {
    try {
        const response = await fetch(`${API_URL}/health`);
        console.log('API Status:', response.ok ? 'Connected' : 'Error');
    } catch (error) {
        console.error('API Connection Error:', error);
    }
}

// Run test on load
window.addEventListener('load', testAPI);
