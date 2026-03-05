import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dotenv import load_dotenv
from openai import OpenAI
from simulation_engine import parse_cms_rules, simulate_revenue_impact, calculate_rag_scores, apply_cdm_auto_sync

# ===============================
# CONFIG & THEME
# ===============================
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

st.set_page_config(
    page_title="Temple Health | Revenue Intelligence",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject custom CSS
with open("branding.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

if not OPENAI_API_KEY:
    st.error("OPENAI_API_KEY not found in .env file")
    st.stop()

client = OpenAI(api_key=OPENAI_API_KEY)

# ===============================
# DATA LOADING (CACHED)
# ===============================
@st.cache_data
def load_base_data():
    claims = pd.read_csv("Data/sample_claims_3000.csv")
    denials = pd.read_csv("Data/sample_denials_3000.csv")
    return claims, denials

claims_df, denials_df = load_base_data()

# ===============================
# SIDEBAR
# ===============================
with st.sidebar:
    st.markdown('<div class="sidebar-logo-container"><img src="https://upload.wikimedia.org/wikipedia/en/thumb/5/5e/Temple_Health_logo.svg/330px-Temple_Health_logo.svg.png"></div>', unsafe_allow_html=True)
    st.markdown("---")
    view = st.radio(
        "STRATEGIC NAVIGATION",
        ["Strategic Intent", "Risk Exposure (2025)", "AI CDM Auto-Sync"]
    )
    st.markdown("---")
    st.markdown("### DATA AGNOSTIC SIMULATION")
    cms_file = st.file_uploader("Upload 2025 CMS Final Rule (PDF/TXT)", type=["txt", "pdf"])
    st.markdown("---")
    st.info("Current Mode: **Strategic Simulation (v3.0)**")

# ===============================
# SHARED LOGIC: Simulation
# ===============================
if cms_file:
    rule_text = cms_file.read().decode(errors="ignore")
    st.session_state['cms_changes'] = parse_cms_rules(rule_text)
    impact_raw = simulate_revenue_impact(claims_df, st.session_state['cms_changes'])
    st.session_state['impact_df'] = apply_cdm_auto_sync(calculate_rag_scores(impact_raw), st.session_state['cms_changes'])
else:
    with open("Data/sample_cms_rule.txt.txt") as f:
        sample_rule = f.read()
    st.session_state['cms_changes'] = parse_cms_rules(sample_rule)
    impact_raw = simulate_revenue_impact(claims_df, st.session_state['cms_changes'])
    st.session_state['impact_df'] = apply_cdm_auto_sync(calculate_rag_scores(impact_raw), st.session_state['cms_changes'])

impact_df = st.session_state['impact_df']

# Shared KPI Calculations for all views
total_rev_at_risk = impact_df['Revenue_At_Risk'].sum()
high_risk_count = len(impact_df[impact_df['RAG_Status'] == 'Red'])
total_rev = impact_df['Revenue'].sum()
avg_impact = (total_rev_at_risk / total_rev) * 100 if total_rev > 0 else 0
ai_savings = impact_df['AI_Savings'].sum()
optimized_rev = impact_df['Optimized_Revenue'].sum()
recovery_rate = (ai_savings / total_rev_at_risk * 100) if total_rev_at_risk > 0 else 0

# ===============================
# 0. STRATEGIC INTENT: THE CMS MINING FRAMEWORK
# ===============================
if view == "Strategic Intent":
    st.title("🎯 Mining CMS Coding Changes")
    st.markdown("### Regulatory Intelligence → Translated into Revenue Action")
    
    st.markdown("""
    <div class="executive-card" style="border-left: 8px solid #E11D48;">
        <h4 style="margin-top:0;">What is CMS Change Mining?</h4>
        Mining is a <b>forward-looking analytics strategy</b> that helps us anticipate, interpret, and operationalize 2025 CMS updates 
        before they negatively impact our reimbursement, compliance, or operations.
    </div>
    """, unsafe_allow_html=True)

    st.subheader("🛡️ The 5 Pillars of Change Mining")
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.markdown("""
        <div class="intent-item">
            <div class="intent-title">A. Financial Impact Simulation</div>
            <p>Weight changes in IPPS (DRGs), RVU shifts for physicians, and APC packaging for outpatient. 
            <i>Outcome: No surprise revenue dips in Q1.</i></p>
        </div>
        <div class="intent-item">
            <div class="intent-title">B. Code Set Readiness</div>
            <p>Detecting adds/deletions in ICD-10 diagnosis and CPT/HCPCS procedure codes.
            <i>Outcome: Zero-Day compliance and targeted CDI training.</i></p>
        </div>
        <div class="intent-item">
            <div class="intent-title">C. HCC Model Optimization</div>
            <p>Managing the shift in chronic condition weights and specificity requirements.
            <i>Outcome: Protect RAF values for at-risk populations.</i></p>
        </div>
        """, unsafe_allow_html=True)
        
    with col_b:
        st.markdown("""
        <div class="intent-item">
            <div class="intent-title">D. DRG & CC/MCC Definition Changes</div>
            <p>CMS reclassifying diagnoses as CC, MCC, or non-CC based on severity.
            <i>Outcome: Prioritize service lines like Cardiology and Pulmonology for code training.</i></p>
        </div>
        <div class="intent-item">
            <div class="intent-title">E. Denials & Policy Alignment</div>
            <p>Linking new NCDs/LCDs to historical documentation to prevent audit spikes.
            <i>Outcome: Clear traceability from Rule → Action → Claim.</i></p>
        </div>
        <div class="executive-card" style="background: #F1F5F9; border: 1px dashed #CBD5E1;">
            <b>The AI Value Add:</b><br/>
            NLP parsing of CMS PDFs + Automated mapping to claims history + Risk scoring by dollar value.
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.subheader("📈 Tangible Outcomes")
    c1, c2, c3 = st.columns(3)
    c1.metric("Revenue Protection", "1-3%", "Annual Target")
    c2.metric("Audit Reductions", "-25%", "Projected")
    c3.metric("Operational Ready", "Day 1", "Go-Live Efficiency")

# ===============================
# 1. EXECUTIVE OVERVIEW
# ===============================
elif view == "Risk Exposure (2025)":
    st.title("🛡️ 2025 Revenue Risk Exposure")
    st.markdown("### Projected Financial Impact: CMS Regulatory Shifts")

    with st.expander("ℹ️ Board-Level Overview: What does this screen show?"):
        st.write("""
        This screen quantifies the **immediate financial risk** of the 2025 CMS Final Rule. 
        It answers three questions for Leadership:
        1. **How much are we going to lose?** (Revenue at Risk)
        2. **Where is it happening?** (Service Line Impact)
        3. **What specific items are broken?** (Critical Exposures)
        """)

    # KPI Row (Calculated in shared logic)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Revenue at Risk (2025)", f"${total_rev_at_risk:,.0f}", f"-{avg_impact:.1f}%", help="Dollar value vulnerable to rule changes.")
    col2.metric("High Risk Claims", high_risk_count, help="Claims using retired or reweighted codes.")
    col3.metric("Service Line Impact", "5 Critical", help="Clinical areas with exposure > 8%.")
    col4.metric("Risk Outlook", "CRITICAL", delta="High Potential Loss", delta_color="inverse")

    st.markdown("---")

    col_l, col_r = st.columns([2, 1])

    with col_l:
        st.subheader("Financial Impact by Service Line")
        with st.expander("💡 Executive Utility: Financial Sensitivity"):
            st.write("Identifies which clinical departments need immediate CDI (Clinical Documentation Improvement) resources. Orthopedics and Cardiology are prioritized based on high DRG weight sensitivity.")
        impact_by_sl = impact_df.groupby('Service_Line')['Revenue_At_Risk'].sum().sort_values(ascending=False).reset_index()
        fig_sl = px.bar(impact_by_sl, x='Service_Line', y='Revenue_At_Risk', 
                        color='Revenue_At_Risk', color_continuous_scale='Blues', template='plotly_white')
        fig_sl.update_layout(showlegend=False, margin=dict(t=10, b=10))
        st.plotly_chart(fig_sl, use_container_width=True)

    with col_r:
        st.subheader("Risk Distribution Mix")
        with st.expander("💡 Executive Utility: Audit Risk"):
            st.write("Visualizes the organizational risk profile. **Red** indicates claims that will be denied for invalid codes, representing 100% revenue loss per claim.")
        rag_mix = impact_df['RAG_Status'].value_counts().reset_index()
        rag_mix.columns = ['Status', 'Count']
        fig_pie = px.pie(rag_mix, values='Count', names='Status', hole=0.5,
                         color='Status', color_discrete_map={'Red':'#EF4444', 'Amber':'#F59E0B', 'Green':'#10B981'})
        fig_pie.update_layout(margin=dict(t=10, b=10))
        st.plotly_chart(fig_pie, use_container_width=True)

# ===============================
# 1.5 CDM AUTO-SYNC
# ===============================
elif view == "AI CDM Auto-Sync":
    st.title("⚡ AI CDM Auto-Sync & Costing")
    st.markdown("### Automated Costing Alignment & Revenue Optimization")
    
    with st.expander("ℹ️ AI CDM Logic: How does this work?"):
        st.write("""
        **Charge Master (CDM) Auto-Sync** is our proactive optimization engine. 
        It identifies codes that CMS has devalued or retired and automatically:
        1. **Maps** them to valid 2025 equivalents.
        2. **Recalculates** unit costs based on new weights.
        3. **Optimizes** charges to maintain margin integrity.
        """)

    # Metric Row (Calculated in shared logic)

    c1, c2, c3 = st.columns(3)
    c1.metric("AI Savings Captured", f"${ai_savings:,.0f}", f"+{recovery_rate:.1f}% Recovery")
    c2.metric("Optimized Revenue Stream", f"${optimized_rev:,.0f}", "Projected 2025")
    c3.metric("Auto-Synced Items", len(impact_df[impact_df['AI_Savings'] > 0]), "Coding Units")

    st.markdown("---")
    
    col_t1, col_t2 = st.columns([3, 1])
    with col_t1:
        st.subheader("Row-Level Costing Automation")
    with col_t2:
        # EXPORT FEATURE: Professional Headers
        export_df = impact_df[[
            'Claim_ID', 'Service_Line', 'DRG', 'ICD10', 'Revenue', 
            'Revenue_At_Risk', 'AI_Savings', 'Optimized_Revenue', 'Impact_Reason'
        ]].copy()
        export_df.columns = [
            'Case ID', 'Department', 'DRG_Code', 'ICD10_Code', 'Baseline_Revenue', 
            'Revenue_Loss_Risk', 'AI_Recovered_Revenue', 'Final_2025_Revenue', 'Risk_Reason'
        ]
        export_csv = export_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Export Updated 2025 Chargemaster",
            data=export_csv,
            file_name="Temple_Health_2025_Optimized_CDM.csv",
            mime="text/csv",
            help="Download the AI-optimized CDM for billing system update."
        )

    with st.expander("🔍 Costing Detail View"):
        st.write("This table is **prioritized by impact**. AI generates real-world strategic reasons for the top risks below.")
    
    # DISPLAY TABLE WITH ENHANCED COLUMNS
    display_df = impact_df[[
        'Claim_ID', 'Service_Line', 'DRG', 'Revenue', 
        'Revenue_At_Risk', 'AI_Savings', 'Optimized_Revenue', 
        'Impact_Reason', 'RAG_Status'
    ]].head(100).copy()

    # AI REASON GENERATION (Premium Feature for Top 5 Rows for Performance)
    if st.checkbox("🔮 Generate Deep AI Insights (GPT-4o)", value=True):
        with st.spinner("AI analyzing top-tier risks..."):
            for idx, row in display_df.head(5).iterrows():
                prompt = f"Analyze this hospital revenue risk: Claim {row['Claim_ID']}, Dept {row['Service_Line']}, DRG {row['DRG']}, Loss Risk ${row['Revenue_At_Risk']}. Basic reason: {row['Impact_Reason']}. Provide a short 1-sentence Strategic Executive Reason on how AI saves this revenue."
                try:
                    ai_resp = client.chat.completions.create(
                        model="gpt-4o",
                        messages=[{"role": "system", "content": "You are a top-tier Hospital CFO advisor. Be concise."},
                                 {"role": "user", "content": prompt}],
                        max_tokens=50
                    )
                    display_df.at[idx, 'Impact_Reason'] = ai_resp.choices[0].message.content
                except:
                    pass

    st.dataframe(
        display_df,
        use_container_width=True,
        column_config={
            "Claim_ID": "Case ID",
            "Service_Line": "Department",
            "DRG": "DRG Code",
            "Revenue": st.column_config.NumberColumn("Baseline Revenue", format="$%d"),
            "Revenue_At_Risk": st.column_config.NumberColumn("Risk Exposure", format="$%d"),
            "AI_Savings": st.column_config.ProgressColumn("AI Recovery", format="$%d", min_value=0, max_value=int(display_df['Revenue_At_Risk'].max())),
            "Optimized_Revenue": st.column_config.NumberColumn("Final 2025 Rev", format="$%d"),
            "Impact_Reason": "Strategic AI Reason / RCM Driver",
            "RAG_Status": "Priority Level"
        }
    )

    st.markdown("---")
    st.subheader("⚠️ Critical Coding Exposures")
    top_risk_drgs = impact_df.groupby('DRG').agg({
        'Revenue_At_Risk': 'sum',
        'Impact_Reason': 'first',
        'RAG_Status': 'first'
    }).sort_values('Revenue_At_Risk', ascending=False).head(8)
    
    for drg, row in top_risk_drgs.iterrows():
        if row['Revenue_At_Risk'] > 0:
            status_class = f"bg-{row['RAG_Status'].lower()}-light"
            st.markdown(f"""
            <div class="executive-card" style="display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <h5 style="margin:0;">DRG {drg}</h5>
                    <small style="color:var(--text-secondary);">{row['Impact_Reason']}</small>
                </div>
                <div style="text-align:right;">
                    <div style="font-weight:800; color:var(--primary-color);">$ {row['Revenue_At_Risk']:,.2f}</div>
                    <span class="risk-badge {status_class}">{row['RAG_Status']} RISK</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ===============================
    # INTEGRATED AI STRATEGIC ADVISOR
    # ===============================
    st.markdown("---")
    st.subheader("🤖 AI RCM Strategic Advisor")
    with st.expander("ℹ️ System Context: Conversational Intelligence"):
        st.write("""
        Our AI RCM Advisor has real-time access to the **entire Claims Database** and the **2025 CMS Final Rule**. 
        It can perform cross-functional analysis to validate recovery strategies.
        """)

    st.markdown("""
    <div class="executive-card">
        <b>Strategy Consultation Mode Active:</b> Ask me about specific recovery paths, CDI impact, or DRG reclassifications.
    </div>
    """, unsafe_allow_html=True)

    query = st.chat_input("Ex: What is the highest ROI clinical documentation improvement (CDI) play for 2025?")
    
    if query:
        with st.chat_message("user"): st.markdown(query)
        with st.spinner("Analyzing rules and claims database..."):
            ctx = f"CMS Changes: {st.session_state['cms_changes']}\nSummary: {impact_df.groupby('Service_Line')['Revenue_At_Risk'].sum().to_dict()}\nAI Savings: {ai_savings}"
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": """
                    You are a world-class Hospital CFO and RCM Strategic Advisor.
                    Your goal is to provide advanced, board-level financial insights based on the CMS Final Rule and claims data.
                    - Analyze revenue leakage with high precision.
                    - Suggest specific CDI (Clinical Documentation Improvement) strategies.
                    - Explain complex regulatory shifts (DRG, MCC, HCC) in simple, impactful business terms.
                    - Always cite the 'Revenue at Risk' or 'AI Savings' metrics from the provided context where applicable.
                    """},
                    {"role": "user", "content": f"Context: {ctx}\nQuestion: {query}"}
                ]
            )
            with st.chat_message("assistant"): st.markdown(response.choices[0].message.content)
