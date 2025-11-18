// ============================================================================
// TRUSTSNARE - Blocked Page Script (CSP Compliant)
// Handles blocked page functionality without inline scripts
// ============================================================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('🚨 TrustSnare Blocked Page Loaded');
    
    // Get button elements
    const btnBack = document.getElementById('btnBack');
    const btnReport = document.getElementById('btnReport');
    
    // Add event listeners
    if (btnBack) {
        btnBack.addEventListener('click', goBack);
    }
    
    if (btnReport) {
        btnReport.addEventListener('click', reportPhishing);
    }
    
    // Parse threat data from URL
    parseThreatData();
});

// ============================================================================
// Go Back Function
// ============================================================================

function goBack() {
    window.history.back();
}

// ============================================================================
// Report Phishing Function
// ============================================================================

function reportPhishing() {
    window.open('https://www.cybercrime.gov.in', '_blank');
}

// ============================================================================
// Parse and Display Threat Data
// ============================================================================

function parseThreatData() {
    try {
        const params = new URL(window.location).searchParams;
        
        // Try different parameter names
        let threatData = params.get('threat') || params.get('data');
        
        if (!threatData) {
            console.log('No threat data provided');
            return;
        }
        
        // Decode and parse
        const data = JSON.parse(decodeURIComponent(threatData));
        
        console.log('📊 Threat Data:', data);
        
        // Update threat details
        if (data.threat_analysis && data.threat_analysis.threat_factors) {
            updateThreatDetails(data.threat_analysis.threat_factors);
        }
        
        // Update recommendations
        if (data.recommendations && data.recommendations.length > 0) {
            updateRecommendations(data.recommendations);
        }
        
    } catch (error) {
        console.error('❌ Error parsing threat data:', error);
    }
}

// ============================================================================
// Update Threat Details Display
// ============================================================================

function updateThreatDetails(threatFactors) {
    const threatDetailsDiv = document.getElementById('threatDetails');
    
    if (!threatDetailsDiv) {
        console.warn('Threat details div not found');
        return;
    }
    
    // Clear existing content
    threatDetailsDiv.innerHTML = '<h3>🔍 What We Found:</h3>';
    
    // Add threat factors
    threatFactors.forEach(factor => {
        const item = document.createElement('div');
        item.className = 'threat-item';
        
        const icon = document.createElement('div');
        icon.className = 'threat-item-icon';
        icon.textContent = '✗';
        
        const text = document.createElement('div');
        text.textContent = factor;
        
        item.appendChild(icon);
        item.appendChild(text);
        threatDetailsDiv.appendChild(item);
    });
    
    console.log(`✅ Updated threat details with ${threatFactors.length} factors`);
}

// ============================================================================
// Update Recommendations Display
// ============================================================================

function updateRecommendations(recommendations) {
    const recDiv = document.getElementById('recommendations');
    
    if (!recDiv) {
        console.warn('Recommendations div not found');
        return;
    }
    
    // Clear existing content
    recDiv.innerHTML = '<h3>✅ Visit the Official Website Instead:</h3>';
    
    // Show max 3 recommendations
    recommendations.slice(0, 3).forEach(rec => {
        const item = document.createElement('div');
        item.className = 'recommendation-item';
        
        const title = document.createElement('div');
        title.className = 'recommendation-title';
        title.textContent = rec.service || rec.name || 'Official Site';
        
        const urlDiv = document.createElement('div');
        urlDiv.className = 'recommendation-url';
        
        const link = document.createElement('a');
        link.href = rec.url;
        link.target = '_blank';
        link.textContent = rec.url;
        
        urlDiv.appendChild(link);
        
        item.appendChild(title);
        item.appendChild(urlDiv);
        recDiv.appendChild(item);
    });
    
    console.log(`✅ Updated recommendations with ${Math.min(recommendations.length, 3)} items`);
}

console.log('✅ TrustSnare Blocked Page Script Loaded (CSP Compliant)');
