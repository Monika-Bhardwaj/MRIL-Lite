import streamlit as st
import requests
import json
import os
import sys

# Page configuration
st.set_page_config(
    page_title="MRIL-Lite",
    page_icon="🧠",
    layout="wide"
)

# Constants
API_URL = "http://127.0.0.1:8000/evaluate"

# UI Styling
st.markdown("""
<style>
    .metric-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        border-left: 5px solid #0052cc;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #172b4d;
    }
    .metric-label {
        color: #5e6c84;
        font-size: 1rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .high-risk { border-left-color: #ff5630; }
    .medium-risk { border-left-color: #ffab00; }
    .low-risk { border-left-color: #36b37e; }
    
    .claim-box {
        background: white;
        padding: 15px;
        border-radius: 8px;
        border: 1px solid #dfe1e6;
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)

st.title("🧠 Meta-Review Intelligence Layer")
st.markdown("**MRIL-Lite** | Hackathon MVP | Advanced Claim-Level AI Reasoning")
st.divider()

col1, col2 = st.columns([1, 1.5])

with col1:
    st.subheader("Manuscript Input")
    
    upload_method = st.radio("Input Method:", ["Text", "PDF Upload"], horizontal=True)
    manuscript = ""
    
    if upload_method == "Text":
        manuscript = st.text_area(
            "Paste your manuscript / abstract here:",
            height=400,
            placeholder="We propose a novel framework for..."
        )
    else:
        uploaded_file = st.file_uploader("Upload Manuscript PDF", type=["pdf"])
        if uploaded_file is not None:
            try:
                import pypdf
                reader = pypdf.PdfReader(uploaded_file)
                for page in reader.pages:
                    text = page.extract_text()
                    if text: manuscript += text + "\n"
                
                # Show preview
                with st.expander("Preview Extracted Text"):
                    st.text(manuscript[:1000] + ("..." if len(manuscript) > 1000 else ""))
            except Exception as e:
                st.error(f"Error parsing PDF: {e}")
                
    evaluate_btn = st.button("Generate Meta-Review", type="primary", use_container_width=True)

with col2:
    if evaluate_btn:
        if not manuscript.strip() or len(manuscript) < 50:
            st.error("Please provide a longer manuscript (at least 50 characters).")
        else:
            with st.spinner("Extracting claims, simulating reviewers, and analyzing risks..."):
                try:
                    response = requests.post(
                        API_URL, 
                        json={"manuscript": manuscript},
                        timeout=180
                    )
                    
                    if response.status_code == 200:
                        report = response.json()
                        st.session_state["report"] = report
                    else:
                        st.error(f"API Error ({response.status_code}): {response.text}")
                except Exception as e:
                    st.error(f"Failed to connect to API: {str(e)}")

# Display the report if it exists in session state
if "report" in st.session_state:
    report = st.session_state["report"]
    exec_summary = report["executive_summary"]
    
    st.subheader("Executive Summary")
    
    # Metrics
    m1, m2, m3 = st.columns(3)
    
    acc_prob = f"{exec_summary['acceptance_probability'] * 100:.0f}%"
    risk_level = exec_summary["risk_level"]
    risk_class = f"{risk_level.lower()}-risk"
    
    with m1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Acceptance Prob</div>
            <div class="metric-value">{acc_prob}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with m2:
        st.markdown(f"""
        <div class="metric-card {risk_class}">
            <div class="metric-label">Overall Risk</div>
            <div class="metric-value">{risk_level}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with m3:
        drivers = "<br>".join([f"• {d}" for d in exec_summary["primary_risk_drivers"]])
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Primary Drivers</div>
            <div style="text-align: left; margin-top: 10px; font-size: 0.9em; color: #5e6c84;">
                {drivers}
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    st.divider()
    
    tab1, tab2, tab3 = st.tabs(["Action Plan", "Reviewer Simulation", "Extracted Claims"])
    
    with tab1:
        st.subheader("Priority Action Plan")
        for action in report["action_plan"]:
            with st.container():
                st.markdown(f"**Rank {action['priority_rank']}**")
                
                # Find claim text
                claim_text = next((c["text"] for c in report["claims"] if c["id"] == action["claim_id"]), "Unknown")
                
                st.info(f"**Target Claim:** {claim_text}")
                st.success(f"**Recommended Action:** {action['recommended_action']}")
                st.markdown("---")
                
    with tab2:
        st.subheader("Adversarial Reviewer Critiques")
        
        # Build a lookup for claims
        claim_map = {c["id"]: c for c in report["claims"]}
        
        for analysis in report["reviewer_analysis"]:
            claim = claim_map.get(analysis["claim_id"])
            if not claim: continue
            
            with st.expander(f"{claim['type']} Claim: {claim['text'][:60]}..."):
                st.markdown(f"**Full Claim:** {claim['text']}")
                
                for r in analysis["reviews"]:
                    st.markdown(f"**Reviewer {r['reviewer']} ({r['focus_area']})**")
                    st.markdown(f"- **Weakness:** {r['weakness']}")
                    st.markdown(f"- **Severity:** {r['severity']}/5")
                    st.markdown(f"- **Rejection Risk:** {int(r['rejection_risk']*100)}%")
                    st.markdown(f"- **Suggested Fix:** {r['suggested_fix']}")
                    st.divider()
                    
    with tab3:
        st.subheader("Atomic Claim Decomposition")
        for claim in report["claims"]:
            st.markdown(f"""
            <div class="claim-box">
                <span style="background: #e3fcef; color: #064e3b; padding: 2px 8px; border-radius: 12px; font-size: 0.8em; font-weight: bold;">
                    {claim['type']}
                </span>
                <span style="color: #6b7280; font-size: 0.8em; margin-left: 10px;">ID: {claim['id']}</span>
                <p style="margin-top: 10px; margin-bottom: 0;">{claim['text']}</p>
            </div>
            """, unsafe_allow_html=True)
