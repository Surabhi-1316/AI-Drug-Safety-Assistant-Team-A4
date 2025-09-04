import streamlit as st
import requests
from PIL import Image
import cv2
import numpy as np
import pytesseract
import re  # For regex extraction

# --- Tesseract OCR Setup ---
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

st.title("AI Drug Safety Assistant")

# ========================= Manual Drugs =========================
manual_drugs_input = st.text_input("Enter patient's current drugs (comma-separated):", "")
context_drugs = [d.strip() for d in manual_drugs_input.split(",") if d.strip()]

# ========================= Chat =========================
user_msg = st.text_input("Ask a question:")
if st.button("Send") and user_msg.strip():
    payload = {"user_message": user_msg, "context_drugs": context_drugs}
    try:
        res = requests.post("http://127.0.0.1:8000/chat", json=payload, timeout=10)
        if res.status_code == 200:
            st.markdown(f"**Assistant:** {res.json().get('assistant_message', 'No answer found')}")
        else:
            st.error(f"Backend error: {res.status_code}")
    except requests.exceptions.ConnectionError:
        st.error("❌ Backend is not running.")

# ========================= Interactions =========================
if st.button("Check Interactions") and context_drugs:
    try:
        res = requests.get("http://127.0.0.1:8000/interactions/", params={"drugs": context_drugs})
        if res.status_code == 200:
            interactions = res.json().get("interactions", [])
            if interactions:
                st.subheader("Drug Interactions")
                for i, inter in enumerate(interactions, 1):
                    st.write(f"{i}. {inter['drug1']} + {inter['drug2']} - Severity: {inter['severity']}")
                    st.write(f"   Mechanism: {inter['mechanism']}")
                    st.write(f"   Action: {inter['action']}")
            else:
                st.write("No interactions found.")
        else:
            st.error("Error fetching interactions.")
    except requests.exceptions.ConnectionError:
        st.error("❌ Backend is not running.")

# ========================= Dosage =========================
drug_for_dose = st.text_input("Enter drug for dosage check:", "")
age = st.number_input("Patient age:", 0, 120, 30)
if st.button("Get Dosage") and drug_for_dose.strip():
    try:
        res = requests.get(f"http://127.0.0.1:8000/dosage/{drug_for_dose}", params={"age": age})
        if res.status_code == 200:
            dosage_info = res.json()
            st.write(f"Drug: {dosage_info['drug']}")
            st.write(f"Age: {dosage_info['age']}")
            st.write(f"Dosage: {dosage_info['dosage']}")
        else:
            st.error(res.json().get("detail", "Drug not found"))
    except requests.exceptions.ConnectionError:
        st.error("❌ Backend is not running.")

# ========================= Alternatives =========================
drug_for_alt = st.text_input("Enter drug for alternatives:", "")
if st.button("Get Alternatives") and drug_for_alt.strip():
    try:
        res = requests.get(f"http://127.0.0.1:8000/alternatives/{drug_for_alt}")
        if res.status_code == 200:
            alt_info = res.json()
            st.write(f"Drug: {alt_info['drug']}")
            st.write(f"Alternatives: {', '.join(alt_info['alternatives']) if alt_info['alternatives'] else 'No alternatives found'}")
        else:
            st.error(res.json().get("detail", "Drug not found"))
    except requests.exceptions.ConnectionError:
        st.error("❌ Backend is not running.")

# ========================= Prescription Scanner =========================
st.subheader("Prescription Scanner")
img_file_buffer = st.camera_input("Capture Prescription")
extracted_drugs = []

if img_file_buffer is not None:
    image = Image.open(img_file_buffer)
    opencv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    gray_image = cv2.cvtColor(opencv_image, cv2.COLOR_BGR2GRAY)
    thresh_image = cv2.threshold(gray_image, 150, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
    extracted_text = pytesseract.image_to_string(thresh_image)

    st.image(image, caption="Captured Prescription", use_column_width=True)
    st.subheader("Extracted Text")
    st.text_area("Prescription Text", extracted_text, height=300)

    extracted_drugs = re.findall(r'\b[a-zA-Z]{3,}\b', extracted_text)
    st.write("Extracted Drugs:", extracted_drugs)

# ========================= IBM Granite =========================
if st.button("Run IBM Granite Analysis") and extracted_drugs:
    try:
        payload = {"drugs": extracted_drugs}
        res = requests.post("http://127.0.0.1:8000/granite/", json=payload, timeout=60)
        if res.status_code == 200:
            st.subheader("Granite Analysis Result")
            st.json(res.json())
        else:
            st.error(f"Granite error: {res.status_code}")
    except requests.exceptions.ConnectionError:
        st.error("❌ Backend is not running.")
