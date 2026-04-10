import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh
from datetime import datetime

BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="SentinelAI — Agentic Cyber Defense Platform", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=Orbitron:wght@500;700;900&display=swap');

/* Hide Streamlit Header/Footer Watermarks */
header {visibility: hidden !important;}
#MainMenu {visibility: hidden !important;}
footer {visibility: hidden !important;}

/* Global Typography: Clean modern text for reading, Cyberpunk for headers */
* {
    font-family: 'Inter', sans-serif !important;
    letter-spacing: 0.2px;
}
h1, h2, h3, h4, .st-metric-label { 
    font-family: 'Orbitron', sans-serif !important; 
    letter-spacing: 1px;
}

/* Background Atmosphere */
.stApp {
    background: radial-gradient(circle at 50% -20%, #064e3b 0%, #020617 60%) !important;
}

/* Sidebar Glassmorphism */
[data-testid="stSidebar"] {
    background: rgba(2, 6, 23, 0.6) !important;
    backdrop-filter: blur(20px) !important;
    -webkit-backdrop-filter: blur(20px) !important;
    border-right: 1px solid rgba(16, 185, 129, 0.15) !important;
}

/* Premium Dashboard Cards */
.card {
    background: linear-gradient(145deg, rgba(15, 23, 42, 0.8), rgba(2, 6, 23, 0.9));
    backdrop-filter: blur(16px);
    border: 1px solid rgba(16, 185, 129, 0.2);
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 24px;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.5), inset 0 1px 0 0 rgba(255, 255, 255, 0.05);
    transition: transform 0.3s ease, border-color 0.3s ease, box-shadow 0.3s ease;
}
.card:hover {
    transform: translateY(-4px);
    border-color: rgba(16, 185, 129, 0.5);
    box-shadow: 0 12px 40px 0 rgba(16, 185, 129, 0.15);
}

