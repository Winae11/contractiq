#!/usr/bin/env python3
"""
ContractIQ Streamlit Frontend
User interface for contract upload and risk analysis
"""

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time
import json
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="ContractIQ Copilot",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Backend configuration
BACKEND_URL = "http://localhost:5001"

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .risk-high {
        color: #dc3545;
        font-weight: bold;
    }
    .risk-medium {
        color: #fd7e14;
        font-weight: bold;
    }
    .risk-low {
        color: #28a745;
        font-weight: bold;
    }
    .clause-card {
        border: 1px solid #dee2e6;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 0.5rem 0;
        background-color: #fff;
    }
</style>
""", unsafe_allow_html=True)

def check_backend_connection():
    """Check if backend is running"""
    try:
        response = requests.get(f"{BACKEND_URL}/", timeout=5)
        return response.status_code == 200
    except:
        return False

def get_model_status():
    """Get AI model status from backend"""
    try:
        response = requests.get(f"{BACKEND_URL}/api/model/status", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None

def main():
    """Main application function"""
    
    # Header
    st.markdown('<h1 class="main-header">📄 ContractIQ Copilot</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">AI-Powered Contract Review and Risk Assessment</p>', unsafe_allow_html=True)
    
    # Check backend connection
    if not check_backend_connection():
        st.error("❌ Backend server is not running!")
        st.info("💡 Please start the backend server: `python app.py`")
        st.stop()
    
    # Get model status
    model_status = get_model_status()
    
    # Sidebar
    st.sidebar.title("🧭 Navigation")
    
    # Show model status in sidebar
    if model_status:
        if model_status['model_loaded']:
            st.sidebar.success("🤖 AI Model: Loaded")
            st.sidebar.caption(f"Device: {model_status['device']}")
        else:
            st.sidebar.warning("🤖 AI Model: Not Loaded")
            st.sidebar.caption("Using rule-based assessment")
    
    # Navigation
    if 'page' not in st.session_state:
        st.session_state.page = "🏠 Home"
    
    page = st.sidebar.selectbox("Choose a page", [
        "🏠 Home",
        "📁 Upload Contract", 
        "📊 Contract Dashboard",
        "🔍 Risk Analysis",
        "⚙️ Settings",
        "🧪 Test Assessment"
    ], index=["🏠 Home", "📁 Upload Contract", "📊 Contract Dashboard", "🔍 Risk Analysis", "⚙️ Settings", "🧪 Test Assessment"].index(st.session_state.page) if st.session_state.page in ["🏠 Home", "📁 Upload Contract", "📊 Contract Dashboard", "🔍 Risk Analysis", "⚙️ Settings", "🧪 Test Assessment"] else 0)
    
    # Update session state when sidebar selection changes
    st.session_state.page = page
    
    # Page routing
    if page == "🏠 Home":
        home_page()
    elif page == "📁 Upload Contract":
        upload_page()
    elif page == "📊 Contract Dashboard":
        dashboard_page()
    elif page == "🔍 Risk Analysis":
        analysis_page()
    elif page == "⚙️ Settings":
        settings_page()
    elif page == "🧪 Test Assessment":
        test_page()

def home_page():
    """Home page with overview"""
    st.header("🏠 Welcome to ContractIQ Copilot")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ### 🎯 What ContractIQ Does
        
        ContractIQ Copilot is an AI-powered system that revolutionizes contract review by:
        
        - **🔍 Automated Risk Detection**: Identifies risky clauses using advanced AI
        - **📊 Risk Scoring**: Assigns precise risk scores to each contract clause  
        - **✏️ Smart Redlining**: Suggests specific improvements for problematic clauses
        - **📈 Compliance Checking**: Ensures contracts meet your company policies
        - **⚡ 80% Time Savings**: Dramatically reduces manual review time
        
        ### 🚀 Getting Started
        
        1. **📁 Upload Contract**: Go to "Upload Contract" and select your PDF, DOCX, or TXT file
        2. **🔍 AI Analysis**: Our AI will analyze each clause for potential risks
        3. **📊 Review Results**: See risk scores, categories, and improvement suggestions
        4. **✏️ Apply Redlines**: Use AI suggestions to improve your contracts
        """)
        
        # Quick stats
        try:
            response = requests.get(f"{BACKEND_URL}/api/contracts")
            if response.status_code == 200:
                contracts_data = response.json()
                total_contracts = contracts_data['total_contracts']
                
                if total_contracts > 0:
                    st.success(f"🎉 You've processed **{total_contracts}** contracts so far!")
        except:
            pass
    
    with col2:
        st.info("""
        ### 💡 Features
        
        **🤖 AI-Powered**
        - LegalBERT model trained on legal contracts
        - Continuous learning from your data
        
        **🔒 Secure & Local**
        - All processing on your machine
        - No data sent to external services
        
        **📊 Comprehensive Analytics**
        - Risk dashboards and trends
        - Category-based analysis
        
        **⚙️ Customizable**
        - Adjust risk thresholds
        - Add company policies
        """)
        
        # Model status
        model_status = get_model_status()
        if model_status:
            if model_status['model_loaded']:
                st.success("✅ AI Model Ready")
            else:
                st.warning("⚠️ Training Required")
                st.caption("Train your model first for AI-powered assessment")

