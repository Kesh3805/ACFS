"""
Streamlit Frontend for AI Content Forensics Suite
"""
import streamlit as st
import requests
from PIL import Image
import io
import sys
from pathlib import Path
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime

# Page config
st.set_page_config(
    page_title="AI Content Forensics Suite",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #2c3e50;
        margin-top: 1rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
</style>
""", unsafe_allow_html=True)

# API endpoint
API_URL = "http://localhost:8000"


def check_api_status():
    """Check if API is running"""
    try:
        response = requests.get(f"{API_URL}/api/models/status")
        return response.status_code == 200, response.json()
    except:
        return False, None


def create_score_gauge(score, title):
    """Create a gauge chart for scores"""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=score * 100,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': title, 'font': {'size': 20}},
        delta={'reference': 50},
        gauge={
            'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
            'bar': {'color': "darkblue"},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 33], 'color': '#90EE90'},
                {'range': [33, 66], 'color': '#FFD700'},
                {'range': [66, 100], 'color': '#FF6B6B'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 70
            }
        }
    ))
    
    fig.update_layout(
        height=250,
        margin=dict(l=10, r=10, t=50, b=10)
    )
    
    return fig


def main():
    # Header
    st.markdown('<h1 class="main-header">🔍 AI Content Forensics Suite</h1>', 
                unsafe_allow_html=True)
    st.markdown("### Detect AI-generated content with explainability and forensic analysis")
    
    # Check API status
    api_running, api_status = check_api_status()
    
    if not api_running:
        st.error("⚠️ Backend API is not running. Please start the FastAPI server.")
        st.code("python backend/main.py", language="bash")
        return
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        st.subheader("API Status")
        if api_status:
            st.success("✅ Connected")
            st.json(api_status)
        
        st.subheader("About")
        st.info("""
        **AI Content Forensics Suite (ACFS)**
        
        A research-prototype for detecting AI-generated content with:
        - Multi-modal detection (images & text)
        - Forensic analysis (ELA, EXIF, perplexity)
        - Explainability (Grad-CAM, SHAP)
        - Reproducible reports
        """)
    
    # Main content
    tab1, tab2, tab3 = st.tabs(["📷 Image Analysis", "📝 Text Analysis", "📊 Reports"])
    
    # IMAGE ANALYSIS TAB
    with tab1:
        st.markdown('<h2 class="sub-header">Image Forensics</h2>', 
                    unsafe_allow_html=True)
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("Upload Image")
            uploaded_file = st.file_uploader(
                "Choose an image file",
                type=['jpg', 'jpeg', 'png'],
                key="image_upload"
            )
            
            if uploaded_file is not None:
                image = Image.open(uploaded_file)
                st.image(image, caption="Uploaded Image", use_container_width=True)
                
                if st.button("🔍 Analyze Image", key="analyze_image_btn"):
                    with st.spinner("Analyzing image..."):
                        try:
                            # Send to API
                            files = {'file': uploaded_file.getvalue()}
                            response = requests.post(
                                f"{API_URL}/api/analyze/image",
                                files={'file': (uploaded_file.name, uploaded_file.getvalue())}
                            )
                            
                            if response.status_code == 200:
                                results = response.json()
                                st.session_state['image_results'] = results
                                st.success("✅ Analysis complete!")
                            else:
                                st.error(f"Error: {response.text}")
                        
                        except Exception as e:
                            st.error(f"Error analyzing image: {str(e)}")
        
        with col2:
            if 'image_results' in st.session_state:
                results = st.session_state['image_results']
                
                st.subheader("Results")
                
                # Classification
                classification = results['classification']
                confidence = results['confidence']
                fused_score = results['fused_score']
                
                # Display classification with color
                if classification == "AI-Generated":
                    st.error(f"🤖 **{classification}**")
                else:
                    st.success(f"👤 **{classification}**")
                
                # Score gauge
                st.plotly_chart(
                    create_score_gauge(fused_score, "AI Generation Score"),
                    use_container_width=True
                )
                
                # Metrics
                col_a, col_b = st.columns(2)
                with col_a:
                    st.metric("Confidence", f"{confidence:.2%}")
                with col_b:
                    st.metric("Fused Score", f"{fused_score:.4f}")
                
                # Model results
                with st.expander("📊 Model Results", expanded=True):
                    for model_name, model_result in results['model_results'].items():
                        st.write(f"**{model_name.upper()} Model**")
                        ai_score = model_result.get('ai_generated', 0)
                        human_score = model_result.get('human_generated', 0)
                        
                        col_x, col_y = st.columns(2)
                        with col_x:
                            st.metric("AI Score", f"{ai_score:.4f}")
                        with col_y:
                            st.metric("Human Score", f"{human_score:.4f}")
                
                # Forensic results
                with st.expander("🔬 Forensic Analysis"):
                    forensic = results['forensic_results']
                    
                    if 'ela_analysis' in forensic:
                        st.write("**Error Level Analysis (ELA)**")
                        ela = forensic['ela_analysis']
                        stats = ela.get('statistics', {})
                        st.json(stats)
                    
                    if 'exif_analysis' in forensic:
                        st.write("**EXIF Metadata**")
                        exif = forensic['exif_analysis']
                        st.write(f"Has Metadata: {exif.get('has_metadata', False)}")
                        st.json(exif.get('ai_indicators', {}))
                
                # Explainability - Heatmap
                if 'explainability' in results and results['explainability']:
                    with st.expander("🔥 AI Detection Heatmap", expanded=True):
                        expl = results['explainability']
                        
                        if expl.get('status') == 'failed':
                            st.warning(f"⚠️ Heatmap generation failed: {expl.get('error', 'Unknown error')}")
                        elif expl.get('heatmap') is not None:
                            st.write("**Grad-CAM Visualization**")
                            st.info("Red/yellow areas show regions that the AI model focused on to make its decision.")
                            
                            # Display the heatmap visualization
                            # Note: In a real implementation, you'd decode the base64 image
                            # For now, we'll just show a placeholder
                            st.write(f"Method: {expl.get('method', 'gradcam').upper()}")
                            st.write("🔴 High AI indicators | 🟡 Medium | 🔵 Low")
                        else:
                            st.info("Heatmap visualization not available for this analysis.")
                
                # Download report
                report_id = results['report_id']
                if st.button("📄 Download Forensic Report", key="download_image_report"):
                    report_url = f"{API_URL}/api/report/{report_id}"
                    st.markdown(f"[Download Report]({report_url})")
    
    # TEXT ANALYSIS TAB
    with tab2:
        st.markdown('<h2 class="sub-header">Text Forensics</h2>', 
                    unsafe_allow_html=True)
        
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("Enter Text")
            text_input = st.text_area(
                "Paste or type text to analyze",
                height=300,
                placeholder="Enter the text you want to analyze for AI generation..."
            )
            
            if st.button("🔍 Analyze Text", key="analyze_text_btn"):
                if text_input.strip():
                    with st.spinner("Analyzing text..."):
                        try:
                            # Send to API
                            response = requests.post(
                                f"{API_URL}/api/analyze/text",
                                params={'text': text_input}
                            )
                            
                            if response.status_code == 200:
                                results = response.json()
                                st.session_state['text_results'] = results
                                st.success("✅ Analysis complete!")
                            else:
                                st.error(f"Error: {response.text}")
                        
                        except Exception as e:
                            st.error(f"Error analyzing text: {str(e)}")
                else:
                    st.warning("Please enter some text to analyze")
        
        with col2:
            if 'text_results' in st.session_state:
                results = st.session_state['text_results']
                
                st.subheader("Results")
                
                # Classification
                classification = results['classification']
                confidence = results['confidence']
                fused_score = results['fused_score']
                
                # Display classification with color
                if classification == "AI-Generated":
                    st.error(f"🤖 **{classification}**")
                else:
                    st.success(f"👤 **{classification}**")
                
                # Score gauge
                st.plotly_chart(
                    create_score_gauge(fused_score, "AI Generation Score"),
                    use_container_width=True
                )
                
                # Metrics
                col_a, col_b = st.columns(2)
                with col_a:
                    st.metric("Confidence", f"{confidence:.2%}")
                with col_b:
                    st.metric("Fused Score", f"{fused_score:.4f}")
                
                # Model results
                with st.expander("📊 Model Results", expanded=True):
                    for model_name, model_result in results['model_results'].items():
                        st.write(f"**{model_name.upper()} Model**")
                        ai_score = model_result.get('ai_generated', 0)
                        human_score = model_result.get('human_written', 0)
                        
                        col_x, col_y = st.columns(2)
                        with col_x:
                            st.metric("AI Score", f"{ai_score:.4f}")
                        with col_y:
                            st.metric("Human Score", f"{human_score:.4f}")
                
                # Forensic results
                with st.expander("🔬 Forensic Analysis"):
                    forensic = results['forensic_results']
                    
                    if 'perplexity_analysis' in forensic:
                        st.write("**Perplexity Analysis**")
                        perp = forensic['perplexity_analysis']
                        st.metric("Perplexity", f"{perp.get('perplexity', 0):.2f}")
                    
                    if 'stylometry_analysis' in forensic:
                        st.write("**Stylometric Features**")
                        stylo = forensic['stylometry_analysis']
                        st.json({k: v for k, v in stylo.items() if k != 'ai_likelihood_score'})
                
                # Explainability - Token Highlights
                if 'explainability' in results and results['explainability']:
                    with st.expander("🎯 Important Words & Phrases", expanded=True):
                        expl = results['explainability']
                        
                        if expl.get('status') == 'failed':
                            st.warning(f"⚠️ Token analysis failed: {expl.get('error', 'Unknown error')}")
                        elif expl.get('token_attributions'):
                            st.write("**Most Influential Tokens**")
                            st.info("These words/tokens had the most impact on the AI detection decision.")
                            
                            # Display top influential tokens
                            token_attrs = expl.get('token_attributions', [])[:10]
                            
                            # Create a dataframe for better display
                            import pandas as pd
                            if token_attrs:
                                df = pd.DataFrame(token_attrs)
                                
                                # Color-code by attribution strength
                                st.write("🔴 High AI indicators | 🟢 Low AI indicators")
                                
                                for idx, row in enumerate(df.itertuples(), 1):
                                    token = row.token
                                    attr = row.attribution if hasattr(row, 'attribution') else row.shap_value
                                    
                                    # Color based on attribution
                                    if attr > 0.1:
                                        color = "red"
                                        emoji = "🔴"
                                    elif attr > 0.05:
                                        color = "orange"
                                        emoji = "🟠"
                                    elif attr > 0:
                                        color = "yellow"
                                        emoji = "🟡"
                                    else:
                                        color = "green"
                                        emoji = "🟢"
                                    
                                    st.markdown(f"{idx}. {emoji} **{token}** (score: {attr:.4f})")
                        else:
                            st.info("Token attribution not available for this analysis.")
                
                # Download report
                report_id = results['report_id']
                if st.button("📄 Download Forensic Report", key="download_text_report"):
                    report_url = f"{API_URL}/api/report/{report_id}"
                    st.markdown(f"[Download Report]({report_url})")
    
    # REPORTS TAB
    with tab3:
        st.markdown('<h2 class="sub-header">Forensic Reports</h2>', 
                    unsafe_allow_html=True)
        
        st.info("📄 All generated reports are saved with reproducibility information including hashes and timestamps.")
        
        # Display recent analysis results
        if 'image_results' in st.session_state or 'text_results' in st.session_state:
            st.subheader("Recent Analysis")
            
            if 'image_results' in st.session_state:
                st.write("**Latest Image Analysis**")
                results = st.session_state['image_results']
                st.write(f"- Classification: {results['classification']}")
                st.write(f"- Confidence: {results['confidence']:.2%}")
                st.write(f"- Timestamp: {results['timestamp']}")
                st.write(f"- Report ID: {results['report_id']}")
                
                if st.button("Download Image Report", key="dl_img_report"):
                    st.markdown(f"[Download]({API_URL}/api/report/{results['report_id']})")
            
            if 'text_results' in st.session_state:
                st.write("**Latest Text Analysis**")
                results = st.session_state['text_results']
                st.write(f"- Classification: {results['classification']}")
                st.write(f"- Confidence: {results['confidence']:.2%}")
                st.write(f"- Timestamp: {results['timestamp']}")
                st.write(f"- Report ID: {results['report_id']}")
                
                if st.button("Download Text Report", key="dl_txt_report"):
                    st.markdown(f"[Download]({API_URL}/api/report/{results['report_id']})")
        else:
            st.warning("No reports available yet. Analyze some content first!")


if __name__ == "__main__":
    main()