/* Dynamic Glowing Metrics */
.st-metric-value { 
    font-family: 'Orbitron', sans-serif !important;
    font-weight: 700 !important;
    font-size: 2.8rem !important;
    text-shadow: 0 0 25px rgba(16, 185, 129, 0.4);
    background: -webkit-linear-gradient(45deg, #34d399, #10b981);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

/* Cyber Edge Interactive Buttons */
div[data-testid="stButton"] > button, .stDownloadButton > button { 
    background: linear-gradient(90deg, rgba(0, 242, 254, 0.1), rgba(79, 172, 254, 0.1)) !important;
    border: 1px solid #00f2fe !important; 
    color: #4facfe !important; 
    font-family: 'Orbitron', sans-serif !important; 
    font-weight: 700 !important;
    border-radius: 8px !important;
    padding: 10px 24px !important;
    box-shadow: 0 0 15px rgba(0, 242, 254, 0.3) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
}
div[data-testid="stButton"] > button:hover, .stDownloadButton > button:hover { 
    background: linear-gradient(90deg, #00f2fe, #4facfe) !important;
    color: #ffffff !important; 
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(0, 242, 254, 0.6) !important;
}

/* Dataframe High-End Styling */
[data-testid="stDataFrame"] {
    border-radius: 12px !important;
    overflow: hidden !important;
    border: 1px solid rgba(16, 185, 129, 0.2) !important;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.4) !important;
}

/* Clean Input Fields */
.stTextInput>div>div>input {
    border-radius: 8px !important;
    background: rgba(15, 23, 42, 0.7) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    color: #e2e8f0 !important;
    transition: all 0.2s ease !important;
}
.stTextInput>div>div>input:focus {
    border-color: #10b981 !important;
    box-shadow: 0 0 0 1px #10b981 !important;
    background: rgba(15, 23, 42, 0.9) !important;
}

/* Hidden Scrollbars for seamless look */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #1e293b; border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: #10b981; }
</style>
""", unsafe_allow_html=True)

if "logged_in" not in st.session_state: st.session_state.logged_in = False
if "username" not in st.session_state: st.session_state.username = ""
if "role" not in st.session_state: st.session_state.role = ""
if "page" not in st.session_state: st.session_state.page = "Dashboard"

if st.session_state.logged_in:
    st_autorefresh(interval=3000, key="agent_refresh")

    # --- AGENTIC AI AUTO-DOWNLOADER & ALERT ENGINE ---
    if "last_report_id" not in st.session_state:
        try:
            init_res = requests.get(f"{BACKEND_URL}/api/reports").json()
            init_rep = init_res.get("reports", [])
            st.session_state.last_report_id = init_rep[0]["id"] if init_rep else 0
        except:
            st.session_state.last_report_id = 0

    try:
        cur_res = requests.get(f"{BACKEND_URL}/api/reports").json()
        cur_rep = cur_res.get("reports", [])
        if cur_rep:
            cur_id = cur_rep[0]["id"]
            if cur_id > st.session_state.last_report_id:
                st.session_state.last_report_id = cur_id
                
                # 1. Agent Popup Message (Toast)
                st.toast("⚡ Agentic AI has automatically generated & downloaded your new Security Report!", icon="🛡️")
                
                # 2. Sleek Notification Sound & Invisible Auto-Download PDF Frame
                sound_url = "https://assets.mixkit.co/active_storage/sfx/2869/2869-preview.mp3"
                st.markdown(f'''
                    <audio autoplay style="display:none;"><source src="{sound_url}" type="audio/mpeg"></audio>
                    <iframe src="{BACKEND_URL}/api/reports/{cur_id}/pdf" style="display:none;"></iframe>
                ''', unsafe_allow_html=True)
    except:
        pass

def do_login(username, password):
    try:
        r = requests.post(f"{BACKEND_URL}/api/login", json={"username": username, "password": password})
        return r.json()
    except Exception as e:
        return {"status": "failed", "message": str(e)}

# ----------------- LOGIN PAGE -----------------
if not st.session_state.logged_in:
    st.markdown("<br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.markdown("""
        <h1 style='text-align: center; color: #00f2fe; text-shadow: 0 0 25px rgba(0, 242, 254, 0.6); font-size: 3.5rem; margin-bottom: 5px; letter-spacing: 2px; display: flex; align-items: center; justify-content: center;'>
            <svg width="48" height="48" viewBox="0 0 24 24" fill="rgba(0, 242, 254, 0.1)" stroke="#00f2fe" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="filter: drop-shadow(0 0 15px rgba(0, 242, 254, 0.9)); margin-right: 15px;">
                <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
            </svg>
            SENTINEL-AI
        </h1>
        """, unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #94a3b8; font-weight: 500; font-family: Inter; margin-bottom: 40px;'>Active Threat Eradication Protocol</p>", unsafe_allow_html=True)
        
        with st.container():
            st.markdown("<div class='card' style='padding:40px;'>", unsafe_allow_html=True)
            st.markdown("<h3 style='margin-bottom:20px'>SYSTEM LOGIN</h3>", unsafe_allow_html=True)
            user_map = {
                "Admin": "admin",
                "HR Team": "hr",
                "Backend Team": "backend",
                "Security Team": "security",
                "IT Support": "it",
                "Auditor": "auditor",
                "Employee": "employee"
            }
            selected_role = st.selectbox("Assign User Identity", list(user_map.keys()))
            password = st.text_input("Decryption Key (Password)", type="password", value="1234")
            
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("AUTHENTICATE CONNECTION", use_container_width=True):
                res = do_login(user_map[selected_role], password)
                if res.get("status") == "success":
                    st.session_state.logged_in = True
                    st.session_state.username = res["username"]
                    st.session_state.role = res["role"]
                    st.rerun()
                else:
                    st.error(res.get("message"))
            st.markdown("</div>", unsafe_allow_html=True)
    st.stop()

# ----------------- NAVIGATION -----------------
user_role = st.session_state.role
headers = {"x-username": st.session_state.username}

nav_options = []
# Ensure RBAC maps perfectly to these 9 tabs
if user_role in ["admin"]:
    nav_options = ["Dashboard", "Employees", "Company Data", "Browser Extension", "Cyber Simulation", "Risk Score", "Alerts", "Reports", "Settings"]
elif user_role in ["hr_team"]:
    nav_options = ["Dashboard", "Employees", "Alerts"]
elif user_role in ["backend_team"]:
    nav_options = ["Dashboard", "Company Data", "Browser Extension", "Cyber Simulation", "Alerts"]
elif user_role in ["security_team"]:
    nav_options = ["Dashboard", "Company Data", "Cyber Simulation", "Risk Score", "Alerts", "Reports"]
elif user_role in ["it_support", "auditor"]:
    nav_options = ["Dashboard", "Alerts", "Reports"]
else:
    nav_options = ["Dashboard"]

with st.sidebar:
    st.markdown(f"<h3 style='color: #10b981; text-align: center;'>{st.session_state.username.upper()}</h3>", unsafe_allow_html=True)
    st.markdown(f"<p style='text-align: center; color: #94a3b8;'>Role: {user_role.upper()}</p>", unsafe_allow_html=True)
    st.write("---")
    
    for opt in nav_options:
        if st.button(opt, use_container_width=True):
            st.session_state.page = opt
            st.rerun()

    st.write("---")
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()

st.markdown(f"<h2>{st.session_state.page}</h2>", unsafe_allow_html=True)
st.write("---")

# ----------------- CORE TABS -----------------

if st.session_state.page == "Dashboard":
    try:
        stats = requests.get(f"{BACKEND_URL}/api/dashboard-stats").json()
        try:
            risk = requests.get(f"{BACKEND_URL}/api/risk-score").json()
            risk_score = f"{risk['after_ai']['overall']}%"
        except:
            risk_score = "N/A"
    except:
        stats = {"total_employees":0, "total_customers":0, "active_threats":0, "alerts_today":0, "system_health":{"cpu":0,"memory":0,"db_load":0}, "simulation_status":"OFFLINE"}
        risk_score = "N/A"
    
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Employees", stats.get("total_employees", 0))
    c2.metric("Total Customers", stats.get("total_customers", 0))
    c3.metric("Active Threats", stats.get("active_threats", 0))
    c4.metric("Risk Score", risk_score)
    c5.metric("AI Protection Status", "ACTIVE")
    
    st.write("---")
    g1, g2 = st.columns(2)
    
    with g1:
        st.markdown("#### Threat Detection Distribution")
        dist_data = stats.get("distribution", [])
        if dist_data:
            fig_pie = px.pie(pd.DataFrame(dist_data), values='count', names='type', hole=0.4, color_discrete_sequence=px.colors.sequential.Teal)
            fig_pie.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color="#94a3b8")
            st.plotly_chart(fig_pie, use_container_width=True)
            
    with g2:
        st.markdown("#### Cyber Attack Simulation Timeline")
        ts_data = stats.get("time_series", [])
        if ts_data and len(ts_data) > 0:
            fig_line = px.line(pd.DataFrame(ts_data), x='time', y='count', markers=True)
            fig_line.update_traces(line_color="#10b981", marker_color="#34d399")
            fig_line.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color="#94a3b8")
            st.plotly_chart(fig_line, use_container_width=True)

elif st.session_state.page == "Risk Score":
    st.markdown("### Risk Calculation Engine")
    st.write("SentinelAI calculates vulnerability dynamically. The AI autonomously blocks and isolates anomalies, mapping out an explicit comparison graph of what the risk *would* be against what it *currently* is.")
    
    try:
        risk = requests.get(f"{BACKEND_URL}/api/risk-score").json()
        before = risk["before_ai"]
        after = risk["after_ai"]
        
        categories = ['Vulnerability Score', 'Data Exposure Risk', 'Insider Threat Risk', 'Unauthorized Access Risk']
        before_scores = [before['vulnerability_score'], before['data_exposure'], before['insider_threat'], before['unauthorized_access']]
        after_scores = [after['vulnerability_score'], after['data_exposure'], after['insider_threat'], after['unauthorized_access']]
        
        c1, c2 = st.columns(2)
        c1.error(f"**Before AI Protection Overall Risk:** {before['overall']}% (High Risk)")
        c2.success(f"**After AI Protection Overall Risk:** {after['overall']}% (Low Risk)")
        
        # Side-by-side comparative Bar Chart
        fig = go.Figure(data=[
            go.Bar(name='Before AI Protection', x=categories, y=before_scores, marker_color="#ef4444"),
            go.Bar(name='After AI Protection', x=categories, y=after_scores, marker_color="#10b981")
        ])
        fig.update_layout(
            barmode='group',
            paper_bgcolor='rgba(0,0,0,0)', 
            plot_bgcolor='rgba(0,0,0,0)', 
            font_color="#94a3b8",
            title="Risk Factor Delta Comparison"
        )
        st.plotly_chart(fig, use_container_width=True)
        
    except Exception as e:
        st.error("Failed to load risk engine telemetry.")

elif st.session_state.page == "Cyber Simulation":
    st.write("Trigger the Autonomous Agent to simulate an attack vector.")
    
    col_config, col_log = st.columns([1, 2])
    with col_config:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### Offensive AI Controls")
        attack_options = ["Phishing", "Malware", "Unauthorized Login", "Data Exfiltration", "Insider Threat", "Random"]
        selected_attack = st.selectbox("Select Attack Vector", attack_options)
        
        if st.button("LAUNCH ATTACK SIMULATION", use_container_width=True):
            try:
                res = requests.post(f"{BACKEND_URL}/api/simulate", json={"attack_type": selected_attack}, headers=headers).json()
                if res.get("status") == "success":
                    st.success(f"Attack Agent Deployed: {res.get('alert_type')}")
                else:
                    st.error(f"Error: {res.get('detail')}")
            except Exception as e:
                st.error("Failed to reach agent router.")
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### Defensive AI Controls")
        defense_options = ["Auto-Isolate Endpoint", "Block IP Range", "Force Multi-Factor Auth", "Lock User Accounts", "Deploy Honeytoken", "Sanitize Network"]
        selected_defense = st.selectbox("Select Protective Countermeasure", defense_options)
        
        if st.button("LAUNCH DEFENSIVE MEASURE", use_container_width=True):
            try:
                res = requests.post(f"{BACKEND_URL}/api/simulate-defense", json={"defense_type": selected_defense}, headers=headers).json()
                if res.get("status") == "success":
                    st.success(f"Defense Deployed: {res.get('action')}")
                else:
                    st.error(f"Error: {res.get('detail')}")
            except Exception as e:
                st.error("Failed to reach agent router.")
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col_log:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### Real-Time Threat Intel")
        try:
            alerts = requests.get(f"{BACKEND_URL}/api/alerts", headers=headers).json().get("alerts", [])
            for a in alerts[:10]:
                if "Mitigated" in a["severity"]:
                    color = "#00f2fe" # Shiny Cyan for Defensive AI
                elif "High Risk" in a["severity"] or "Critical" in a["severity"]:
                    color = "#ef4444" # Red
                else:
                    color = "#f59e0b" # Orange
                    
                st.markdown(f"<span style='color:{color}'>[{a['date'][:19]}]</span> {a.get('description', a['alert_type'])}", unsafe_allow_html=True)
        except:
            st.write("Awaiting logs...")
        st.markdown('</div>', unsafe_allow_html=True)

elif st.session_state.page == "Employees":
    st.write("Enterprise Employee Directory.")
    try:
        emps = requests.get(f"{BACKEND_URL}/api/employees/{st.session_state.username}").json().get("employees", [])
        if emps:
            df = pd.DataFrame(emps)
            # Add some advanced filters simply leveraging streamlit UI
            st.markdown("### Advanced Search Filter")
            c1, c2 = st.columns(2)
            search_str = c1.text_input("Search Name / ID")
            dept_filter = c2.selectbox("Filter Department", ["All"] + list(df["department"].unique()))
            
            if search_str: df = df[df["full_name"].str.contains(search_str, case=False) | df["emp_id"].str.contains(search_str, case=False)]
            if dept_filter != "All": df = df[df["department"] == dept_filter]
            
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No employees found.")
    except Exception as e:
        st.error(f"Error fetching employees: {e}")

elif st.session_state.page == "Company Data":
    st.write("Company Common Data Vault.")
    try:
        data = requests.get(f"{BACKEND_URL}/api/company-data", headers=headers).json().get("company_data", [])
        if data:
            st.dataframe(pd.DataFrame(data), use_container_width=True)
        else:
            st.info("No company records.")
    except Exception as e:
        st.error(f"Error fetching vault: {e}")

elif st.session_state.page == "Browser Extension":
    st.markdown("### 🌐 SentinelAI Guard Fleet")
    st.write("Live logs intercepted from browser endpoints across the corporate network.")
    
    try:
        logs = requests.get(f"{BACKEND_URL}/api/extension-activity").json().get("logs", [])
        if logs:
            df_logs = pd.DataFrame(logs)
            
            # --- 3 GRAPHS SECTION ---
            st.markdown("#### Live Analytics")
            g1, g2, g3 = st.columns(3)
            
            with g1:
                # Risk Level Graph (Pie)
                risk_counts = df_logs['risk_level'].value_counts().reset_index()
                risk_counts.columns = ['Risk', 'Count']
                fig_risk = px.pie(risk_counts, values='Count', names='Risk', title="Risk Level Breakdown", hole=0.4,
                                  color='Risk', color_discrete_map={"High":"#ef4444", "Medium":"#f59e0b", "Low":"#10b981"})
                fig_risk.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color="#94a3b8", margin=dict(t=30, b=0, l=0, r=0))
                st.plotly_chart(fig_risk, use_container_width=True)
                
            with g2:
                # Threat Activity Graph (Bar)
                act_counts = df_logs['activity_type'].value_counts().reset_index()
                act_counts.columns = ['Activity', 'Count']
                fig_act = px.bar(act_counts, x='Activity', y='Count', title="Threat Activity Distribution", color_discrete_sequence=["#3b82f6"])
                fig_act.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color="#94a3b8", margin=dict(t=30, b=0, l=0, r=0))
                st.plotly_chart(fig_act, use_container_width=True)
                
            with g3:
                # Extension Activity Timeline Graph (Line)
                df_logs['ts_short'] = pd.to_datetime(df_logs['timestamp']).dt.strftime('%H:%M:%S')
                time_counts = df_logs.groupby('ts_short').size().reset_index(name='Count')
                fig_time = px.line(time_counts, x='ts_short', y='Count', title="Extension Activity Graph", markers=True, color_discrete_sequence=["#10b981"])
                fig_time.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color="#94a3b8", margin=dict(t=30, b=0, l=0, r=0))
                st.plotly_chart(fig_time, use_container_width=True)
                
            st.write("---")
            st.markdown("#### Live Activity Logs")
            display_df = df_logs[['timestamp', 'employee_name', 'department', 'activity_type', 'file_name', 'url', 'risk_level']]
            st.dataframe(display_df, use_container_width=True, hide_index=True)
        else:
            st.info("Awaiting live activity logs...")
            
    except Exception as e:
        st.error(f"Failed to connect to extension telemetry server: {e}")

elif st.session_state.page == "Alerts":
    st.markdown("### Active Threat Radar")
    st.write("Aggregated system wide alerts generated by SentinelAI.")
    try:
        alerts_data = requests.get(f"{BACKEND_URL}/api/alerts", headers=headers).json()
        if "detail" in alerts_data:
            st.error(f"Access Denied: {alerts_data['detail']}")
        else:
            alerts = alerts_data.get("alerts", [])
            if alerts:
                df = pd.DataFrame(alerts)
                st.dataframe(df, use_container_width=True)
    except Exception as e:
        st.error(f"Access Denied or Error: {e}")

elif st.session_state.page == "Reports":
    st.markdown("### 📄 Automated Threat Reports")
    st.write("Permanent vulnerability analysis records mapped by the AI Sentinel Scanner.")
    try:
        reports_data = requests.get(f"{BACKEND_URL}/api/reports").json()
        reports = reports_data.get("reports", [])
        if not reports:
            st.info("No scan reports generated yet. Attach a file in the Extension Emulator to create one.")
        else:
            for r in reports:
                # Wrap each report in a visible box
                st.markdown('<div class="card" style="padding: 15px; margin-bottom: 10px;">', unsafe_allow_html=True)
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.markdown(f"**Target:** `{r['filename']}`  |  **Time:** {r['timestamp']}")
                    st.write(f"Before AI Risk: `{r['before_risk_score']}% ({r['before_risk_level']})` ➡️ After AI: `{r['after_risk_level']}`")
                with col2:
                    pdf_url = f"{BACKEND_URL}/api/reports/{r['id']}/pdf"
                    st.markdown(f'<a href="{pdf_url}" target="_blank"><button style="width:100%; padding:8px; background:#10b981; color:#020617; border:none; border-radius:4px; cursor:pointer; font-weight:bold;">📥 PDF</button></a>', unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)
    except Exception as e:
        st.error(f"Failed to load reports: {e}")

elif st.session_state.page == "Settings":
    st.info("This module is offline in simulation mode.")