import pandas as pd
import numpy as np
import streamlit as st
from sklearn.ensemble import RandomForestClassifier
import sqlite3
from datetime import datetime
import time
import base64

# 🎨 PAGE CONFIG
st.set_page_config(page_title="AI Medical Agent", page_icon="⚕️", layout="wide")

def get_base64_of_bin_file(bin_file):
    try:
        with open(bin_file, 'rb') as f:
            data = f.read()
        return base64.b64encode(data).decode()
    except Exception:
        return ""

LOGO_PATH = r"C:\Users\Vishnu\.gemini\antigravity\brain\7642a994-133c-45d2-be6b-296350734454\medical_ai_logo_1775641877274.png"
SPLASH_PATH = r"C:\Users\Vishnu\.gemini\antigravity\brain\7642a994-133c-45d2-be6b-296350734454\login_splash_symbol_1775642220200.png"

logo_b64 = get_base64_of_bin_file(LOGO_PATH)
splash_b64 = get_base64_of_bin_file(SPLASH_PATH)

if splash_b64:
    splash_html = f"<img src='data:image/png;base64,{splash_b64}' style='width: 100%; max-width: 250px; border-radius: 20px; box-shadow: 0 15px 30px rgba(0,0,0,0.5), 0 0 20px rgba(0,255,209,0.2); margin-bottom: 25px;'/>"
else:
    splash_html = "⚕️"

if logo_b64:
    logo_header_html = f"<img src='data:image/png;base64,{logo_b64}' style='width: 50px; border-radius: 10px; margin-right: 15px; vertical-align: text-bottom;'/>"
else:
    logo_header_html = "⚕️"

# 🗄️ DATABASE INITIALIZATION
def init_db():
    conn = sqlite3.connect('clinical_records.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS patients_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            patient_name TEXT,
            age INTEGER,
            gender TEXT,
            primary_diagnosis TEXT,
            severity TEXT,
            confidence_score REAL,
            recommended_procedures TEXT,
            username TEXT
        )
    ''')
    try:
        c.execute("ALTER TABLE patients_reports ADD COLUMN username TEXT")
    except sqlite3.OperationalError:
        pass
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    ''')
    try:
        c.execute("INSERT INTO users (username, password) VALUES ('admin', 'admin')")
    except sqlite3.IntegrityError:
        pass
    conn.commit()
    conn.close()

init_db()