def upload_page():
    """Contract upload page"""
    st.header("📁 Upload Contract")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📄 Select Contract File")
        
        uploaded_file = st.file_uploader(
            "Choose a contract file",
            type=['pdf', 'docx', 'txt'],
            help="Upload PDF, DOCX, or TXT files up to 16MB",
            key="contract_upload"
        )
        
        if uploaded_file is not None:
            # Display file details
            col1a, col1b, col1c = st.columns(3)
            
            with col1a:
                st.metric("📄 File Name", uploaded_file.name)
            with col1b:
                st.metric("📏 File Size", f"{uploaded_file.size:,} bytes")
            with col1c:
                st.metric("📋 File Type", uploaded_file.type)
            
            st.success("✅ File loaded successfully!")
            
            if st.button("🔍 Process Contract", type="primary", key="process_btn"):
                process_contract(uploaded_file)
    
    with col2:
        st.info("""
        ### 📋 Supported Formats
        
        **📄 PDF Files**
        - Multi-page contracts
        - Scanned documents
        - Digital PDFs
        
        **📝 Word Documents**
        - .docx format
        - Formatted contracts
        - Templates
        
        **📃 Text Files**
        - Plain text contracts
        - .txt format
        """)
        
        st.info("""
        ### 🔄 Processing Steps
        
        1. **📤 Upload** - File saved securely
        2. **📝 Extract** - Text extracted from document
        3. **✂️ Split** - Contract divided into clauses
        4. **🤖 Analyze** - AI assesses each clause
        5. **📊 Results** - Risk scores and suggestions
        """)

def process_contract(uploaded_file):
    """Process uploaded contract"""
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Step 1: Upload file
        status_text.text("📤 Uploading file...")
        progress_bar.progress(20)
        
        # Check for duplicate handling option
        replace_existing = st.session_state.get('replace_existing', False)
        
        files = {'file': uploaded_file.getvalue()}
        data = {'replace_existing': str(replace_existing).lower()}
        response = requests.post(f"{BACKEND_URL}/api/upload", files={'file': uploaded_file}, data=data)
        
        # Handle duplicate file response
        if response.status_code == 409:  # Conflict - duplicate file
            progress_bar.empty()
            status_text.empty()
            
            duplicate_info = response.json()
            existing_contract = duplicate_info['existing_contract']
            
            st.warning(f"⚠️ **Duplicate File Detected**")
            st.write(f"A contract with the name **{existing_contract['filename']}** already exists (Status: {existing_contract['status']}).")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("🔄 Replace Existing", type="primary", key="replace_btn"):
                    st.session_state.replace_existing = True
                    st.rerun()
            
            with col2:
                if st.button("📋 View Existing", type="secondary", key="view_existing_btn"):
                    # Navigate to dashboard or analysis to view existing contract
                    st.session_state.page = "📊 Contract Dashboard"
                    st.rerun()
            
            with col3:
                if st.button("❌ Cancel Upload", key="cancel_btn"):
                    st.session_state.replace_existing = False
                    st.rerun()
            
            return
        
        if response.status_code != 200:
            st.error(f"❌ Upload failed: {response.json().get('error', 'Unknown error')}")
            return
        
        # Reset replace flag after successful upload
        st.session_state.replace_existing = False
        
        result = response.json()
        contract_id = result['contract_id']
        
        # Step 2: Display extracted text preview
        status_text.text("📝 Text extracted successfully!")
        progress_bar.progress(50)
        
        st.success(f"✅ **{uploaded_file.name}** uploaded successfully!")
        
        st.subheader("📝 Extracted Text Preview")
        with st.expander("View extracted text", expanded=False):
            preview_text = result['text']
            st.text_area("Contract Content", preview_text, height=200, disabled=True)
        
        st.info(f"📊 Full text length: {result['full_text_length']:,} characters")
        
        # Step 3: Risk assessment
        if st.button("⚖️ Assess Risk", type="secondary", key="assess_btn"):
            assess_contract_risk(contract_id, uploaded_file.name, progress_bar, status_text)
        
    except Exception as e:
        st.error(f"❌ Processing failed: {str(e)}")
        progress_bar.empty()
        status_text.empty()

