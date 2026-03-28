import streamlit as st
import requests

API_URL = "http://13.211.180.150:8000/predict"

st.title("Insurance Premium Category Predictor")
st.markdown("Enter your details below")

# Input fields
age = st.number_input("Age", min_value=1, max_value=120, value=30)
# FIXED: Changed value to 65.0 so users can enter decimal weights
weight = st.number_input("Weight (kg)", min_value=0.1, max_value=300.0, value=65.0)
height = st.number_input("Height (m)", min_value=0.5, max_value=2.5, value=1.70)
# FIXED: Changed value to 10.0 to match the float type of min_value
income_lpa = st.number_input("Annual Income LPA", min_value=0.1, value=10.0)
smoker = st.selectbox("Do you Smoke?", [True, False])
city = st.text_input("City", value='Mumbai')
occupation = st.selectbox("What is your Occupation?", [
    'retired', 'freelancer', 'student', 'government_job',
    'business_owner', 'unemployed', 'private_job'
], index=0) # index=0 sets 'retired' as the default

if st.button("Predict"):
    input_data = {
        "age": age,
        "weight": weight,
        "height": height,
        "income_lpa": income_lpa,
        "smoker": smoker,
        "city": city,
        "occupation": occupation
    }

    try:
        response = requests.post(API_URL, json=input_data)
        if response.status_code == 200:
            result = response.json()
            # st.write("Raw API response from AWS: ", result)
            # FIXED: Key matches the FastAPI response perfectly now
            st.success(f"Predicted Insurance Category: **{result['response']['predicted_category']}**")
            confidence = result['response']['confidence']
            st.info(f"Model Confidence: {confidence * 100:.1f}%")
        else:
            st.error(f"API Error: {response.status_code} - {response.text}")
    except requests.exceptions.ConnectionError:
        st.error("Connection Error: Could not reach the API. Is your FastAPI server running?")