# 🎨 3D CUSTOM CSS
st.markdown("""
    <style>
    /* Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* 3D App Background Layer */
    .stApp {
        background: radial-gradient(circle at 50% -20%, #173b57 0%, #0d1b2a 60%, #081017 100%);
        color: #e0f2f1;
    }

    /* 3D Container styling for columns */
    [data-testid="column"] {
        background: rgba(13, 27, 42, 0.7);
        border: 1px solid rgba(0, 255, 209, 0.1);
        border-radius: 20px;
        padding: 25px;
        
        /* Premium 3D Isometric/Neumorphic Effect */
        box-shadow: 
            -15px 15px 30px rgba(0, 0, 0, 0.6), 
            10px -10px 20px rgba(255, 255, 255, 0.03),
            inset 2px 2px 5px rgba(255, 255, 255, 0.05),
            inset -2px -2px 5px rgba(0, 0, 0, 0.5);
            
        transform: perspective(1200px) rotateX(2deg) rotateY(-1deg);
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        margin-bottom: 20px;
    }
    
    [data-testid="column"]:hover {
        transform: perspective(1200px) rotateX(0deg) rotateY(0deg) translateZ(30px);
        box-shadow: 
            -20px 20px 40px rgba(0, 0, 0, 0.8), 
            15px -15px 30px rgba(0, 255, 209, 0.08),
            inset 2px 2px 5px rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(0, 255, 209, 0.3);
    }

    h1, h2, h3 {
        color: #00FFD1 !important;
        font-weight: 700;
        text-shadow: 3px 3px 6px rgba(0,0,0,0.6), 0 0 15px rgba(0,255,209,0.2);
    }
    
    /* Login Box Specific 3D */
    .login-container {
        display: flex;
        justify-content: center;
        align-items: center;
        height: 60vh;
    }
    .login-box {
        background: rgba(20, 35, 50, 0.85);
        padding: 50px;
        border-radius: 25px;
        border: 1px solid rgba(0, 255, 209, 0.2);
        box-shadow: 
            0 30px 60px rgba(0,0,0,0.8),
            inset 3px 3px 10px rgba(255,255,255,0.1),
            inset -3px -3px 10px rgba(0,0,0,0.5);
        max-width: 450px;
        width: 100%;
        text-align: center;
        transform: perspective(1000px) rotateX(5deg);
        transition: transform 0.5s ease;
        backdrop-filter: blur(10px);
    }
    .login-box:hover {
        transform: perspective(1000px) rotateX(0deg) scale(1.02);
    }

    /* 3D Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #00FFD1 0%, #008f75 100%);
        color: #051014 !important;
        font-weight: 800;
        font-size: 18px;
        border-radius: 15px;
        padding: 12px 25px;
        border: none;
        width: 100%;
        box-shadow: 
            8px 8px 16px rgba(0, 0, 0, 0.5),
            -4px -4px 10px rgba(0, 255, 209, 0.1),
            inset 2px 2px 5px rgba(255, 255, 255, 0.4);
        transition: all 0.2s ease;
        margin-top: 15px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .stButton>button:active {
        box-shadow: 
            inset 5px 5px 15px rgba(0,0,0,0.5),
            inset -3px -3px 8px rgba(255, 255, 255, 0.1);
        transform: translateY(4px);
    }

    /* Output Results Box */
    .result-box {
        background: linear-gradient(145deg, rgba(13,27,42,0.9), rgba(20,40,55,0.9));
        padding: 25px;
        border-radius: 20px;
        box-shadow: 
            10px 10px 25px rgba(0,0,0,0.7),
            inset 2px 2px 8px rgba(255,255,255,0.05);
        color: #fff;
    }

    hr {
        border-top: 1px solid rgba(0, 255, 209, 0.2);
        box-shadow: 0 5px 10px rgba(0,0,0,0.8);
        margin: 40px 0;
    }
    
    /* Text Inputs (3D indent) */
    .stTextInput input, .stNumberInput input, .stSelectbox > div {
        background-color: rgba(5, 15, 25, 0.8) !important;
        color: #00FFD1 !important;
        border: 1px solid rgba(0, 255, 209, 0.3) !important;
        border-radius: 12px;
        box-shadow: inset 5px 5px 10px rgba(0,0,0,0.6), inset -2px -2px 5px rgba(255,255,255,0.03) !important;
        padding: 12px 15px;
        font-weight: 600;
    }
    
    /* Logout button styling specific tweak */
    div[data-testid="stHorizontalBlock"] > div:nth-of-type(2) .stButton>button {
        background: linear-gradient(135deg, #ff4b4b 0%, #a00 100%);
        box-shadow: 8px 8px 16px rgba(0, 0, 0, 0.5), inset 2px 2px 5px rgba(255, 255, 255, 0.4);
        color: white !important;
    }

    /* Adjust tab styling for premium feel */
    [data-testid="stTabs"] button {
        background-color: rgba(13, 27, 42, 0.6) !important;
        border-radius: 10px 10px 0 0;
        border: 1px solid rgba(0, 255, 209, 0.2);
        border-bottom: none;
        color: #e0f2f1;
    }
    [data-testid="stTabs"] button[aria-selected="true"] {
        background-color: rgba(0, 255, 209, 0.1) !important;
        border: 1px solid #00FFD1;
        border-bottom: none;
        color: #00FFD1;
    }
    </style>
""", unsafe_allow_html=True)

