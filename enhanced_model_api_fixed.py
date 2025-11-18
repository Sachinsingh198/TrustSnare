# ============================================================================
# GOVERNMENT WEBSITE AUTHENTICITY CHECKER - ENHANCED BACKEND API
# File: enhanced_model_api.py (FIXED - WHITELIST OFFICIAL DOMAINS)
# Version: 2.0
# CRITICAL FIX: Whitelist all official .gov.in and .nic.in domains
# ============================================================================


from flask import Flask, request, jsonify
from flask_cors import CORS
import joblib
import pandas as pd
from urllib.parse import urlparse
import re
import warnings
import os
from difflib import SequenceMatcher
import json
from datetime import datetime


warnings.filterwarnings('ignore')


app = Flask(__name__)
CORS(app)


# ============================================================================
# HISTORY & FEEDBACK FILES
# ============================================================================

HISTORY_FILE = 'website_history.json'
FEEDBACK_FILE = 'user_feedback.json'

def load_history():
    """Load checking history"""
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_history(history):
    """Save checking history"""
    try:
        with open(HISTORY_FILE, 'w') as f:
            json.dump(history, f, indent=2)
    except Exception as e:
        print(f"Error saving history: {e}")

def load_feedback():
    """Load user corrections"""
    if os.path.exists(FEEDBACK_FILE):
        try:
            with open(FEEDBACK_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_feedback(feedback):
    """Save user corrections"""
    try:
        with open(FEEDBACK_FILE, 'w') as f:
            json.dump(feedback, f, indent=2)
    except Exception as e:
        print(f"Error saving feedback: {e}")

# ============================================================================
# OFFICIAL GOVERNMENT DOMAINS DATABASE
# ============================================================================


OFFICIAL_GOV_DOMAINS = {
    'income_tax': {
        'name': 'Income Tax Department',
        'url': 'https://www.incometax.gov.in',
        'keywords': ['income', 'tax', 'itr', 'refund', 'filing', 'income-tax']
    },
    'aadhaar': {
        'name': 'UIDAI - Aadhaar',
        'url': 'https://uidai.gov.in',
        'keywords': ['aadhaar', 'uid', 'uidai', 'enrollment', 'update-aadhaar']
    },
    'nrega': {
        'name': 'NREGA - Rural Employment',
        'url': 'https://nrega.nic.in',
        'keywords': ['nrega', 'mgnrega', 'employment', 'rural', 'job-card']
    },
    'pmay': {
        'name': 'PM Awas Yojana',
        'url': 'https://pmay.gov.in',
        'keywords': ['pmay', 'pm-awas', 'housing', 'awas', 'scheme']
    },
    'epfo': {
        'name': 'EPFO - Employee Provident Fund',
        'url': 'https://www.epfo.gov.in',
        'keywords': ['epfo', 'pf', 'provident', 'employee', 'fund']
    },
    'passport': {
        'name': 'Passport Seva',
        'url': 'https://www.passportindia.gov.in',
        'keywords': ['passport', 'visa', 'travel', 'passport-application']
    },
    'voter': {
        'name': 'Electoral Commission India',
        'url': 'https://eci.gov.in',
        'keywords': ['voter', 'election', 'voting', 'electoral', 'candidate']
    },
    'railway': {
        'name': 'Indian Railways',
        'url': 'https://www.indianrailways.gov.in',
        'keywords': ['railway', 'train', 'ticket', 'booking', 'railway-ticket']
    },
    'pan': {
        'name': 'PAN - Tax Account Number',
        'url': 'https://www.onlineservices.nsdl.com',
        'keywords': ['pan', 'tax-account', 'income-tax', 'pan-application']
    },
    'cowin': {
        'name': 'COVID-19 India Portal (CoWIN)',
        'url': 'https://www.cowin.gov.in',
        'keywords': ['cowin', 'vaccine', 'vaccination', 'covid', 'slot-booking']
    },
    'ayushman': {
        'name': 'Ayushman Bharat - Health Insurance',
        'url': 'https://www.pmjay.gov.in',
        'keywords': ['ayushman', 'pmjay', 'health', 'insurance', 'hospital']
    },
    'scholarship': {
        'name': 'National Scholarship Portal',
        'url': 'https://scholarships.gov.in',
        'keywords': ['scholarship', 'student', 'education', 'grant', 'educational']
    },
    'labor': {
        'name': 'Ministry of Labour',
        'url': 'https://labour.gov.in',
        'keywords': ['labour', 'labor', 'employment', 'wage', 'welfare']
    },
    'gas_subsidy': {
        'name': 'Indane Gas Subsidy',
        'url': 'https://www.mylpg.in',
        'keywords': ['gas', 'lpg', 'subsidy', 'indane', 'cylinder']
    },
    'bhamashah': {
        'name': 'Bhamashah Yojana',
        'url': 'https://bhamashah.rajasthan.gov.in',
        'keywords': ['bhamashah', 'rajasthan', 'scheme', 'welfare']
    }
}

# ============================================================================
# WHITELIST: OFFICIAL GOVERNMENT DOMAINS THAT SHOULD NEVER BE BLOCKED
# ============================================================================

OFFICIAL_WHITELIST = [
    '.gov.in',           # All .gov.in domains are official
    '.nic.in',           # All .nic.in domains are official
    '.mil.in',           # All .mil.in domains are official
    '.ac.in',            # Educational institutions
    'uidai.gov.in',      # Aadhaar
    'aadhaar.gov.in',    # Aadhaar alternate
    'incometax.gov.in',  # Income Tax
    'epfo.gov.in',       # EPFO
    'nrega.nic.in',      # NREGA
    'pmay.gov.in',       # PM Awas
    'cowin.gov.in',      # CoWIN
    'pmjay.gov.in',      # Ayushman
    'eci.gov.in',        # Elections
    'passportindia.gov.in',  # Passport
    'labour.gov.in',     # Labour
    'scholarships.gov.in',   # Scholarships
    'india.gov.in',      # National Portal
    'pmindia.gov.in',    # PM Office
    'data.gov.in',       # Open Data
]

# ============================================================================
# LOAD MODEL AND ARTIFACTS
# ============================================================================


print("\n" + "="*70)
print("GOVERNMENT WEBSITE CHECKER API - V2.0 ENHANCED (WITH WHITELIST)")
print("="*70)


try:
    model = joblib.load('best_model_AdaBoost.pkl')
    scaler = joblib.load('gov_website_scaler_best.pkl')
    
    if os.path.exists('auto_detected_suspicious_words.txt'):
        with open('auto_detected_suspicious_words.txt', 'r') as f:
            suspicious_words = [line.strip() for line in f.readlines()]
    else:
        suspicious_words = ['verify', 'login', 'update', 'secure', 'account', 
                          'winner', 'lottery', 'prize', 'congratulations']
    
    if os.path.exists('feature_columns.txt'):
        with open('feature_columns.txt', 'r') as f:
            feature_columns = [line.strip() for line in f.readlines()]
    else:
        feature_columns = [
            'is_gov_in', 'is_nic_in', 'url_length', 'num_dots', 'num_hyphens',
            'has_ip_address', 'is_https', 'has_suspicious_word',
            'suspicious_word_count', 'matches_official_domain',
            'external_link_ratio', 'null_link_ratio', 'num_forms'
        ]
    
    print("Model loaded successfully")
    print(f"Features: {len(feature_columns)}")
    print(f"Suspicious words: {len(suspicious_words)}")
    print(f"Official domains: {len(OFFICIAL_GOV_DOMAINS)}")
    print(f"Whitelist entries: {len(OFFICIAL_WHITELIST)}")
    
except Exception as e:
    print(f"Error loading model: {e}")
    model = None
    scaler = None
    suspicious_words = []
    feature_columns = []


# ============================================================================
# CRITICAL FIX: WHITELIST CHECK (RUNS FIRST!)
# ============================================================================

def is_official_whitelisted(url):
    """
    CRITICAL: Check if URL is on whitelist of official domains.
    If yes, ALWAYS mark as safe, regardless of model prediction.
    """
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    
    # Check exact matches and domain endings
    for whitelist_entry in OFFICIAL_WHITELIST:
        # If entry starts with dot, check domain ends with it
        if whitelist_entry.startswith('.'):
            if domain.endswith(whitelist_entry):
                print(f"WHITELIST MATCH: {domain} matches {whitelist_entry}")
                return True
        # Otherwise check exact match
        else:
            if domain == whitelist_entry or domain.startswith(whitelist_entry):
                print(f"WHITELIST MATCH: {domain} matches {whitelist_entry}")
                return True
    
    return False


# ============================================================================
# FEATURE EXTRACTION
# ============================================================================


def extract_features(url, suspicious_word_list):
    """Extract 13 features from URL for ML model"""
    parsed = urlparse(url)
    features = {}
    
    features['is_gov_in'] = 1 if '.gov.in' in parsed.netloc else 0
    features['is_nic_in'] = 1 if '.nic.in' in parsed.netloc else 0
    features['url_length'] = len(url)
    features['num_dots'] = url.count('.')
    features['num_hyphens'] = url.count('-')
    features['has_ip_address'] = 1 if re.search(r'\d+\.\d+\.\d+\.\d+', parsed.netloc) else 0
    features['is_https'] = 1 if parsed.scheme == 'https' else 0
    
    url_lower = url.lower()
    features['has_suspicious_word'] = int(any(word in url_lower for word in suspicious_word_list))
    features['suspicious_word_count'] = sum(1 for word in suspicious_word_list if word in url_lower)
    
    gov_domains = ['.gov.in', '.nic.in', '.mil.in']
    features['matches_official_domain'] = int(any(domain in parsed.netloc for domain in gov_domains))
    
    features['external_link_ratio'] = 0.0
    features['null_link_ratio'] = 0.0
    features['num_forms'] = 0
    
    return features


# ============================================================================
# AI FEATURE 1: OFFICIAL WEBSITE RECOMMENDATIONS
# ============================================================================


def find_similar_official_websites(url):
    """AI Feature 1: Find similar official websites using semantic similarity"""
    url_lower = url.lower()
    domain = urlparse(url).netloc.lower()
    
    recommendations = []
    
    # Extract keywords from the URL
    url_words = re.split(r'[-._]', url_lower)
    
    for service_id, service_info in OFFICIAL_GOV_DOMAINS.items():
        similarity_scores = []
        
        # Match against keywords
        for keyword in service_info['keywords']:
            for url_word in url_words:
                if len(url_word) > 2:
                    ratio = SequenceMatcher(None, keyword, url_word).ratio()
                    similarity_scores.append(ratio)
        
        if similarity_scores:
            avg_similarity = sum(similarity_scores) / len(similarity_scores)
            if avg_similarity > 0.6:
                recommendations.append({
                    'service': service_info['name'],
                    'url': service_info['url'],
                    'similarity_score': round(avg_similarity * 100, 1)
                })
    
    recommendations.sort(key=lambda x: x['similarity_score'], reverse=True)
    return recommendations[:3]


# ============================================================================
# AI FEATURE 2: THREAT ANALYSIS
# ============================================================================


def analyze_threat_level(url, confidence, is_fake):
    """AI Feature 2: Detailed threat analysis"""
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    threat_level = "LOW"
    threat_score = 0
    threat_factors = []
    
    if is_fake:
        threat_level = "CRITICAL"
        threat_score = 95
        threat_factors.append("Model classified as fake")
    
    if re.search(r'\d+\.\d+\.\d+\.\d+', parsed.netloc):
        threat_level = "HIGH"
        threat_score = max(threat_score, 75)
        threat_factors.append("URL uses IP address instead of domain name")
    
    if domain.count('-') > 3:
        threat_level = "MEDIUM" if threat_level == "LOW" else threat_level
        threat_score = max(threat_score, 60)
        threat_factors.append("Excessive hyphens in domain (typo squatting pattern)")
    
    if parsed.scheme != 'https':
        threat_level = "MEDIUM" if threat_level == "LOW" else threat_level
        threat_score = max(threat_score, 50)
        threat_factors.append("No HTTPS/SSL encryption")
    
    official_patterns = ['.gov.in', '.nic.in', '.mil.in']
    if not any(pattern in domain for pattern in official_patterns):
        if 'gov' in domain or 'india' in domain or 'official' in domain:
            threat_level = "HIGH"
            threat_score = max(threat_score, 80)
            threat_factors.append("Possible domain name mimicry (looks official but isn't)")
    
    if confidence < 0.7 and is_fake:
        threat_level = "MEDIUM"
        threat_score = max(threat_score, 65)
        threat_factors.append("Low confidence fake prediction - manual review recommended")
    
    return {
        'threat_level': threat_level,
        'threat_score': threat_score,
        'threat_factors': threat_factors
    }


# ============================================================================
# AI FEATURE 3: USER GUIDANCE
# ============================================================================


def generate_user_guidance(url, is_fake, threat_level, recommendations):
    """AI Feature 3: Contextual user guidance"""
    guidance = {
        'action': 'PROCEED_WITH_CAUTION',
        'message': '',
        'dos': [],
        'donts': []
    }
    
    if not is_fake:
        guidance['action'] = 'PROCEED'
        guidance['message'] = "This appears to be an official government website."
        guidance['dos'] = [
            "You can safely enter your credentials",
            "Personal information appears safe",
            "Payment transactions are generally secure"
        ]
        guidance['donts'] = []
    else:
        if threat_level == 'CRITICAL':
            guidance['action'] = 'BLOCK_IMMEDIATELY'
            guidance['message'] = "CRITICAL THREAT: This is almost certainly a phishing/scam website"
            guidance['donts'] = [
                "DO NOT enter any personal information",
                "DO NOT share passwords or credentials",
                "DO NOT enter payment details",
                "DO NOT download any files",
                "DO NOT click on links within this site"
            ]
            guidance['dos'] = [
                "Close this page immediately",
                "Report to cybercrime authorities (cybercrime.gov.in)",
                "Report to the official government website"
            ]
        elif threat_level == 'HIGH':
            guidance['action'] = 'VERIFY_FIRST'
            guidance['message'] = "HIGH RISK: This website has suspicious characteristics"
            guidance['donts'] = [
                "DO NOT share sensitive personal information yet",
                "Avoid entering Aadhaar, PAN, or bank details",
                "Do not make any payments"
            ]
            guidance['dos'] = [
                "Verify the official government website independently",
                "Call the government agency directly to confirm",
                "Check official social media channels",
                "Look for contact information on official portal"
            ]
        else:
            guidance['action'] = 'PROCEED_WITH_CAUTION'
            guidance['message'] = "MEDIUM RISK: Some aspects of this site appear suspicious"
            guidance['donts'] = [
                "Be cautious with sensitive information",
                "Verify any requests for payment or documents"
            ]
            guidance['dos'] = [
                "Cross-check information with official sources",
                "Contact the government agency directly",
                "Use secure payment methods if needed"
            ]
    
    if recommendations:
        guidance['official_alternatives'] = recommendations
    
    return guidance


# ============================================================================
# RULE-BASED OVERRIDES
# ============================================================================


def apply_rules(url, prediction, official_prob, fake_prob, confidence):
    """Apply rule-based overrides for known scam patterns"""
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    
    job_keywords = ['vacancy', 'recruitment', 'niyukti', 'bharti', 'rojgar', 'naukri']
    if not ('.gov.in' in domain or '.nic.in' in domain):
        if any(kw in domain for kw in job_keywords):
            return 1, 0.05, 0.95, 0.95
    
    scheme_keywords = ['yojana', 'abhiyan', 'vikas', 'rashtriya', 'sarva', 'shiksha']
    if not ('.gov.in' in domain or '.nic.in' in domain):
        if any(kw in domain for kw in scheme_keywords):
            return 1, 0.08, 0.92, 0.92
    
    fake_blacklist = [
        'nchmr.com', 'nrrms.com', 'niyukti.org', 'brs.inc',
        'nchmrvacancy.com', 'nrrmsvacancy.in', 'sarvashikshaabhiyan.com',
        'nrdrm.com', 'nrdrmvacancy.com', 'heightveda.com',
        'indraprasthagasdealer.com', 'rashtriyavikasyojna.org',
        'kbkbgov.online', 'bsnltowerindia.com'
    ]
    
    if any(domain.endswith(fake) or domain == fake for fake in fake_blacklist):
        return 1, 0.01, 0.99, 0.99
    
    return prediction, official_prob, fake_prob, confidence


# ============================================================================
# ADD TO HISTORY
# ============================================================================

def add_to_history(url, result):
    """Add checked URL to history"""
    history = load_history()
    
    if url not in history:
        history[url] = {
            'count': 0,
            'first_checked': datetime.now().isoformat(),
            'last_checked': datetime.now().isoformat(),
            'verdict': 'fake' if result['is_fake'] else 'official'
        }
    
    history[url]['count'] += 1
    history[url]['last_checked'] = datetime.now().isoformat()
    
    save_history(history)


# ============================================================================
# API ENDPOINTS
# ============================================================================


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'model_loaded': model is not None,
        'version': '2.0',
        'features': ['threat_analysis', 'official_recommendations', 'user_guidance', 'feedback', 'history', 'whitelist']
    })


