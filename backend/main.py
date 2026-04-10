import streamlit as st
import random
import requests
import time
import matplotlib.pyplot as plt

# Page setup
st.set_page_config(page_title="SentinelAI", layout="wide")

st.title("🛡️ SentinelAI - Cyber Defense Simulator")
st.markdown("### 🔍 AI-driven cyber attack simulation with real-time defense adaptation")

# Sidebar menu
page = st.sidebar.radio("Menu", ["User Login", "AI Security", "Attack Simulation"])

# ---------------- USER LOGIN ----------------
if page == "User Login":

    st.subheader("🔐 Secure Login")

    username = st.text_input("Username", key="login_username")
    password = st.text_input("Password", type="password", key="login_password")
    fingerprint = st.text_input("Fingerprint", key="login_fp")
    otp = st.text_input("Enter OTP", key="login_otp")

    if st.button("Generate OTP", key="generate_otp_btn"):
        st.session_state.otp = str(random.randint(100000, 999999))
        st.success(f"Generated OTP: {st.session_state.otp}")

    if st.button("Login", key="login_btn"):
        if password != "1234":
            st.error("❌ Wrong password")
        elif otp != st.session_state.get("otp", ""):
            st.error("❌ Wrong OTP")
        else:
            st.success("✅ Login successful")

# ---------------- AI SECURITY ----------------
elif page == "AI Security":

    st.subheader("🤖 AI Threat Detection")

    user_input = st.text_input("Enter activity or message", key="ai_security_input")

    if st.button("Analyze Threat", key="analyze_btn"):
        if "hack" in user_input.lower() or "attack" in user_input.lower() or "breach" in user_input.lower():
            st.error("⚠️ Threat detected")
        else:
            st.success("✅ Safe activity")

# ---------------- ATTACK SIMULATION ----------------
elif page == "Attack Simulation":

    st.subheader("🎯 Attack Simulation")

    try:
        res = requests.get("http://127.0.0.1:8000/api/state")
        data = res.json()

        st.write("### 🛠️ Security Controls")

        col1, col2 = st.columns(2)

        with col1:
            rate_limit = st.checkbox("Enable Rate Limiting", key="rate_limit_check")
            account_lock = st.checkbox("Enable Account Lock", key="account_lock_check")

        with col2:
            mfa = st.checkbox("Enable MFA", key="mfa_check")
            strong_pwd = st.checkbox("Strong Password Policy", key="strong_pwd_check")

        # Dynamic risk calculation
        risk = 100

        if rate_limit:
            risk -= 25
        if account_lock:
            risk -= 20
        if mfa:
            risk -= 30
        if strong_pwd:
            risk -= 25

        risk = max(risk, 5)

        st.metric("Risk Score", f"{risk}%")
        # 📊 Risk Comparison Graph
        st.write("### 📊 Risk Comparison")

        before_risk = 100
        after_risk = risk

        fig, ax = plt.subplots()

        labels = ["Before Security", "After Security"]
        values = [before_risk, after_risk]

        ax.bar(labels, values)
        ax.set_ylabel("Risk (%)")
        ax.set_title("Security Improvement")

        st.pyplot(fig)

        if risk > 50:
            st.error("🔴 High Risk - System Vulnerable")
        elif risk > 20:
            st.warning("🟡 Medium Risk - Needs Improvement")
        else:
            st.success("🟢 Low Risk - System Protected")

        if st.button("Run Simulation", key="run_sim_btn"):
            sim = requests.post("http://127.0.0.1:8000/api/simulate").json()
            st.info("🧠 AI Engine analyzing vulnerabilities and simulating attack paths...")
            st.write("### Simulation Logs")

            if risk > 50:
                filtered_logs = sim["logs"]
            else:
                filtered_logs = []
                for l in sim["logs"]:
                    if risk <= 50:
                        if "[CRITICAL]" in l:
                            continue
                        if "weak password" in l.lower():
                            continue
                        if "no rate limiting" in l.lower():
                            continue
                        if "bypass" in l.lower():
                            continue

                    filtered_logs.append(l)


            for log in filtered_logs:
                if risk <= 50 and "[ACTION]" in log:
                    continue

                if "[CRITICAL]" in log:
                    st.error(log)
                elif "[ACTION]" in log:
                    st.warning(log)
                elif "[RESULT]" in log:
                    st.success(log)
                else:
                    st.write(log)

                time.sleep(0.5)

            if risk > 50:
                st.error("🚨 System Breached")
            else:
                st.success("✅ System Secure")

            st.write("### 🧠 Explanation")

            if risk > 50:
                st.error("Attack succeeded due to weak security controls.")
            else:
                st.success("Attack blocked due to strong security controls.")

    except Exception:
        st.error("Backend not running. Run: uvicorn backend.api:app --reload")
        st.code("uvicorn backend.api:app --reload")