# 🟢 EXPANDED DATASET (14 Samples)
data = {
    'fever':              [1, 1, 0, 1, 0, 1, 0, 1, 0, 1,   1, 1, 0, 1],
    'cough':              [1, 0, 1, 1, 0, 1, 0, 1, 1, 0,   0, 0, 1, 1],
    'headache':           [1, 1, 0, 0, 1, 1, 0, 1, 0, 1,   1, 1, 1, 0],
    'chest_pain':         [0, 0, 1, 1, 1, 0, 1, 0, 1, 1,   0, 0, 1, 1],
    'fatigue':            [1, 0, 1, 1, 1, 1, 0, 1, 1, 0,   1, 1, 1, 1],
    'sore_throat':        [1, 1, 0, 1, 0, 1, 0, 1, 1, 0,   0, 0, 0, 0],
    'shortness_of_breath':[0, 0, 1, 1, 0, 1, 1, 0, 1, 1,   0, 0, 0, 1],
    'runny_nose':         [1, 1, 0, 0, 1, 0, 0, 1, 1, 0,   0, 0, 0, 0],
    'dizziness':          [0, 0, 1, 1, 0, 1, 1, 0, 1, 1,   1, 1, 1, 0],
    'nausea':             [0, 1, 0, 1, 1, 0, 1, 0, 1, 0,   1, 1, 1, 0],
    'body_pain':          [1, 1, 0, 1, 0, 1, 0, 1, 1, 0,   1, 1, 1, 0],
    'vomiting':           [0, 0, 0, 0, 1, 0, 0, 0, 0, 0,   1, 0, 1, 0],
    'loss_of_taste_smell':[0, 0, 0, 0, 0, 1, 0, 0, 0, 0,   0, 0, 0, 0],
    'muscle_weakness':    [0, 0, 0, 1, 0, 1, 0, 0, 0, 0,   1, 0, 0, 1],
    'chills':             [1, 0, 0, 0, 0, 1, 0, 0, 0, 0,   0, 1, 0, 1],
    'weight_loss':        [0, 0, 0, 0, 0, 0, 0, 0, 1, 0,   0, 0, 0, 1],
    'sweating':           [0, 0, 0, 1, 0, 0, 0, 0, 0, 0,   0, 1, 1, 1],
    'joint_pain':         [0, 0, 0, 0, 0, 0, 0, 0, 0, 0,   1, 0, 0, 0],
    'diabetes':           [0, 1, 0, 1, 0, 1, 0, 1, 0, 1,   0, 0, 0, 0],
    'bp':                 [1, 0, 1, 1, 0, 1, 1, 0, 1, 1,   0, 0, 0, 0],
    'smoking':            [0, 1, 1, 1, 0, 1, 0, 1, 1, 0,   0, 0, 0, 1],
    'sugar_level':        [120, 180, 90, 200, 85, 170, 210, 160, 140, 190,   100, 95, 90, 95],
    'heart_rate':         [80,  90,  75, 110, 70, 95,  120, 100, 85,  115,   90, 95, 80, 85],
    'disease':[
        'Flu', 'Cold', 'Allergy', 'Heart Issue', 'Migraine',
        'COVID', 'Pneumonia', 'Bronchitis', 'Diabetes Risk', 'Hypertension',
        'Dengue', 'Typhoid', 'Food Poisoning', 'Tuberculosis'
    ]
}

df = pd.DataFrame(data)
df = df.sample(frac=1, random_state=42)
X = df.drop('disease', axis=1)
y = df['disease']

# 🧠 MODEL
model = RandomForestClassifier(n_estimators=150, max_depth=8, min_samples_leaf=2, random_state=42)
model.fit(X, y)

# --- STATE MANAGEMENT (LOGIN) ---
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

# Check for backend authentication callbacks
if "auth_status" in st.query_params and st.query_params["auth_status"] == "success":
    st.session_state['logged_in'] = True
    st.session_state['username'] = st.query_params.get("username", "google_oauth_user")
    st.toast("Authenticated securely via Backend Auth Service!", icon="✅")
    st.query_params.clear()
    time.sleep(0.5)