@app.route('/check-url', methods=['POST'])
def check_url():
    """Enhanced check URL with recommendations and threat analysis"""
    data = request.json
    url = data.get('url')
    
    if not url:
        return jsonify({'error': 'No URL provided'}), 400
    
    if model is None or scaler is None:
        return jsonify({'error': 'Model not loaded'}), 500
    
    try:
        # CRITICAL FIX: CHECK WHITELIST FIRST!
        if is_official_whitelisted(url):
            print(f"OFFICIAL WHITELISTED: {url}")
            result = {
                'url': url,
                'is_fake': False,
                'confidence': 1.0,
                'official_probability': 1.0,
                'fake_probability': 0.0,
                'user_corrected': False,
                'whitelisted': True,
                'threat_analysis': analyze_threat_level(url, 1.0, False),
                'recommendations': find_similar_official_websites(url),
                'guidance': generate_user_guidance(url, False, 'LOW', find_similar_official_websites(url))
            }
            
            add_to_history(url, result)
            print(f"SAFE (WHITELISTED) | {url[:50]}...")
            return jsonify(result)
        
        # CHECK IF USER HAS CORRECTED THIS URL BEFORE
        feedback = load_feedback()
        if url in feedback:
            correction = feedback[url]
            print(f"Using user feedback for {url}: {correction['verdict']}")
            
            result = {
                'url': url,
                'is_fake': correction['verdict'] == 'fake',
                'confidence': 0.9,
                'official_probability': 0.1 if correction['verdict'] == 'fake' else 0.9,
                'fake_probability': 0.9 if correction['verdict'] == 'fake' else 0.1,
                'user_corrected': True,
                'whitelisted': False,
                'threat_analysis': analyze_threat_level(url, 0.9, correction['verdict'] == 'fake'),
                'recommendations': find_similar_official_websites(url),
                'guidance': generate_user_guidance(url, correction['verdict'] == 'fake', 
                                                  'HIGH' if correction['verdict'] == 'fake' else 'LOW',
                                                  find_similar_official_websites(url))
            }
            
            add_to_history(url, result)
            
            status = "FAKE" if result['is_fake'] else "OFFICIAL"
            print(f"{status} (User Corrected) | {url[:50]}...")
            
            return jsonify(result)
        
        # NORMAL PREDICTION
        features = extract_features(url, suspicious_words)
        feature_df = pd.DataFrame([features])[feature_columns]
        features_scaled = scaler.transform(feature_df)
        
        prediction = model.predict(features_scaled)[0]
        
        if hasattr(model, 'predict_proba'):
            proba = model.predict_proba(features_scaled)[0]
            official_prob = float(proba[0])
            fake_prob = float(proba[1])
        else:
            official_prob = 1.0 if prediction == 0 else 0.0
            fake_prob = 1.0 if prediction == 1 else 0.0
        
        confidence = max(official_prob, fake_prob)
        
        prediction, official_prob, fake_prob, confidence = apply_rules(
            url, prediction, official_prob, fake_prob, confidence
        )
        
        recommendations = find_similar_official_websites(url)
        threat_analysis = analyze_threat_level(url, confidence, bool(prediction))
        guidance = generate_user_guidance(url, bool(prediction), threat_analysis['threat_level'], recommendations)
        
        result = {
            'url': url,
            'is_fake': bool(prediction),
            'confidence': float(confidence),
            'official_probability': float(official_prob),
            'fake_probability': float(fake_prob),
            'user_corrected': False,
            'whitelisted': False,
            'threat_analysis': threat_analysis,
            'recommendations': recommendations,
            'guidance': guidance
        }
        
        add_to_history(url, result)
        
        status = "FAKE" if prediction else "OFFICIAL"
        print(f"{status} | {url[:50]}... | Threat: {threat_analysis['threat_level']} | Conf: {confidence*100:.1f}%")
        
        return jsonify(result)
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/get-official-domains', methods=['GET'])
def get_official_domains():
    """Get list of all official government domains"""
    domains_list = []
    for service_id, service_info in OFFICIAL_GOV_DOMAINS.items():
        domains_list.append({
            'id': service_id,
            'name': service_info['name'],
            'url': service_info['url']
        })
    
    return jsonify({
        'total': len(domains_list),
        'domains': domains_list
    })