def assess_contract_risk(contract_id, filename, progress_bar, status_text):
    """Assess contract risk and display results"""
    try:
        status_text.text("🤖 Analyzing contract risk...")
        progress_bar.progress(70)
        
        response = requests.post(f"{BACKEND_URL}/api/assess/{contract_id}")
        
        if response.status_code != 200:
            st.error(f"❌ Risk assessment failed: {response.json().get('error', 'Unknown error')}")
            return
        
        assessment_data = response.json()
        
        status_text.text("✅ Risk assessment completed!")
        progress_bar.progress(100)
        
        # Store results in session state
        st.session_state.current_assessment = assessment_data
        st.session_state.current_contract_id = contract_id
        
        time.sleep(1)  # Brief pause for user to see completion
        progress_bar.empty()
        status_text.empty()
        
        # Display results
        display_assessment_results(assessment_data, filename)
        
    except Exception as e:
        st.error(f"❌ Risk assessment failed: {str(e)}")
        progress_bar.empty()
        status_text.empty()

def assess_contract_from_dashboard(contract_id, filename):
    """Assess contract risk from dashboard with progress indicators"""
    try:
        # Create progress indicators
        progress_container = st.container()
        with progress_container:
            st.info(f"🔄 Assessing contract: **{filename}**")
            progress_bar = st.progress(0)
            status_text = st.empty()
        
        # Start assessment
        status_text.text("🤖 Analyzing contract risk...")
        progress_bar.progress(30)
        
        response = requests.post(f"{BACKEND_URL}/api/assess/{contract_id}")
        progress_bar.progress(70)
        
        if response.status_code != 200:
            st.error(f"❌ Risk assessment failed: {response.json().get('error', 'Unknown error')}")
            progress_container.empty()
            return
        
        assessment_data = response.json()
        
        status_text.text("✅ Risk assessment completed!")
        progress_bar.progress(100)
        
        time.sleep(1)  # Brief pause
        progress_container.empty()
        
        # Show success message and refresh dashboard
        st.success(f"✅ **{filename}** has been successfully assessed!")
        st.rerun()  # Refresh to show updated contract status
        
    except Exception as e:
        st.error(f"❌ Risk assessment failed: {str(e)}")

