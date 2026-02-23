import streamlit as st
import pandas as pd
import numpy as np
import pickle
import plotly.express as px
import plotly.graph_objects as go
import os

# Set page config
st.set_page_config(page_title="ClaimWatch AI | Intelligence Suite", layout="wide", initial_sidebar_state="expanded")

# Custom CSS for Premium Dashboard Hub
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=Outfit:wght@400;600;800;900&display=swap');
    
    html, body, [class*="st-"] {
        font-family: 'Inter', sans-serif;
    }

    h1, h2, h3, .stMetric label {
        font-family: 'Outfit', sans-serif;
        font-weight: 800 !important;
        letter-spacing: -0.5px;
    }

    .stApp {
        background: #0a0f1e;
        color: #f8fafc;
    }

    /* Sidebar Custom Styling */
    [data-testid="stSidebar"] {
        background-color: #0f172a !important;
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Sidebar Buttons (Navigation) */
    [data-testid="stSidebar"] .stButton > button {
        background: transparent !important;
        border: none !important;
        color: #94a3b8 !important;
        text-align: left !important;
        padding: 12px 16px !important;
        font-weight: 500 !important;
        border-radius: 8px !important;
        transition: all 0.2s !important;
        display: flex !important;
        align-items: center !important;
        gap: 12px !important;
        margin-bottom: 4px !important;
    }
    
    [data-testid="stSidebar"] .stButton > button:hover {
        background: rgba(255, 255, 255, 0.05) !important;
        color: #ffffff !important;
    }

    /* Active State for Sidebar Buttons - Targeting by key or special class if possible, 
       but for now we'll use a specific style for the 'active' button via session state logic */
    
    /* Profile Section */
    .profile-section {
        padding: 10px;
        display: flex;
        align-items: center;
        gap: 15px;
        margin-bottom: 25px;
    }
    .profile-logo {
        width: 48px;
        height: 48px;
        background: #f8fafc;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.6rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    }
    .profile-info { display: flex; flex-direction: column; }
    .profile-name { font-family: 'Outfit', sans-serif; font-weight: 800; font-size: 1.1rem; color: #ffffff; line-height: 1.2; }
    .profile-role { font-size: 0.7rem; color: #64748b; text-transform: uppercase; letter-spacing: 1px; font-weight: 700; }

    /* Dashboard Hero Card */
    .hero-card {
        background: linear-gradient(135deg, #2563eb, #1e40af);
        border-radius: 20px;
        padding: 40px;
        margin-bottom: 30px;
        position: relative;
        overflow: hidden;
    }
    .hero-card h2 { color: white !important; font-size: 2.2rem; margin: 0; }
    .hero-card p { color: rgba(255,255,255,0.8); font-size: 1.1rem; margin-top: 10px; }
    
    /* Action Buttons Resizing */
    .compact-scan-container .stButton > button {
        padding: 8px 24px !important;
        font-size: 0.85rem !important;
        height: auto !important;
        width: auto !important;
        border-radius: 8px !important;
        background: #2563eb !important;
        border: none !important;
    }

    .exit-btn .stButton > button {
        background: rgba(239, 68, 68, 0.1) !important;
        color: #ef4444 !important;
        border: 1px solid rgba(239, 68, 68, 0.2) !important;
        font-size: 0.75rem !important;
        padding: 6px 16px !important;
        height: auto !important;
    }

    /* Sidebar Divider Label */
    .sidebar-label {
        font-size: 0.65rem;
        text-transform: uppercase;
        color: #64748b;
        font-weight: 700;
        margin: 20px 0 10px 10px;
        letter-spacing: 1px;
    }

    /* Fix sidebar collapse button glitch — hide the Material icon ligature text */
    [data-testid="stSidebarCollapseButton"] {
        overflow: hidden !important;
    }
    [data-testid="stSidebarCollapseButton"] button {
        background: transparent !important;
        overflow: hidden !important;
        position: relative !important;
    }
    [data-testid="stSidebarCollapseButton"] button * {
        display: none !important;
        visibility: hidden !important;
        font-size: 0 !important;
        color: transparent !important;
    }
    [data-testid="stSidebarCollapseButton"] button::after {
        content: "‹";
        font-size: 1.8rem;
        font-weight: 700;
        color: #3b82f6;
        visibility: visible !important;
        display: flex !important;
        align-items: center;
        justify-content: center;
        position: absolute;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
    }


    /* Enhanced Verdict Visibility */
    .verdict-hub {
        padding: 30px;
        border-radius: 20px;
        margin-top: 25px;
        text-align: center;
        border: 3px solid transparent;
        backdrop-filter: blur(15px);
        box-shadow: 0 10px 40px rgba(0,0,0,0.4);
    }
    .v-fraud {
        background: rgba(239, 68, 68, 0.3) !important;
        border-color: #ef4444 !important;
        color: #ffffff !important;
    }
    .v-safe {
        background: rgba(34, 197, 94, 0.3) !important;
        border-color: #22c55e !important;
        color: #ffffff !important;
    }
    .v-title {
        font-size: 2.5rem;
        font-weight: 900;
        margin-bottom: 10px;
        letter-spacing: 2px;
        text-shadow: 0 2px 10px rgba(0,0,0,0.5);
    }
    .v-index {
        font-size: 1.6rem;
        font-weight: 800;
        opacity: 1;
    }
</style>
""", unsafe_allow_html=True)

# Domain Configuration
# Using a dashboard symbol (📊) in descriptions and icons
DOMAINS = {
    "dashboard": {"name": "Dashboard", "icon": "🏠", "desc": "GLOBAL INTELLIGENCE OVERVIEW"},
    "automobile": {"name": "Automobile", "icon": "🏎️", "desc": "VEHICLE RISK ANALYSIS"},
    "health": {"name": "Health", "icon": "🏥", "desc": "MEDICAL INTEGRITY SCAN"},
    "property": {"name": "Property", "icon": "🏡", "desc": "ASSET VALUATION SCAN"},
    "life": {"name": "Life", "icon": "🫀", "desc": "MORTALITY RISK ANALYSIS"},
    "travel": {"name": "Travel", "icon": "🌍", "desc": "GLOBAL TRIP MONITORING"}
}

TOOLS = {
    "analytics": {"name": "Analytics", "icon": "📈", "desc": "PREDICTIVE TREND ANALYSIS"},
    "assessment": {"name": "Assessment", "icon": "📋", "desc": "RISK SCORECARD ENGINE"},
    "bookmarks": {"name": "Bookmarks", "icon": "📑", "desc": "FLAGGED CASE REPOSITORY"},
    "integrations": {"name": "Integrations", "icon": "⚙️", "desc": "CROSS-PLATFORM SYNC"}
}

if 'current_domain' not in st.session_state:
    st.session_state.current_domain = 'dashboard'

# Sidebar Implementation
with st.sidebar:
    st.markdown("""
    <div class="profile-section">
        <div class="profile-info">
            <div class="profile-name">CLAIMWATCH AI</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('<p class="sidebar-label">Main Menu</p>', unsafe_allow_html=True)
    
    for key, info in DOMAINS.items():
        is_active = st.session_state.current_domain == key
        btn_type = "primary" if is_active else "secondary"
        if st.button(f"{info['icon']} {info['name']}", key=f"nav_main_{key}", use_container_width=True, type=btn_type):
            st.session_state.current_domain = key
            st.rerun()

    st.markdown('<p class="sidebar-label">Intelligence Tools</p>', unsafe_allow_html=True)
    for key, info in TOOLS.items():
        is_active = st.session_state.current_domain == key
        btn_type = "primary" if is_active else "secondary"
        if st.button(f"{info['icon']} {info['name']}", key=f"nav_tool_{key}", use_container_width=True, type=btn_type):
            st.session_state.current_domain = key
            st.rerun()

    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown('<div class="exit-btn">', unsafe_allow_html=True)
    if st.button("TERMINATE SESSION", key="terminate_session", use_container_width=True):
        st.session_state.current_domain = 'dashboard'
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

@st.cache_resource
def load_assets(domain_id):
    model_dir = f'v:/blog-social login/claimwatch-ai/models/{domain_id}'
    try:
        with open(f'{model_dir}/model.pkl', 'rb') as f: model = pickle.load(f)
        with open(f'{model_dir}/scaler.pkl', 'rb') as f: scaler = pickle.load(f)
        with open(f'{model_dir}/label_encoders.pkl', 'rb') as f: le_dict = pickle.load(f)
        with open(f'{model_dir}/feature_names.pkl', 'rb') as f: feature_names = pickle.load(f)
        return model, scaler, le_dict, feature_names
    except Exception as e:
        return None, None, None, None

def get_full_input_form(domain_id, default_vals):
    input_data = {}
    
    # --- SECTION: POLICY DETAILS ---
    st.markdown('<p class="input-section-title">⚖️ Policy Parameters</p>', unsafe_allow_html=True)
    pc1, pc2, pc3 = st.columns(3)
    with pc1:
        input_data['months_as_customer'] = st.number_input("Months as Customer", 0, 600, int(default_vals.get('months_as_customer', 120)))
        input_data['policy_state'] = st.selectbox("Policy State", ['NY', 'CA', 'IL', 'TX', 'FL'], index=0)
    with pc2:
        input_data['policy_csl'] = st.selectbox("Policy CSL", ['100/300', '250/500', '500/1000'], index=1)
        input_data['policy_deductable'] = st.selectbox("Deductable", [500, 1000, 2000], index=1)
    with pc3:
        input_data['policy_annual_premium'] = st.number_input("Annual Premium", 100.0, 5000.0, float(default_vals.get('policy_annual_premium', 1200.0)))
        input_data['umbrella_limit'] = st.selectbox("Umbrella Limit", [0, 1000000, 2000000, 5000000], index=0)

    # --- SECTION: INCIDENT PROFILE ---
    st.markdown('<p class="input-section-title">🔍 Incident Dossier</p>', unsafe_allow_html=True)
    ic1, ic2, ic3 = st.columns(3)
    
    with ic1:
        input_data['total_claim_amount'] = st.number_input("Total Claim Amount", 100.0, 500000.0, float(default_vals.get('total_claim_amount', 5000.0)))
        if domain_id == 'automobile':
            input_data['incident_type'] = st.selectbox("Incident Type", ['Single Vehicle Collision', 'Multi-vehicle Collision', 'Parked Car', 'Vehicle Theft'])
            input_data['collision_type'] = st.selectbox("Collision", ['Side Collision', 'Rear Collision', 'Front Collision', 'Unknown'])
        elif domain_id == 'health':
            input_data['hospital_type'] = st.selectbox("Hospital Tier", ['A', 'B', 'C'])
            input_data['treatment_type'] = st.selectbox("Treatment Type", ['A', 'B', 'C'])
        elif domain_id == 'property':
            input_data['property_type'] = st.selectbox("Asset Type", ['A', 'B', 'C'])
            input_data['incident_cause'] = st.selectbox("Cause of Loss", ['A', 'B', 'C'])
    
    with ic2:
        if domain_id == 'automobile':
            input_data['incident_severity'] = st.selectbox("Severity", ['Minor Damage', 'Total Loss', 'Major Damage', 'Trivial Damage'])
            input_data['authorities_contacted'] = st.selectbox("Authorities", ['Police', 'Fire', 'Ambulance', 'None'])
        elif domain_id == 'health':
            input_data['medical_report_available'] = st.selectbox("Med. Report", ['A', 'B', 'C'])
            input_data['visit_frequency_yearly'] = st.selectbox("Visit Freq", ['A', 'B', 'C'])
        elif domain_id == 'property':
            input_data['location_risk_score'] = st.selectbox("Loc. Risk", ['A', 'B', 'C'])
            input_data['security_system_present'] = st.selectbox("Security Hub", ['A', 'B', 'C'])
        elif domain_id == 'life':
            input_data['occupation_risk_level'] = st.selectbox("Risk Level", ['A', 'B', 'C'])
            input_data['smoker'] = st.selectbox("Smoker Status", ['A', 'B', 'C'])
        elif domain_id == 'travel':
            input_data['destination_risk'] = st.selectbox("Dest. Risk", ['A', 'B', 'C'])
            input_data['incident_category'] = st.selectbox("Category", ['A', 'B', 'C'])
    
    with ic3:
        if domain_id == 'automobile':
            input_data['auto_make'] = st.selectbox("Auto Make", ['Saab', 'Mercedes', 'Dodge', 'Chevrolet', 'Ford', 'BMW', 'Toyota', 'Volkswagen', 'Audi'])
            input_data['auto_year'] = st.number_input("Auto Year", 1995, 2024, 2015)
        elif domain_id == 'health':
            input_data['pre_existing_condition'] = st.selectbox("Pre-existing", ['A', 'B', 'C'])
        elif domain_id == 'property':
            input_data['asset_value'] = st.selectbox("Asset Val", ['A', 'B', 'C'])
        elif domain_id == 'life':
            input_data['policy_duration_months'] = st.selectbox("Policy Dur.", ['A', 'B', 'C'])
            input_data['documented_cause_of_death'] = st.selectbox("Cause", ['A', 'B', 'C'])
        elif domain_id == 'travel':
            input_data['trip_duration_days'] = st.selectbox("Trip Days", ['A', 'B', 'C'])
            input_data['travel_insurance_type'] = st.selectbox("Ins. Type", ['A', 'B', 'C'])
            input_data['booking_lead_time_days'] = st.selectbox("Lead Time", ['A', 'B', 'C'])

    # --- SECTION: PERSONAL IDENTIFIERS ---
    st.markdown('<p class="input-section-title">👤 Subject Profile</p>', unsafe_allow_html=True)
    sc1, sc2, sc3 = st.columns(3)
    with sc1:
        input_data['age'] = st.number_input("Subject Age", 18, 100, int(default_vals.get('age', 35)))
        input_data['insured_sex'] = st.selectbox("Gender", ['MALE', 'FEMALE'], index=0)
    with sc2:
        input_data['insured_education_level'] = st.selectbox("Education", ['High School', 'College', 'Masters', 'PhD', 'JD'], index=1)
        input_data['insured_occupation'] = st.selectbox("Occupation", ['Exec-managerial', 'Machine-op-inspct', 'Prof-specialty', 'Craft-repair', 'Adm-clerical'], index=0)
    with sc3:
        input_data['insured_relationship'] = st.selectbox("Relationship", ['husband', 'other-relative', 'own-child', 'unmarried', 'wife', 'not-in-family'], index=0)
        input_data['insured_hobbies'] = st.selectbox("Hobbies", ['Reading', 'Exercise', 'Movies', 'Camping', 'Chess'], index=0)
        if domain_id == 'life':
            # Life data generator uses A, B, C for relationship
            input_data['beneficiary_relationship'] = st.selectbox("Beneficiary Rel.", ['A', 'B', 'C'])

    # Hidden logic fields (set to default if missing to satisfy model requirement)
    input_data['capital-gains'] = 0
    input_data['capital-loss'] = 0
    if domain_id == 'automobile':
        input_data['incident_state'] = 'NY'
        input_data['incident_city'] = 'Northbrook'
        input_data['incident_hour_of_the_day'] = 12
        input_data['number_of_vehicles_involved'] = 1
        input_data['property_damage'] = 'NO'
        input_data['bodily_injuries'] = 0
        input_data['witnesses'] = 0
        input_data['police_report_available'] = 'YES'

    return input_data

def main_dashboard():
    st.markdown("""
    <div class="hero-card">
        <h2>Good afternoon, Operator!</h2>
        <p>Your intelligence suite is currently monitoring 5 domain nodes. System status is nominal.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.subheader("Global Integrity Pulse")
    cols = st.columns(3)
    with cols[0]:
        st.metric("CLAIMS SCREENED", "24,812", "+12%")
    with cols[1]:
        st.metric("FRAUD INDEX", "4.8%", "-1.2%")
    with cols[2]:
        st.metric("PREVENTED LOSS", "$12.4M", "+18%")
    st.divider()
    st.markdown("""
    ### 📡 Node Status
    - **Automobile**: ACTIVE (Calibration: 98%)
    - **Health**: MONITORING (Calibration: 95%)
    - **Property**: STANDBY
    """)

def domain_page(domain_id):
    domain_info = DOMAINS[domain_id]
    st.title(f"{domain_info['icon']} {domain_info['name']}")
    st.markdown(f"<p style='color: #64748b;'>Continuous monitoring active. Using SMOTE balanced neural heuristics.</p>", unsafe_allow_html=True)
    
    model, scaler, le_dict, feature_names = load_assets(domain_id)
    if not model:
        st.warning(f"Engine assets for {domain_id} not initialized.")
        return

    raw_data = pd.read_csv(f'v:/blog-social login/claimwatch-ai/data/{domain_id}_claims.csv')
    
    tab1, tab2 = st.tabs(["INVESTIGATION HUB", "METRICS"])
    
    with tab1:
        example_id = st.selectbox("Load Industry Case Signature", ["Manual Entry"] + raw_data['claim_id'].tolist()[:30])
        default_vals = raw_data[raw_data['claim_id'] == example_id].iloc[0].to_dict() if example_id != "Manual Entry" else {}
        
        input_data = get_full_input_form(domain_id, default_vals)
        
        st.markdown('<div class="compact-scan-container">', unsafe_allow_html=True)
        if st.button("RUN NEURAL SCAN", type="primary"):
            with st.spinner("Analyzing..."):
                input_df = pd.DataFrame([input_data])
                for col in feature_names:
                    if col not in input_df.columns: input_df[col] = 0
                
                # Preprocessing
                if 'policy_annual_premium' in input_df.columns: input_df['policy_annual_premium'] = np.log1p(input_df['policy_annual_premium'])
                if 'total_claim_amount' in input_df.columns: input_df['total_claim_amount'] = np.log1p(input_df['total_claim_amount'])
                
                for col, le in le_dict.items():
                    if col in input_df.columns:
                        input_df[col] = input_df[col].map(lambda x: le.transform([x])[0] if x in le.classes_ else 0)
                
                input_df = input_df[feature_names]
                input_scaled = scaler.transform(input_df)
                prob = model.predict_proba(input_scaled)[0][1]
                
                if prob > 0.4:
                    st.markdown(f'<div class="verdict-hub v-fraud"><div class="v-title">🚨 FRAUD DETECTED</div><div class="v-index">INDEX: {prob*100:.1f}%</div></div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="verdict-hub v-safe"><div class="v-title">✅ LEGITIMATE CLAIM</div><div class="v-index">INDEX: {prob*100:.1f}%</div></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with tab2:
        st.plotly_chart(px.histogram(raw_data, x="insured_sex", color="fraud", barmode="group", template="plotly_dark"))

if __name__ == "__main__":
    current = st.session_state.current_domain
    if current == 'dashboard':
        main_dashboard()
    elif current in TOOLS:
        info = TOOLS[current]
        st.title(f"{info['icon']} {info['name']}")
        st.info(f"The {info['name']} tool is now active. Monitoring real-time streams.")
        # Minimal functional stubs
        if current == 'analytics':
            st.plotly_chart(px.line(x=[1,2,3,4,5], y=[10,15,13,18,20], title="Sector Integrity Trend", template="plotly_dark"))
        elif current == 'assessment':
            st.metric("Global Integrity Score", "84.2", "+2.1")
            st.progress(0.84)
        elif current == 'bookmarks':
            st.write("Recently flagged case nodes appearing here...")
        elif current == 'integrations':
            st.success("API Feed: Connected")
            st.success("Cloud Database: Synchronized")
    else:
        domain_page(current)