@app.route('/batch-check', methods=['POST'])
def batch_check():
    """Check multiple URLs at once"""
    data = request.json
    urls = data.get('urls', [])
    
    if not urls or len(urls) == 0:
        return jsonify({'error': 'No URLs provided'}), 400
    
    if len(urls) > 100:
        return jsonify({'error': 'Maximum 100 URLs allowed per batch'}), 400
    
    results = []
    for url in urls:
        try:
            # CHECK WHITELIST FIRST
            if is_official_whitelisted(url):
                result_item = {
                    'url': url,
                    'is_fake': False,
                    'confidence': 1.0,
                    'threat_level': 'LOW',
                    'whitelisted': True
                }
            else:
                features = extract_features(url, suspicious_words)
                feature_df = pd.DataFrame([features])[feature_columns]
                features_scaled = scaler.transform(feature_df)
                
                prediction = model.predict(features_scaled)[0]
                
                if hasattr(model, 'predict_proba'):
                    proba = model.predict_proba(features_scaled)[0]
                    official_prob = float(proba[0])
                    fake_prob = float(proba[1])
                else:
                    official_prob = 1.0 if prediction == 0 else 0.0
                    fake_prob = 1.0 if prediction == 1 else 0.0
                
                confidence = max(official_prob, fake_prob)
                prediction, official_prob, fake_prob, confidence = apply_rules(
                    url, prediction, official_prob, fake_prob, confidence
                )
                
                result_item = {
                    'url': url,
                    'is_fake': bool(prediction),
                    'confidence': float(confidence),
                    'threat_level': 'HIGH' if prediction else 'LOW',
                    'whitelisted': False
                }
            
            add_to_history(url, result_item)
            results.append(result_item)
        except Exception as e:
            results.append({
                'url': url,
                'error': str(e)
            })
    
    return jsonify({
        'total_checked': len(urls),
        'results': results
    })


