import streamlit as st
import cv2
import numpy as np
import os
from datetime import datetime

# Configuration
DATA_FILE = "scanned_history.txt"

# Initialize Session States
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

# App Styling & Title
st.set_page_config(page_title="QR Guard Pro", page_icon="🔐", layout="centered")

# ----------------------------------------------------
# SCREEN 1: LOGIN INTERFACE
# ----------------------------------------------------
if not st.session_state['logged_in']:
    st.markdown("<h2 style='text-align: center;'>🔐 QuickScan Login</h2>", unsafe_allow_html=True)
    st.markdown("---")
    
    # Center the login box loosely
    with st.container():
        username = st.text_input("Username", placeholder="Enter 'admin'")
        password = st.text_input("Password", type="password", placeholder="Enter 'password123'")
        
        st.markdown("<br>", unsafe_allow_html=True)
        login_btn = st.button("Log In", use_container_width=True, type="primary")
        
        if login_btn:
            # Demo Credentials
            if username == "admin" and password == "password123":
                st.session_state['logged_in'] = True
                st.success("Access Granted!")
                st.rerun()
            else:
                st.error("Invalid Username or Password. Hint: admin / password123")

# ----------------------------------------------------
# SCREEN 2: SCANNER & FILE WRITER
# ----------------------------------------------------
else:
    # Sidebar navigation/logout
    st.sidebar.title("Navigation")
    st.sidebar.write("Logged in as: *admin*")
    if st.sidebar.button("Log Out", type="secondary", use_container_width=True):
        st.session_state['logged_in'] = False
        st.rerun()

    st.markdown("## 📷 QR Code Scanner")
    st.info("Grant camera permissions when prompted. Hold your QR code steady in front of the lens.")

    # Native camera widget
    img_file_buffer = st.camera_input("Align QR code inside the camera view")

    if img_file_buffer is not None:
        # Step A: Convert the image buffer to an OpenCV readable format
        bytes_data = img_file_buffer.getvalue()
        cv2_img = cv2.imdecode(np.frombuffer(bytes_data, np.uint8), cv2.IMREAD_COLOR)
        
        # Step B: Decode the QR Code
        detector = cv2.QRCodeDetector()
        data, bbox, straight_qrcode = detector.detectAndDecode(cv2_img)
        
        # Step C: If data is found, process and save it
        if data:
            st.balloons()
            st.success(f"🎉 *Success! Scanned Data Found:* {data}")
            
            # Format data with a timestamp
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_entry = f"[{timestamp}] Data: {data}\n"
            
            # Write to the file (appends to the end of the file automatically)
            with open(DATA_FILE, "a") as file:
                file.write(log_entry)
                
            st.toast("Saved to file successfully!", icon="💾")
        else:
            st.error("❌ No QR code detected. Make sure the QR code is well-lit and centered.")

    # ----------------------------------------------------
    # DATA VIEWER SECTION
    # ----------------------------------------------------
    st.markdown("---")
    st.markdown("### 🗄️ Saved File History (scanned_history.txt)")
    
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as file:
            history = file.readlines()
        
        if history:
            # Reverse history to show the newest scans at the top
            for line in reversed(history):
                st.text(line.strip())
        else:
            st.caption("The file is currently empty. Scan a QR code to fill it.")
    else:
        st.caption("No data file created yet. It will be created on your first successful scan.")