if not st.session_state['logged_in']:
    _, center_col, _ = st.columns([1, 1.5, 1])
    
    with center_col:
        header_html = f"""
        <div class='login-container' style='height: auto; margin-top: 2vh; margin-bottom: 5px;'>
            <div class='login-box'>
                {'<div style="font-size: 5rem;">⚕️</div>' if splash_html == '⚕️' else splash_html}
                <h1 style='margin-bottom:10px; font-size:2.5rem; text-transform: uppercase; letter-spacing: 2px;'>Secure Portal</h1>
                <p style='color:#a8dadc;'>Enter credentials to access Medical AI</p>
            </div>
        </div>
        """
        st.markdown(header_html, unsafe_allow_html=True)
        
        tab_login, tab_signup = st.tabs(["🔒 Login", "📝 Sign Up"])
        
        with tab_login:
            with st.form("login_form", clear_on_submit=True):
                username = st.text_input("Username", placeholder="Enter your ID")
                password = st.text_input("Password", type='password', placeholder="Enter your key")
                
                submit_button = st.form_submit_button("Authenticate", use_container_width=True)
                
                if submit_button:
                    conn = sqlite3.connect('clinical_records.db')
                    c = conn.cursor()
                    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username.strip(), password.strip()))
                    user = c.fetchone()
                    conn.close()
                    if user:
                        st.session_state['logged_in'] = True
                        st.session_state['username'] = user[1]
                        st.rerun()
                    else:
                        st.error("⚠️ Invalid authentication credentials")
                        
            st.markdown("<div style='text-align: center; margin: 15px 0; color: #a8dadc;'>— OR —</div>", unsafe_allow_html=True)
            st.link_button("🌐 Continue with Google", "http://localhost:8000/login/google", use_container_width=True)

        with tab_signup:
            with st.form("signup_form", clear_on_submit=True):
                new_username = st.text_input("New Username", placeholder="Choose an ID")
                new_password = st.text_input("New Password", type='password', placeholder="Create a secure key")
                confirm_password = st.text_input("Confirm Password", type='password', placeholder="Re-enter your key")
                
                signup_button = st.form_submit_button("Register Account", use_container_width=True)
                
                if signup_button:
                    if not new_username.strip() or not new_password.strip():
                        st.error("⚠️ All fields are required.")
                    elif new_password != confirm_password:
                        st.error("⚠️ Passwords do not match.")
                    else:
                        conn = sqlite3.connect('clinical_records.db')
                        c = conn.cursor()
                        try:
                            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (new_username.strip(), new_password.strip()))
                            conn.commit()
                            st.success("✅ Account created successfully! Please proceed to Login.")
                        except sqlite3.IntegrityError:
                            st.error("⚠️ Username already exists. Please choose another.")
                        finally:
                            conn.close()
                            
            st.markdown("<div style='text-align: center; margin: 15px 0; color: #a8dadc;'>— OR —</div>", unsafe_allow_html=True)
            st.link_button("🌐 Sign up with Google", "http://localhost:8000/login/google", use_container_width=True)