@app.route('/feedback', methods=['POST'])
def submit_feedback():
    """User submits feedback to correct model prediction"""
    try:
        data = request.json
        url = data.get('url', '')
        verdict = data.get('verdict', '').lower()
        reason = data.get('reason', 'User correction')
        
        if not url or verdict not in ['fake', 'official']:
            return jsonify({'error': 'Invalid URL or verdict'}), 400
        
        feedback = load_feedback()
        feedback[url] = {
            'verdict': verdict,
            'reason': reason,
            'corrected_at': datetime.now().isoformat()
        }
        
        save_feedback(feedback)
        print(f"Feedback recorded: {url} -> {verdict.upper()}")
        
        return jsonify({
            'success': True,
            'message': f'Thank you! Marked as {verdict.upper()}',
            'url': url,
            'verdict': verdict
        })
    
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/history', methods=['GET'])
def get_history():
    """Get all checked websites history"""
    try:
        history = load_history()
        
        total_checked = len(history)
        total_checks = sum(h['count'] for h in history.values())
        fake_count = sum(1 for h in history.values() if h['verdict'] == 'fake')
        safe_count = total_checked - fake_count
        
        return jsonify({
            'total_unique_websites': total_checked,
            'total_checks': total_checks,
            'fake_websites': fake_count,
            'safe_websites': safe_count,
            'history': history
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/stats', methods=['GET'])
def get_stats():
    """Get quick statistics"""
    try:
        history = load_history()
        feedback = load_feedback()
        
        total_checked = len(history)
        fake_count = sum(1 for h in history.values() if h['verdict'] == 'fake')
        safe_count = total_checked - fake_count
        total_checks = sum(h['count'] for h in history.values())
        
        return jsonify({
            'total_unique_websites': total_checked,
            'total_checks': total_checks,
            'fake_websites': fake_count,
            'safe_websites': safe_count,
            'user_corrections': len(feedback)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============================================================================
# MAIN
# ============================================================================


if __name__ == '__main__':
    print("\n" + "="*70)
    print("ENDPOINTS:")
    print("   POST /check-url - Check website")
    print("   POST /feedback - Submit user correction")
    print("   GET /history - Get all checked websites")
    print("   GET /stats - Get quick statistics")
    print("   GET /get-official-domains - Get official domains")
    print("   POST /batch-check - Check multiple URLs")
    print("="*70)
    
    print("\nSECURITY FEATURES:")
    print(f"   Whitelist: {len(OFFICIAL_WHITELIST)} official domains")
    print("   All .gov.in domains are SAFE")
    print("   All .nic.in domains are SAFE")
    print("   All .mil.in domains are SAFE")
    print("   Rule-based overrides for known scams")
    print("   User feedback system")
    print("   Complete history tracking")
    
    print("\nServer starting on http://localhost:5000")
    print("Ready to receive requests...")
    print("Press CTRL+C to stop\n")
    
    app.run(host='localhost', port=5000, debug=True, use_reloader=False)
