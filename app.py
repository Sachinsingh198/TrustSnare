# ============================================================================
# TRUSTSNARE - PROFESSIONAL STREAMLIT DASHBOARD V2.0
# Modern UI with AI Features (Official Recommendations, Threat Analysis)
# ENHANCED WITH: User Feedback, Website History, Real-time Stats
# ============================================================================


import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
import json
import os


# ============================================================================
# PAGE CONFIG
# ============================================================================


st.set_page_config(
    page_title="TrustSnare - Website Protection",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "TrustSnare V2.0 - AI-Powered Government Website Checker"
    }
)


# ============================================================================
# CUSTOM CSS - TRUSTSNARE BRANDING
# ============================================================================


st.markdown("""
<style>
    /* Main styling */
    .main {
        background: linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 100%);
    }
    
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #2563EB 0%, #1D4ED8 100%);
    }
    
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        color: white;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #0F172A;
    }
    
    /* Status boxes */
    .status-safe {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(52, 211, 153, 0.05) 100%);
        border-left: 4px solid #10B981;
        padding: 16px;
        border-radius: 8px;
        margin: 12px 0;
    }
    
    .status-warning {
        background: linear-gradient(135deg, rgba(245, 158, 11, 0.1) 0%, rgba(251, 191, 36, 0.05) 100%);
        border-left: 4px solid #F59E0B;
        padding: 16px;
        border-radius: 8px;
        margin: 12px 0;
    }
    
    .status-danger {
        background: linear-gradient(135deg, rgba(220, 38, 38, 0.1) 0%, rgba(248, 113, 113, 0.05) 100%);
        border-left: 4px solid #DC2626;
        padding: 16px;
        border-radius: 8px;
        margin: 12px 0;
    }
    
    .recommendation-box {
        background: linear-gradient(135deg, rgba(37, 99, 235, 0.08) 0%, rgba(255, 107, 53, 0.05) 100%);
        border-left: 3px solid #2563EB;
        padding: 12px;
        border-radius: 6px;
        margin: 10px 0;
    }
    
    .metric-card {
        background: white;
        border-radius: 8px;
        padding: 16px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
    }
</style>
""", unsafe_allow_html=True)


# ============================================================================
# SESSION STATE & CONSTANTS
# ============================================================================


if 'api_url' not in st.session_state:
    st.session_state.api_url = 'http://localhost:5000'


if 'checked_urls' not in st.session_state:
    st.session_state.checked_urls = []


# ============================================================================
# NEW: HISTORY & FEEDBACK MANAGEMENT FUNCTIONS
# ============================================================================

def get_stats_from_api():
    """Get statistics from API"""
    try:
        response = requests.get(f"{st.session_state.api_url}/stats", timeout=5)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return None

def get_history_from_api():
    """Get history from API"""
    try:
        response = requests.get(f"{st.session_state.api_url}/history", timeout=5)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return None

def submit_feedback_to_api(url, verdict, reason):
    """Submit feedback to API"""
    try:
        response = requests.post(
            f"{st.session_state.api_url}/feedback",
            json={"url": url, "verdict": verdict, "reason": reason},
            timeout=5
        )
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        st.error(f"Error: {str(e)}")
    return None

# ============================================================================
# SIDEBAR NAVIGATION (WITH NEW PAGES)
# ============================================================================