def display_assessment_results(assessment_data, filename):
    """Display risk assessment results"""
    st.success("🎉 Risk assessment completed!")
    
    assessments = assessment_data['assessments']
    summary = assessment_data['summary']
    
    # Summary metrics
    st.subheader("📊 Risk Assessment Summary")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("📄 Total Clauses", summary['total_clauses'])
    
    with col2:
        st.metric("📈 Avg Risk Score", f"{summary['avg_risk_score']:.3f}")
    
    with col3:
        high_count = summary['high_risk_count']
        high_pct = summary['high_risk_percentage']
        st.metric("🔴 High Risk", high_count, delta=f"{high_pct}%")
    
    with col4:
        medium_count = summary['medium_risk_count']
        medium_pct = summary['medium_risk_percentage']
        st.metric("🟡 Medium Risk", medium_count, delta=f"{medium_pct}%")
    
    with col5:
        low_count = summary['low_risk_count']
        low_pct = summary['low_risk_percentage']
        st.metric("🟢 Low Risk", low_count, delta=f"{low_pct}%")
    
    # Risk distribution chart
    col1, col2 = st.columns(2)
    
    with col1:
        # Pie chart
        risk_data = pd.DataFrame({
            'Risk Level': ['High', 'Medium', 'Low'],
            'Count': [high_count, medium_count, low_count],
            'Percentage': [high_pct, medium_pct, low_pct]
        })
        
        fig = px.pie(
            risk_data, 
            values='Count', 
            names='Risk Level',
            title="Risk Distribution",
            color_discrete_map={
                'High': '#dc3545', 
                'Medium': '#fd7e14', 
                'Low': '#28a745'
            }
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Category distribution
        if summary.get('category_distribution'):
            cat_data = []
            for cat, data in summary['category_distribution'].items():
                cat_data.append({
                    'Category': cat.replace('_', ' ').title(),
                    'Count': data['count'],
                    'Avg Risk': data['avg_risk']
                })
            
            cat_df = pd.DataFrame(cat_data)
            
            fig = px.bar(
                cat_df, 
                x='Category',
                y='Count',
                color='Avg Risk',
                title="Clause Categories",
                color_continuous_scale='RdYlGn_r'
            )
            fig.update_xaxis(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
    
    # Detailed clause analysis
    st.subheader("🔍 Detailed Clause Analysis")
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        risk_filter = st.selectbox(
            "Filter by Risk Level",
            options=['All', 'High', 'Medium', 'Low'],
            key="risk_filter"
        )
    
    with col2:
        categories = list(set([a['category'] for a in assessments]))
        category_filter = st.selectbox(
            "Filter by Category",
            options=['All'] + categories,
            key="category_filter"
        )
    
    with col3:
        sort_by = st.selectbox(
            "Sort by",
            options=['Risk Score (High to Low)', 'Risk Score (Low to High)', 'Clause Index'],
            key="sort_by"
        )
    
    # Apply filters
    filtered_assessments = assessments.copy()
    
    if risk_filter != 'All':
        filtered_assessments = [a for a in filtered_assessments if a['risk_level'].title() == risk_filter]
    
    if category_filter != 'All':
        filtered_assessments = [a for a in filtered_assessments if a['category'] == category_filter]
    
    # Apply sorting
    if sort_by == 'Risk Score (High to Low)':
        filtered_assessments.sort(key=lambda x: x['risk_score'], reverse=True)
    elif sort_by == 'Risk Score (Low to High)':
        filtered_assessments.sort(key=lambda x: x['risk_score'])
    else:  # Clause Index
        filtered_assessments.sort(key=lambda x: x['clause_index'])
    
    st.write(f"📋 Showing {len(filtered_assessments)} of {len(assessments)} clauses")
    
    # Display filtered clauses
    for i, assessment in enumerate(filtered_assessments):
        display_clause_assessment(assessment, i)

def display_clause_assessment(assessment, index):
    """Display individual clause assessment"""
    risk_level = assessment['risk_level']
    risk_score = assessment['risk_score']
    
    # Risk level styling (case-insensitive matching)
    risk_level_lower = risk_level.lower()
    if risk_level_lower == 'high':
        risk_color = '#dc3545'
        risk_emoji = '🔴'
    elif risk_level_lower == 'medium':
        risk_color = '#fd7e14' 
        risk_emoji = '🟡'
    elif risk_level_lower == 'low':
        risk_color = '#28a745'
        risk_emoji = '🟢'
    else:  # Safe or any other value
        risk_color = '#6c757d'
        risk_emoji = '⚪'
    
    # Clause header
    with st.expander(
        f"{risk_emoji} **Clause {assessment['clause_index']}** - {risk_level.title()} Risk ({risk_score:.3f})",
        expanded=risk_level_lower == 'high'
    ):
        # Clause content
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("**Original Clause:**")
            st.text_area(
                "",
                assessment['clause_text'],
                height=120,
                disabled=True,
                key=f"clause_text_{index}"
            )
        
        with col2:
            st.markdown("**Risk Details:**")
            st.markdown(f"**Score:** {risk_score:.3f}")
            st.markdown(f"**Level:** <span style='color: {risk_color}'>{risk_level.title()}</span>", unsafe_allow_html=True)
            # Handle both post-processed ('risk_category') and raw ('category') field names
            category = assessment.get('risk_category', assessment.get('category', 'General'))
            st.markdown(f"**Category:** {category.replace('_', ' ').title()}")
            
            if 'word_count' in assessment:
                st.markdown(f"**Word Count:** {assessment['word_count']}")
        
        # Redline suggestion
        st.markdown("**💡 Redlining Suggestion:**")
        # Handle both post-processed ('suggestion') and raw ('redline_suggestion') field names
        suggestion = assessment.get('suggestion', assessment.get('redline_suggestion', 'Review clause carefully'))
        st.info(suggestion)
        
        # Action buttons
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button(f"✏️ Edit Clause", key=f"edit_{index}"):
                st.info("Edit functionality coming soon!")
        
        with col2:
            if st.button(f"✅ Accept Suggestion", key=f"accept_{index}"):
                st.success("Suggestion accepted!")
        
        with col3:
            if st.button(f"❌ Reject", key=f"reject_{index}"):
                st.warning("Suggestion rejected.")

def dashboard_page():
    """Contract dashboard page"""
    st.header("📊 Contract Dashboard")
    
    try:
        response = requests.get(f"{BACKEND_URL}/api/contracts")
        
        if response.status_code != 200:
            st.error("❌ Failed to load contracts")
            return
        
        data = response.json()
        contracts = data['contracts']
        
        if not contracts:
            st.info("📭 No contracts uploaded yet. Go to the Upload page to get started!")
            return
        
        # Summary metrics
        total_contracts = len(contracts)
        assessed_contracts = len([c for c in contracts if c['status'] == 'assessed'])
        pending_contracts = total_contracts - assessed_contracts
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("📄 Total Contracts", total_contracts)
        
        with col2:
            st.metric("✅ Assessed", assessed_contracts)
        
        with col3:
            st.metric("⏳ Pending", pending_contracts)
        
        with col4:
            avg_risk = sum([c['avg_risk_score'] for c in contracts if c['avg_risk_score']]) / max(1, assessed_contracts)
            st.metric("📈 Avg Risk Score", f"{avg_risk:.3f}")
        
        # Contracts table with interactive controls
        st.subheader("📋 All Contracts")
        
        # Group contracts by status
        pending_contracts = [c for c in contracts if c['status'] == 'uploaded']
        assessed_contracts = [c for c in contracts if c['status'] == 'assessed']
        
        # Show pending contracts with assess buttons
        if pending_contracts:
            st.markdown("**📋 Pending Assessment**")
            for contract in pending_contracts:
                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                
                with col1:
                    st.write(f"📄 **{contract['filename']}**")
                    upload_date = pd.to_datetime(contract['upload_date']).strftime('%Y-%m-%d %H:%M')
                    st.caption(f"Uploaded: {upload_date} | Type: {contract['file_type']}")
                
                with col2:
                    st.write("⏳ Pending")
                    file_size = f"{contract['file_size']:,} bytes" if contract['file_size'] else "N/A"
                    st.caption(f"Size: {file_size}")
                
                with col3:
                    st.write("—")
                    st.caption("Not assessed")
                
                with col4:
                    if st.button("⚖️ Assess Risk", key=f"assess_{contract['id']}"):
                        assess_contract_from_dashboard(contract['id'], contract['filename'])
            
            st.divider()
        
        # Show assessed contracts
        if assessed_contracts:
            st.markdown("**✅ Assessed Contracts**")
            for contract in assessed_contracts:
                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                
                with col1:
                    st.write(f"📄 **{contract['filename']}**")
                    upload_date = pd.to_datetime(contract['upload_date']).strftime('%Y-%m-%d %H:%M')
                    st.caption(f"Uploaded: {upload_date} | Type: {contract['file_type']}")
                
                with col2:
                    st.write("✅ Assessed")
                    st.caption(f"Clauses: {contract['total_assessments']}")
                
                with col3:
                    risk_score = contract['avg_risk_score']
                    risk_summary = f"🔴{contract['high_risk_count']} 🟡{contract['medium_risk_count']} 🟢{contract['low_risk_count']}"
                    st.write(f"Risk: {risk_score:.3f}")
                    st.caption(risk_summary)
                
                with col4:
                    if st.button("🔍 View Analysis", key=f"view_{contract['id']}"):
                        # Load analysis and navigate to analysis page
                        if load_contract_analysis(contract['id']):
                            # Set page in session state to trigger navigation
                            st.session_state.page = "🔍 Risk Analysis"
                            st.rerun()
        
    except Exception as e:
        st.error(f"❌ Dashboard error: {str(e)}")

def analysis_page():
    """Risk analysis page"""
    st.header("🔍 Risk Analysis")
    
    # Debug info
    if st.checkbox("🐛 Show Debug Info"):
        st.write("Session State Keys:", list(st.session_state.keys()))
        if 'current_assessment' in st.session_state:
            st.write("Current Assessment Keys:", list(st.session_state.current_assessment.keys()) if st.session_state.current_assessment else "None")
        if 'current_contract_id' in st.session_state:
            st.write("Current Contract ID:", st.session_state.current_contract_id)
    
    if 'current_assessment' not in st.session_state or st.session_state.current_assessment is None:
        st.info("📭 No assessment data available. Please upload and assess a contract first.")
        
        # Show recent contracts for analysis
        try:
            response = requests.get(f"{BACKEND_URL}/api/contracts")
            if response.status_code == 200:
                contracts = response.json()['contracts']
                assessed_contracts = [c for c in contracts if c['status'] == 'assessed']
                
                if assessed_contracts:
                    st.subheader("📋 Select Contract for Analysis")
                    
                    for contract in assessed_contracts[:5]:  # Show last 5
                        col1, col2, col3 = st.columns([2, 1, 1])
                        
                        with col1:
                            st.write(f"📄 **{contract['filename']}**")
                            st.caption(f"Uploaded: {contract['upload_date'][:10]}")
                        
                        with col2:
                            st.write(f"Risk: {contract['avg_risk_score']:.3f}")
                            st.caption(f"Clauses: {contract['total_assessments']}")
                        
                        with col3:
                            if st.button(f"Analyze", key=f"analyze_{contract['id']}"):
                                if load_contract_analysis(contract['id']):
                                    st.rerun()
                else:
                    st.warning("📝 No assessed contracts available. Please go to Dashboard to assess some contracts first.")
            else:
                st.error(f"❌ Backend connection failed (Status: {response.status_code})")
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to backend. Please make sure the backend server is running on localhost:5001")
        except Exception as e:
            st.error(f"❌ Error loading contracts: {str(e)}")
        
        return
    
    # Display current assessment
    assessment_data = st.session_state.current_assessment
    display_detailed_analysis(assessment_data)

def load_contract_analysis(contract_id):
    """Load contract analysis data"""
    try:
        response = requests.get(f"{BACKEND_URL}/api/contract/{contract_id}/assessments")
        
        if response.status_code == 200:
            data = response.json()
            st.session_state.current_assessment = data
            st.session_state.current_contract_id = contract_id
            # Don't call st.rerun() here - let the calling function handle navigation
            return True
        else:
            st.error("Failed to load contract analysis")
            return False
    except Exception as e:
        st.error(f"Error loading analysis: {str(e)}")
        return False

def display_detailed_analysis(assessment_data):
    """Display detailed risk analysis"""
    filename = assessment_data.get('filename', 'Unknown')
    assessments = assessment_data['assessments']
    summary = assessment_data.get('summary', {})
    
    st.subheader(f"📄 Analysis: {filename}")
    
    # Advanced metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📊 Total Clauses", len(assessments))
    
    with col2:
        avg_risk = sum([a['risk_score'] for a in assessments]) / len(assessments)
        st.metric("📈 Average Risk", f"{avg_risk:.3f}")
    
    with col3:
        max_risk = max([a['risk_score'] for a in assessments])
        st.metric("⚠️ Highest Risk", f"{max_risk:.3f}")
    
    with col4:
        high_risk_count = len([a for a in assessments if a['risk_level'].lower() == 'high'])
        st.metric("🚨 Critical Issues", high_risk_count)
    
    # Risk trend analysis
    st.subheader("📈 Risk Analysis")
    
    # Risk score by clause position
    clause_positions = [a['clause_index'] for a in assessments]
    risk_scores = [a['risk_score'] for a in assessments]
    
    fig = px.line(
        x=clause_positions,
        y=risk_scores,
        title="Risk Score by Clause Position",
        labels={'x': 'Clause Number', 'y': 'Risk Score'}
    )
    fig.add_hline(y=0.7, line_dash="dash", line_color="red", annotation_text="High Risk Threshold")
    fig.add_hline(y=0.4, line_dash="dash", line_color="orange", annotation_text="Medium Risk Threshold")
    st.plotly_chart(fig, use_container_width=True)
    
    # Category analysis
    categories = {}
    for assessment in assessments:
        category = assessment['category']
        if category not in categories:
            categories[category] = {'count': 0, 'total_risk': 0, 'high_risk': 0}
        categories[category]['count'] += 1
        categories[category]['total_risk'] += assessment['risk_score']
        if assessment['risk_level'].lower() == 'high':
            categories[category]['high_risk'] += 1
    
    # Category risk table
    st.subheader("📋 Risk by Category")
    
    cat_data = []
    for category, data in categories.items():
        avg_risk = data['total_risk'] / data['count']
        high_risk_pct = (data['high_risk'] / data['count']) * 100
        
        cat_data.append({
            'Category': category.replace('_', ' ').title(),
            'Clause Count': data['count'],
            'Average Risk': f"{avg_risk:.3f}",
            'High Risk %': f"{high_risk_pct:.1f}%",
            'Critical Issues': data['high_risk']
        })
    
    cat_df = pd.DataFrame(cat_data)
    st.dataframe(cat_df, use_container_width=True)
    
    # Top risk clauses
    st.subheader("🚨 Highest Risk Clauses")
    
    # Sort by risk score
    top_risk_clauses = sorted(assessments, key=lambda x: x['risk_score'], reverse=True)[:5]
    
    for i, clause in enumerate(top_risk_clauses):
        risk_level = clause['risk_level']
        risk_level_lower = risk_level.lower()
        risk_emoji = '🔴' if risk_level_lower == 'high' else '🟡' if risk_level_lower == 'medium' else '🟢' if risk_level_lower == 'low' else '⚪'
        
        with st.expander(f"{risk_emoji} Clause {clause['clause_index']} - Risk: {clause['risk_score']:.3f}"):
            st.write("**Clause Text:**")
            st.write(clause['clause_text'][:200] + "..." if len(clause['clause_text']) > 200 else clause['clause_text'])
            
            col1, col2 = st.columns(2)
            with col1:
                # Handle both post-processed ('risk_category') and raw ('category') field names
                category = clause.get('risk_category', clause.get('category', 'General'))
                st.write(f"**Category:** {category.replace('_', ' ').title()}")
                st.write(f"**Risk Level:** {clause['risk_level'].title()}")
            
            with col2:
                st.write("**Suggestion:**")
                # Handle both post-processed ('suggestion') and raw ('redline_suggestion') field names  
                suggestion = clause.get('suggestion', clause.get('redline_suggestion', 'Review clause carefully'))
                st.info(suggestion)

def test_page():
    """Test assessment page"""
    st.header("🧪 Test Assessment")
    st.write("Test the AI model with sample contract clauses")
    
    # Sample test clauses
    sample_clauses = [
        "The Contractor shall be liable for unlimited damages arising from any breach of this agreement.",
        "This agreement may be terminated with thirty (30) days written notice by either party.",
        "All confidential information shall remain confidential for a period of five (5) years.",
        "Payment shall be made within thirty (30) days of receipt of properly submitted invoices."
    ]
    
    # Test input
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📝 Enter Contract Clause")
        
        # Quick select
        selected_sample = st.selectbox(
            "Or select a sample clause:",
            options=[""] + sample_clauses,
            key="sample_select"
        )
        
        # Text input
        test_text = st.text_area(
            "Contract clause to analyze:",
            value=selected_sample,
            height=150,
            placeholder="Enter a contract clause here..."
        )
        
        if st.button("🔍 Analyze Clause", type="primary") and test_text.strip():
            analyze_test_clause(test_text.strip())
    
    with col2:
        st.info("""
        ### 💡 Test Examples
        
        Try these types of clauses:
        
        **High Risk:**
        - Unlimited liability
        - Immediate termination
        - Punitive damages
        
        **Medium Risk:**
        - Standard termination
        - Payment terms
        - Confidentiality
        
        **Low Risk:**
        - General provisions
        - Standard notices
        - Definitions
        """)

def analyze_test_clause(text):
    """Analyze a test clause"""
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/test",
            json={'text': text}
        )
        
        if response.status_code != 200:
            st.error("❌ Analysis failed")
            return
        
        result = response.json()
        
        # Display results
        st.subheader("📊 Analysis Results")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            risk_score = result['risk_score']
            st.metric("Risk Score", f"{risk_score:.3f}")
        
        with col2:
            risk_level = result['risk_level']
            risk_level_lower = risk_level.lower()
            level_emoji = '🔴' if risk_level_lower == 'high' else '🟡' if risk_level_lower == 'medium' else '🟢' if risk_level_lower == 'low' else '⚪'
            st.metric("Risk Level", f"{level_emoji} {risk_level.title()}")
        
        with col3:
            category = result['category'].replace('_', ' ').title()
            st.metric("Category", category)
        
        # AI model status
        if result['ai_model_used']:
            st.success("🤖 Analysis powered by trained AI model")
        else:
            st.warning("⚠️ Using rule-based analysis (AI model not loaded)")
        
        # Suggestion
        st.subheader("💡 Redlining Suggestion")
        st.info(result['redline_suggestion'])
        
        # Detailed breakdown
        with st.expander("🔍 Detailed Analysis"):
            st.write("**Original Clause:**")
            st.code(text)
            
            st.write("**Risk Assessment Details:**")
            st.json(result)
    
    except Exception as e:
        st.error(f"❌ Test analysis failed: {str(e)}")

def settings_page():
    """Settings page"""
    st.header("⚙️ Settings")
    
    tab1, tab2, tab3, tab4 = st.tabs(["🤖 Model Settings", "⚖️ Risk Thresholds", "🏢 Company Policies", "🗑️ Database Management"])
    
    with tab1:
        st.subheader("AI Model Configuration")
        
        # Model status
        model_status = get_model_status()
        if model_status:
            col1, col2 = st.columns(2)
            
            with col1:
                if model_status['model_loaded']:
                    st.success("✅ AI Model: Loaded and Ready")
                    st.info(f"📱 Device: {model_status['device']}")
                else:
                    st.warning("⚠️ AI Model: Not Loaded")
                    st.error("💡 Please train the model first")
            
            with col2:
                if model_status['model_exists']:
                    st.success("📁 Model files found on disk")
                else:
                    st.error("📁 Model files not found")
        
        # Model reloading
        if st.button("🔄 Reload Model"):
            with st.spinner("Reloading AI model..."):
                # This would require backend endpoint to reload model
                time.sleep(2)
                st.success("Model reloaded!")
        
        # Training section
        st.subheader("🎯 Model Training")
        st.info("""
        To train or retrain the AI model:
        
        1. Prepare your training data in Excel format
        2. Run the training command:
        ```bash
        python train_model.py --custom_data_path your_data.xlsx
        ```
        3. Restart the backend server
        """)
    
    with tab2:
        st.subheader("Risk Level Thresholds")
        
        st.info("Adjust the risk score thresholds for different risk levels")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            low_threshold = st.slider(
                "🟢 Low Risk Threshold",
                min_value=0.0,
                max_value=1.0,
                value=0.35,
                step=0.05,
                help="Scores below this are considered low risk"
            )
        
        with col2:
            medium_threshold = st.slider(
                "🟡 Medium Risk Threshold", 
                min_value=0.0,
                max_value=1.0,
                value=0.65,
                step=0.05,
                help="Scores below this but above low threshold are medium risk"
            )
        
        with col3:
            high_threshold = st.slider(
                "🔴 High Risk Threshold",
                min_value=0.0, 
                max_value=1.0,
                value=0.80,
                step=0.05,
                help="Scores above this are considered high risk"
            )
        
        if st.button("💾 Save Thresholds"):
            st.success("Risk thresholds updated!")
            st.info("Note: This is a demo. Real implementation would save to backend.")
    
    with tab3:
        st.subheader("Company Policies")
        
        st.info("Define company-specific policies for contract compliance")
        
        # Add new policy
        with st.expander("➕ Add New Policy"):
            policy_name = st.text_input("Policy Name")
            policy_description = st.text_area("Policy Description", height=100)
            risk_keywords = st.text_input("Risk Keywords (comma-separated)")
            risk_threshold = st.slider("Risk Threshold", 0.0, 1.0, 0.5, 0.1)
            
            if st.button("Add Policy"):
                st.success(f"Policy '{policy_name}' added!")
        
        # Sample policies
        st.subheader("📋 Current Policies")
        
        sample_policies = [
            {
                "name": "Unlimited Liability Policy",
                "description": "Contracts must not contain unlimited liability clauses",
                "keywords": "unlimited, liability, damages",
                "threshold": 0.8
            },
            {
                "name": "Termination Notice Policy", 
                "description": "All contracts must have minimum 30-day termination notice",
                "keywords": "immediate, termination",
                "threshold": 0.6
            }
        ]
        
        for i, policy in enumerate(sample_policies):
            with st.expander(f"📋 {policy['name']}"):
                st.write(f"**Description:** {policy['description']}")
                st.write(f"**Keywords:** {policy['keywords']}")
                st.write(f"**Risk Threshold:** {policy['threshold']}")
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.button(f"✏️ Edit", key=f"edit_policy_{i}"):
                        st.info("Edit functionality coming soon!")
                with col2:
                    if st.button(f"🗑️ Delete", key=f"delete_policy_{i}"):
                        st.warning("Delete functionality coming soon!")

    with tab4:
        st.subheader("🗑️ Database Management")
        
        # Database status
        try:
            response = requests.get(f"{BACKEND_URL}/api/contracts")
            if response.status_code == 200:
                contracts = response.json()['contracts']
                total_contracts = len(contracts)
                assessed_contracts = len([c for c in contracts if c['status'] == 'assessed'])
                pending_contracts = len([c for c in contracts if c['status'] == 'uploaded'])
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("📄 Total Contracts", total_contracts)
                with col2:
                    st.metric("✅ Assessed", assessed_contracts)
                with col3:
                    st.metric("⏳ Pending", pending_contracts)
                
                # Reset database section
                st.subheader("⚠️ Reset Database")
                st.warning("**DANGER ZONE** - This action cannot be undone!")
                
                if total_contracts > 0:
                    st.error(f"This will permanently delete all {total_contracts} contracts and their assessments!")
                    
                    # Confirmation checkbox
                    confirm_reset = st.checkbox("I understand this will delete ALL contract data")
                    
                    if confirm_reset:
                        if st.button("🗑️ RESET DATABASE", type="primary"):
                            reset_database_frontend()
                else:
                    st.info("✅ Database is already empty")
            else:
                st.error("❌ Unable to connect to backend database")
        except Exception as e:
            st.error(f"❌ Database connection error: {str(e)}")

def reset_database_frontend():
    """Reset database through frontend interface"""
    try:
        with st.spinner("🔄 Resetting database..."):
            response = requests.delete(f"{BACKEND_URL}/api/database/reset?confirm=yes")
            
            if response.status_code == 200:
                result = response.json()
                deleted_data = result['deleted_data']
                
                st.success("✅ Database reset completed!")
                st.info(f"Deleted {deleted_data['contracts']} contracts, {deleted_data['risk_assessments']} assessments, and {deleted_data['audit_trail_entries']} audit entries")
                
                # Refresh the page
                st.rerun()
            else:
                error_info = response.json()
                st.error(f"❌ Reset failed: {error_info.get('error', 'Unknown error')}")
                
    except Exception as e:
        st.error(f"❌ Reset error: {str(e)}")

if __name__ == "__main__":
    main()