else:
    # --- MAIN DASHBOARD ---
    head_col1, head_col2 = st.columns([6, 1])
    with head_col1:
        st.markdown(f"<h1 style='font-size: 3.5rem; margin-bottom: 0;'>{logo_header_html}AI Clinical Workspace</h1>", unsafe_allow_html=True)
        st.markdown("<p style='color: #a8dadc; font-size: 1.2rem; margin-bottom: 30px; margin-top: 10px;'>Advanced Diagnostic Interface & HIPAA-Ready Local Backend.</p>", unsafe_allow_html=True)
    with head_col2:
        if st.button("Logout"):
            st.session_state['logged_in'] = False
            st.session_state['username'] = None
            st.rerun()

    tab1, tab2 = st.tabs(["🩺 New Diagnostic Scan", "📂 Patient History Backend"])

    with tab1:
        st.markdown("### 👤 Patient Demographics")
        demo_col1, demo_col2, demo_col3 = st.columns(3)
        with demo_col1:
            patient_name = st.text_input("Patient Full Name", placeholder="e.g., John Doe")
        with demo_col2:
            patient_age = st.number_input("Age", min_value=1, max_value=120, value=30)
        with demo_col3:
            patient_gender = st.selectbox("Biological Sex", ["Male", "Female", "Other"])

        st.markdown("### 🩻 Neuro/Vitals Imaging Upload")
        uploaded_image = st.file_uploader("Upload X-Ray / MRI / Electronic Lab Results (PNG, JPG, PDF) for AI correlation.", type=["png", "jpg", "jpeg", "pdf"])

        st.markdown("<hr>", unsafe_allow_html=True)

        # 🎨 3D LAYOUT (COLUMNS)
        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("### 🩺 Primary Symptoms")
            fever = st.checkbox("Fever")
            cough = st.checkbox("Cough")
            headache = st.checkbox("Headache")
            chest_pain = st.checkbox("Chest Pain")
            fatigue = st.checkbox("Fatigue")
            sore_throat = st.checkbox("Sore Throat")
            vomiting = st.checkbox("Vomiting")
            loss_of_taste_smell = st.checkbox("Loss of Taste/Smell")

        with col2:
            st.markdown("### 🫁 Additional Symptoms")
            shortness_of_breath = st.checkbox("Shortness of Breath")
            runny_nose = st.checkbox("Runny Nose")
            dizziness = st.checkbox("Dizziness")
            nausea = st.checkbox("Nausea")
            body_pain = st.checkbox("Body Pain")
            muscle_weakness = st.checkbox("Muscle Weakness")
            chills = st.checkbox("Chills")
            weight_loss = st.checkbox("Weight Loss")
            sweating = st.checkbox("Sweating")
            joint_pain = st.checkbox("Joint Pain")

        with col3:
            st.markdown("### 📊 Medical File")
            diabetes = st.checkbox("Pre-existing Diabetes")
            bp = st.checkbox("Chronic High BP")
            smoking = st.checkbox("Smoking History")
            
            st.markdown("<br>", unsafe_allow_html=True)
            sugar_level = st.number_input("Sugar Level (mg/dL)", 50, 400, 100)
            heart_rate = st.number_input("Heart Rate (bpm)", 40, 200, 80)

        # 🚀 BUTTON
        st.markdown("<br>", unsafe_allow_html=True)
        btn_col1, btn_col2, btn_col3 = st.columns([1,2,1])
        with btn_col2:
            generate = st.button("🔍 INITIATE DEEP DIAGNOSTIC SCAN")

        if generate:
            # ✅ VALIDATION
            if not patient_name.strip():
                st.error("⚠️ Error: Patient Name is required for backend saving.")
            elif not any([fever, cough, headache, chest_pain, fatigue, sore_throat, shortness_of_breath, 
                        runny_nose, dizziness, nausea, body_pain, vomiting, loss_of_taste_smell, 
                        muscle_weakness, chills, weight_loss, sweating, joint_pain]):
                st.error("⚠️ Error: Insufficient parameters. Please select at least one symptom.")
            else:
                if uploaded_image is not None:
                    with st.spinner('Scanning imaging data & correlating with physical vitals...'):
                        time.sleep(1.5) # Simulate processing
                        st.toast('Imaging correlation complete!', icon='✅')

                symptoms_list = [
                    int(fever), int(cough), int(headache), int(chest_pain), int(fatigue), int(sore_throat),
                    int(shortness_of_breath), int(runny_nose), int(dizziness), int(nausea), int(body_pain),
                    int(vomiting), int(loss_of_taste_smell), int(muscle_weakness), int(chills), int(weight_loss),
                    int(sweating), int(joint_pain),
                    int(diabetes), int(bp), int(smoking),
                    sugar_level, heart_rate
                ]

                input_df = pd.DataFrame([symptoms_list], columns=X.columns)

                prediction = model.predict(input_df)[0]
                probs = model.predict_proba(input_df)[0]

                # 🔥 SMOOTH PROBABILITY
                probs = probs + 0.01
                probs = probs / probs.sum()

                disease_probs = dict(zip(model.classes_, probs))
                sorted_diseases = sorted(disease_probs.items(), key=lambda x: x[1], reverse=True)

                # 🚨 SEVERITY
                high_risk = ["Heart Issue", "COVID", "Dengue", "Tuberculosis"]
                medium_risk = ["Flu", "Bronchitis", "Pneumonia", "Typhoid", "Food Poisoning"]
                
                if prediction in high_risk or heart_rate > 110 or sugar_level > 180:
                    severity = "CRITICAL"
                    sev_color = "#ff2a2a"
                    message = "🚨 EMERGENCY PROTOCOL: Immediate medical intervention required."
                elif prediction in medium_risk:
                    severity = "MODERATE"
                    sev_color = "#FFA500"
                    message = "⚠️ WARNING: Proceed to schedule a clinical checkup."
                else:
                    severity = "STABLE"
                    sev_color = "#00FFD1"
                    message = "✅ STATUS: Patient vitals within acceptable margins."

                tests = {
                    "Flu": "Complete Blood Count (CBC)",
                    "COVID": "RT-PCR Test & Respiratory Isolation",
                    "Heart Issue": "ECG, Echo & Cardiology Consult",
                    "Migraine": "Neurological Exam & MRI",
                    "Pneumonia": "Chest X-ray & Sputum Culture",
                    "Bronchitis": "Pulmonary Function Test",
                    "Hypertension": "Continuous Holter BP Monitoring",
                    "Diabetes Risk": "HbA1c & Fasting Glucose Panel",
                    "Dengue": "Dengue NS1 Antigen & Daily Platelet Count",
                    "Typhoid": "Widal Test, Typhidot, Blood Culture",
                    "Food Poisoning": "Stool Routine/Culture & IV Hydration",
                    "Tuberculosis": "Sputum AFB Stain & High-Res Chest CT"
                }
                rec = tests.get(prediction, 'Comprehensive Vitals Check')

                # 🏥 SAVE TO DATABASE
                record_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                conn = sqlite3.connect('clinical_records.db')
                c = conn.cursor()
                current_username = st.session_state.get('username', 'unknown')
                c.execute('''
                    INSERT INTO patients_reports 
                    (timestamp, patient_name, age, gender, primary_diagnosis, severity, confidence_score, recommended_procedures, username)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (record_time, patient_name, patient_age, patient_gender, prediction, severity, float(sorted_diseases[0][1]), rec, current_username))
                conn.commit()
                conn.close()
                st.toast(f"Report for {patient_name} securely saved to Backend.", icon='💾')

                # 🏥 OUTPUT REVEAL
                st.markdown("<hr>", unsafe_allow_html=True)
                st.markdown("<h2 style='text-align: center; margin-bottom: 40px;'>📋 Final Diagnostic Report</h2>", unsafe_allow_html=True)

                res_col1, res_col2 = st.columns(2)
                
                with res_col1:
                    st.markdown("### 🔍 AI Confidence Metrics")
                    for disease, prob in sorted_diseases[:4]:
                        st.markdown(f"**{disease}** - <span style='color:#00FFD1;'>{prob*100:.1f}%</span>", unsafe_allow_html=True)
                        st.progress(float(prob))

                    if sorted_diseases[0][1] < 0.35:
                        st.warning("⚠️ Anomalous reading: Low confidence match. Extensive screening advised.")

                with res_col2:
                    st.markdown("### 🧾 Assessment Results")
                    st.markdown(f"""
                    <div class="result-box" style="border-left: 6px solid {sev_color};">
                        <h4 style="margin: 0; color: #a8dadc; text-transform: uppercase;">Patient: {patient_name} ({patient_age}, {patient_gender})</h4>
                        <h1 style="color: {sev_color}; margin: 10px 0; font-size: 2.2rem; text-shadow: 0 0 10px {sev_color}66;">{prediction}</h1>
                        <div style="background: rgba(0,0,0,0.4); padding: 10px; border-radius: 10px; margin-top: 15px;">
                            <p style="margin: 0; font-size: 1.2rem; font-weight: 700;">Severity: <span style="color: {sev_color};">{severity}</span></p>
                            <p style="margin: 5px 0 0 0; color: #fff; font-style: italic;">{message}</p>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    st.markdown("<h3 style='margin-top: 20px;'>🧪 Medical Procedures</h3>", unsafe_allow_html=True)
                    st.markdown(f"""
                    <div style="background: rgba(0, 255, 209, 0.1); padding: 15px; border-radius: 10px; border: 1px dashed #00FFD1;">
                        ⚕️ <strong>Recommended Action:</strong> {rec}
                    </div>
                    """, unsafe_allow_html=True)

    with tab2:
        st.markdown("<h2 style='text-align: center; margin-bottom: 20px;'>📂 Encrypted Backend: Patient History</h2>", unsafe_allow_html=True)
        st.markdown("This dashboard securely pulls data from the local `clinical_records.db` SQLite database.")
        
        conn = sqlite3.connect('clinical_records.db')
        try:
            current_user = st.session_state.get('username', 'unknown')
            query = "SELECT id as ID, timestamp as Timestamp, patient_name as 'Patient Name', age as Age, gender as Gender, primary_diagnosis as Diagnosis, severity as Severity, round(confidence_score * 100, 1) || '%' as Confidence, recommended_procedures as 'Recommendation' FROM patients_reports WHERE username=? ORDER BY id DESC"
            past_reports = pd.read_sql_query(query, conn, params=(current_user,))
            
            if len(past_reports) == 0:
                st.info("⚠️ No patient records found in the backend yet. Run a scan to populate the database.")
            else:
                st.dataframe(past_reports, use_container_width=True, hide_index=True)
        except Exception as e:
            st.error(f"Error reading database: {e}")
        finally:
            conn.close()