with st.sidebar:
    st.title("🛡️ TrustSnare")
    st.markdown("**AI-Powered Website Protection**")
    st.markdown("---")
    
    # API Status
    try:
        health = requests.get(f"{st.session_state.api_url}/health", timeout=2)
        if health.status_code == 200:
            st.success("✅ API Connected", icon="✅")
        else:
            st.error("❌ API Error", icon="❌")
    except:
        st.error("❌ API Offline", icon="❌")
        st.info("Make sure Flask API is running on port 5000")
    
    st.markdown("---")
    
    # NEW: Statistics from API
    stats = get_stats_from_api()
    if stats:
        st.markdown("### Website Checks Stats")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Websites Checked", stats.get('total_unique_websites', 0))
        with col2:
            st.metric("Fake Detected", stats.get('fake_websites', 0))
    
    st.markdown("---")
    
    # Navigation - UPDATED WITH NEW PAGES
    page = st.radio(
        "**Navigation**",
        ["🏠 Home", "🔍 Check URL", "📦 Batch Check", "🏛️ Official Websites", "📊 Analytics", 
         "📈 Check History", "✏️ Feedback", "ℹ️ About"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    st.markdown("### 📊 Quick Stats")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Checked URLs", len(st.session_state.checked_urls))
    with col2:
        st.metric("Accuracy", "99.94%")


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================


def check_url_with_api(url):
    """Check URL with TrustSnare API"""
    try:
        response = requests.post(
            f"{st.session_state.api_url}/check-url",
            json={"url": url},
            timeout=10
        )
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        st.error(f"API Error: {str(e)}")
    return None


def get_official_domains():
    """Fetch official government domains"""
    try:
        response = requests.get(
            f"{st.session_state.api_url}/get-official-domains",
            timeout=5
        )
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return None


def display_status_box(is_fake, confidence, threat_level):
    """Display colored status box"""
    if is_fake:
        if threat_level == 'CRITICAL':
            st.markdown(f"""
            <div class="status-danger">
                <h3>🚨 CRITICAL: Phishing Detected</h3>
                <p>This is almost certainly a phishing/scam website ({confidence*100:.1f}% confident)</p>
            </div>
            """, unsafe_allow_html=True)
        elif threat_level == 'HIGH':
            st.markdown(f"""
            <div class="status-danger">
                <h3>⚠️ WARNING: Suspicious Website</h3>
                <p>This website appears to be fake or malicious ({confidence*100:.1f}% confident)</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="status-warning">
                <h3>⚡ CAUTION: Needs Verification</h3>
                <p>This website has suspicious characteristics ({confidence*100:.1f}% confident)</p>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="status-safe">
            <h3>✅ Safe - Official Website</h3>
            <p>This appears to be a legitimate government website ({confidence*100:.1f}% confident)</p>
        </div>
        """, unsafe_allow_html=True)


def display_threat_analysis(threat_analysis):
    """Display detailed threat analysis"""
    threat_level = threat_analysis.get('threat_level', 'UNKNOWN')
    threat_score = threat_analysis.get('threat_score', 0)
    threat_factors = threat_analysis.get('threat_factors', [])
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📊 Threat Analysis")
        
        # Threat gauge
        fig_gauge = go.Figure(data=[go.Indicator(
            mode="gauge+number",
            value=threat_score,
            title={'text': "Threat Score"},
            domain={'x': [0, 1], 'y': [0, 1]},
            gauge={
                'axis': {'range': [None, 100]},
                'bar': {'color': "#DC2626"},
                'steps': [
                    {'range': [0, 25], 'color': "rgba(16, 185, 129, 0.2)"},
                    {'range': [25, 50], 'color': "rgba(245, 158, 11, 0.2)"},
                    {'range': [50, 75], 'color': "rgba(234, 88, 12, 0.2)"},
                    {'range': [75, 100], 'color': "rgba(220, 38, 38, 0.2)"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        )])
        fig_gauge.update_layout(height=300)
        st.plotly_chart(fig_gauge, use_container_width=True)
    
    with col2:
        st.metric("Threat Level", threat_level)
    
    if threat_factors:
        st.subheader("⚠️ Risk Factors")
        for factor in threat_factors:
            st.warning(f"• {factor}")


def display_recommendations(recommendations):
    """Display official website recommendations"""
    if recommendations:
        st.subheader("✅ Recommended Official Websites")
        
        for i, rec in enumerate(recommendations, 1):
            st.markdown(f"""
            <div class="recommendation-box">
                <h4>{i}. {rec['service']}</h4>
                <p><a href="{rec['url']}" target="_blank">{rec['url']}</a></p>
                <p><strong>Match Score:</strong> {rec.get('similarity_score', 'N/A')}%</p>
            </div>
            """, unsafe_allow_html=True)


# ============================================================================
# PAGE: HOME
# ============================================================================


if page == "🏠 Home":
    st.title("🛡️ Welcome to TrustSnare")
    st.markdown("### AI-Powered Government Website Authenticity Checker")
    
    st.markdown("""
    **TrustSnare** protects you from phishing scams targeting Indian government websites.
    
    ✨ **Key Features:**
    - 🎯 Official website recommendations
    - 📊 Detailed threat analysis
    - 🤖 AI-powered detection (99.94% accuracy)
    - 🔴 Real-time browser protection
    - 📈 Comprehensive analytics
    """)
    
    st.markdown("---")
    
    # Quick stats
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Accuracy", "99.94%")
    with col2:
        st.metric("Websites Verified", "16,260+")
    with col3:
        st.metric("Threat Factors", "5+")
    with col4:
        st.metric("Official Domains", "15+")
    
    st.markdown("---")
    
    # Quick check
    st.subheader("🔍 Quick Website Check")
    quick_url = st.text_input("Enter a URL to check:", placeholder="https://example.gov.in")
    
    if quick_url and st.button("Check Now", key="home_check"):
        with st.spinner("🔍 Analyzing website..."):
            result = check_url_with_api(quick_url)
            if result:
                st.session_state.checked_urls.append({
                    'url': quick_url,
                    'result': result,
                    'timestamp': datetime.now()
                })
                
                display_status_box(
                    result['is_fake'],
                    result['confidence'],
                    result.get('threat_analysis', {}).get('threat_level', 'UNKNOWN')
                )
                
                if 'threat_analysis' in result:
                    display_threat_analysis(result['threat_analysis'])
                
                if 'recommendations' in result:
                    display_recommendations(result['recommendations'])


# ============================================================================
# PAGE: CHECK URL
# ============================================================================


elif page == "🔍 Check URL":
    st.title("🔍 Check Single URL")
    
    url = st.text_input("Enter the website URL:", placeholder="https://example.com")
    
    if st.button("Analyze Website", key="analyze_single"):
        if url:
            with st.spinner("🔍 Analyzing..."):
                result = check_url_with_api(url)
                
                if result:
                    st.session_state.checked_urls.append({
                        'url': url,
                        'result': result,
                        'timestamp': datetime.now()
                    })
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Classification", "🔴 FAKE" if result['is_fake'] else "🟢 OFFICIAL")
                    with col2:
                        st.metric("Confidence", f"{result['confidence']*100:.1f}%")
                    with col3:
                        st.metric("Threat Level", result.get('threat_analysis', {}).get('threat_level', 'N/A'))
                    
                    st.markdown("---")
                    
                    tab1, tab2, tab3, tab4 = st.tabs(["Status", "Threat", "Recommendations", "Guidance"])
                    
                    with tab1:
                        display_status_box(
                            result['is_fake'],
                            result['confidence'],
                            result.get('threat_analysis', {}).get('threat_level', 'UNKNOWN')
                        )
                    
                    with tab2:
                        if 'threat_analysis' in result:
                            display_threat_analysis(result['threat_analysis'])
                    
                    with tab3:
                        if 'recommendations' in result:
                            display_recommendations(result['recommendations'])
                    
                    with tab4:
                        if 'guidance' in result:
                            guidance = result['guidance']
                            st.write(f"**Action:** {guidance.get('action', 'N/A')}")
                            st.write(f"**Message:** {guidance.get('message', '')}")
                            
                            if guidance.get('dos'):
                                st.subheader("✅ Do's:")
                                for do in guidance['dos']:
                                    st.success(do)
                            
                            if guidance.get('donts'):
                                st.subheader("❌ Don'ts:")
                                for dont in guidance['donts']:
                                    st.error(dont)


# ============================================================================
# PAGE: BATCH CHECK
# ============================================================================


elif page == "📦 Batch Check":
    st.title("📦 Batch URL Analysis")
    
    st.markdown("Check multiple URLs at once. Paste URLs separated by newlines.")
    
    urls_text = st.text_area("Enter URLs (one per line):", height=200)
    
    if st.button("Analyze All URLs"):
        urls = [url.strip() for url in urls_text.split('\n') if url.strip()]
        
        if urls:
            if len(urls) > 100:
                st.error("Maximum 100 URLs allowed")
            else:
                progress_bar = st.progress(0)
                results = []
                
                for i, url in enumerate(urls):
                    result = check_url_with_api(url)
                    if result:
                        results.append({
                            'URL': url,
                            'Status': '🔴 FAKE' if result['is_fake'] else '🟢 OFFICIAL',
                            'Confidence': f"{result['confidence']*100:.1f}%",
                            'Threat Level': result.get('threat_analysis', {}).get('threat_level', 'N/A')
                        })
                    progress_bar.progress((i + 1) / len(urls))
                
                df = pd.DataFrame(results)
                st.dataframe(df, use_container_width=True)
                
                # Statistics
                col1, col2, col3 = st.columns(3)
                fake_count = len([r for r in results if '🔴' in r['Status']])
                official_count = len(results) - fake_count
                
                with col1:
                    st.metric("Official", official_count)
                with col2:
                    st.metric("Fake", fake_count)
                with col3:
                    st.metric("Detection Rate", f"{(official_count+fake_count)/len(urls)*100:.1f}%")
                
                # Download results
                csv = df.to_csv(index=False)
                st.download_button(
                    label="Download Results as CSV",
                    data=csv,
                    file_name="batch_check_results.csv",
                    mime="text/csv"
                )


# ============================================================================
# PAGE: OFFICIAL WEBSITES
# ============================================================================


elif page == "🏛️ Official Websites":
    st.title("🏛️ Verified Government Websites")
    
    with st.spinner("Fetching official government domains..."):
        domains_data = get_official_domains()
        
        if domains_data:
            st.info(f"Total Official Domains: **{domains_data['total']}**")
            
            df_domains = pd.DataFrame(domains_data['domains'])
            
            search = st.text_input("Search official websites:", placeholder="e.g., Income Tax, Aadhaar")
            
            if search:
                df_filtered = df_domains[
                    df_domains['name'].str.contains(search, case=False, na=False) |
                    df_domains['url'].str.contains(search, case=False, na=False)
                ]
            else:
                df_filtered = df_domains
            
            st.dataframe(df_filtered, use_container_width=True, hide_index=True)


# ============================================================================
# PAGE: ANALYTICS (EXISTING)
# ============================================================================


elif page == "📊 Analytics":
    st.title("📊 Analytics Dashboard")
    
    if st.session_state.checked_urls:
        st.subheader("Your Recent Checks")
        
        checked_count = len(st.session_state.checked_urls)
        fake_count = sum(1 for item in st.session_state.checked_urls if item['result']['is_fake'])
        official_count = checked_count - fake_count
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Checked", checked_count)
        with col2:
            st.metric("Official Found", official_count)
        with col3:
            st.metric("Fake Detected", fake_count)
        
        col1, col2 = st.columns(2)
        
        with col1:
            status_counts = [official_count, fake_count]
            fig_pie = px.pie(
                values=status_counts,
                names=['Official', 'Fake'],
                title="Classification Distribution",
                color_discrete_map={'Official': '#10B981', 'Fake': '#DC2626'}
            )
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            confidences = [item['result']['confidence'] * 100 for item in st.session_state.checked_urls]
            fig_hist = px.histogram(
                x=confidences,
                nbins=10,
                title="Confidence Score Distribution",
                labels={'x': 'Confidence (%)', 'y': 'Count'}
            )
            st.plotly_chart(fig_hist, use_container_width=True)
    else:
        st.info("No URLs checked yet. Start checking URLs to see analytics.")


# ============================================================================
# NEW PAGE: CHECK HISTORY
# ============================================================================

elif page == "📈 Check History":
    st.title("📈 Website Check History")
    st.markdown("All websites checked so far with complete history")
    
    history_data = get_history_from_api()
    
    if history_data:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Unique Websites", history_data.get('total_unique_websites', 0))
        with col2:
            st.metric("Total Checks", history_data.get('total_checks', 0))
        with col3:
            st.metric("Fake Websites", history_data.get('fake_websites', 0))
        with col4:
            st.metric("Safe Websites", history_data.get('safe_websites', 0))
        
        st.markdown("---")
        
        st.subheader("All Checked Websites")
        
        history = history_data.get('history', {})
        if history:
            rows = []
            for url, data in history.items():
                rows.append({
                    'URL': url,
                    'Type': 'FAKE' if data['verdict'] == 'fake' else 'OFFICIAL',
                    'Checks': data['count'],
                    'First Checked': data.get('first_checked', '')[:10],
                    'Last Checked': data.get('last_checked', '')[:10]
                })
            
            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True, hide_index=True)
            
            csv = df.to_csv(index=False)
            st.download_button("Download History as CSV", csv, "check_history.csv", "text/csv")
        else:
            st.info("No checked websites yet")
    else:
        st.error("Could not fetch history from API")


# ============================================================================
# NEW PAGE: FEEDBACK
# ============================================================================

elif page == "✏️ Feedback":
    st.title("✏️ Submit Website Feedback")
    st.markdown("Help improve TrustSnare by correcting model misclassifications")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Report Misclassification")
        
        feedback_url = st.text_input(
            "URL that was incorrectly classified:",
            placeholder="https://example.com",
            key="feedback_url"
        )
        
        feedback_verdict = st.radio(
            "What is the correct classification?",
            ["FAKE - This is actually a phishing/fake website", "OFFICIAL - This is actually an official government website"],
            key="feedback_verdict"
        )
        
        feedback_reason = st.text_area(
            "Why was it incorrectly classified?",
            placeholder="Explain what the model got wrong...",
            height=120,
            key="feedback_reason"
        )
        
        if st.button("Submit Feedback", use_container_width=True, key="submit_feedback"):
            if not feedback_url or not feedback_reason:
                st.error("Please fill in all fields")
            else:
                verdict_value = "fake" if "FAKE" in feedback_verdict else "official"
                
                with st.spinner("Submitting feedback..."):
                    result = submit_feedback_to_api(feedback_url, verdict_value, feedback_reason)
                    
                    if result and result.get('success'):
                        st.success("Thank you! Your feedback helps improve TrustSnare")
                        st.balloons()
                    else:
                        st.error("Error submitting feedback")
    
    with col2:
        st.subheader("How It Works")
        st.info("""
        **User Feedback Loop:**
        
        1. If our model misclassifies a website, you can report it here
        2. Your feedback is stored and used for future checks
        3. Next time this URL is checked, we'll use your correction
        4. This helps improve our model accuracy over time
        
        **Examples:**
        - Website is actually phishing but marked as official
        - Website is actually official but marked as phishing
        - Government website with unusual URL structure
        """)


# ============================================================================
# PAGE: ABOUT
# ============================================================================


elif page == "ℹ️ About":
    st.title("ℹ️ About TrustSnare")
    
    st.markdown("""
    ## 🛡️ Government Website Authenticity Checker - V2.0 Enhanced
    
    ### Features
    - **Machine Learning**: AdaBoost with 99.94% accuracy
    - **AI Threat Analysis**: Multi-factor risk assessment
    - **Smart Recommendations**: Official website suggestions
    - **User Guidance**: Context-aware Do's and Don'ts
    - **Batch Processing**: Check multiple URLs
    - **Real-time Protection**: Browser extension
    - **User Feedback**: Improve model with corrections
    - **Website History**: Track all checked websites
    - **Real-time Stats**: Live statistics dashboard
    
    ### Performance
    | Metric | Value |
    |--------|-------|
    | Accuracy | 99.94% |
    | Precision | 100% |
    | Recall | 99.61% |
    | ROC-AUC | 1.0 |
    
    ### Tech Stack
    - **Backend**: Flask + Python
    - **ML**: scikit-learn (AdaBoost)
    - **Frontend**: Streamlit
    - **Extension**: Chrome Manifest V3
    
    ### Official Domains Tracked
    15+ government domains including:
    - Income Tax
    - Aadhaar (UIDAI)
    - NREGA
    - PM Awas Yojana
    - EPFO
    - Passport
    - And more...
    
    ### v2.0 Enhancements
    - User feedback system for model improvement
    - Complete website checking history tracking
    - Real-time statistics and analytics
    - CSV export capabilities
    """)
