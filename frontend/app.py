"""
Streamlit frontend for the Insurance Premium Predictor.

Connects to the FastAPI backend (configurable via BACKEND_URL env var) and
provides an interactive form for users to enter their details and receive a
real-time premium estimate.
"""

import os
import requests
import streamlit as st

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Insurance Premium Predictor",
    page_icon="🏥",
    layout="centered",
)

st.title("🏥 Insurance Premium Predictor")
st.markdown(
    "Enter your details below to get an **estimated annual insurance premium**."
)

# ---------------------------------------------------------------------------
# Input form
# ---------------------------------------------------------------------------
with st.form("prediction_form"):
    col1, col2 = st.columns(2)

    with col1:
        age = st.number_input("Age", min_value=18, max_value=100, value=35, step=1)
        bmi = st.number_input(
            "BMI (Body Mass Index)",
            min_value=10.0,
            max_value=60.0,
            value=27.5,
            step=0.1,
            format="%.1f",
        )
        children = st.number_input(
            "Number of Children", min_value=0, max_value=10, value=0, step=1
        )

    with col2:
        sex = st.selectbox("Sex", options=["male", "female"])
        smoker = st.selectbox("Smoker", options=["no", "yes"])
        region = st.selectbox(
            "Region",
            options=["northeast", "northwest", "southeast", "southwest"],
        )

    submitted = st.form_submit_button("Predict Premium 💰", use_container_width=True)

# ---------------------------------------------------------------------------
# Prediction
# ---------------------------------------------------------------------------
if submitted:
    payload = {
        "age": int(age),
        "sex": sex,
        "bmi": float(bmi),
        "children": int(children),
        "smoker": smoker,
        "region": region,
    }

    try:
        response = requests.post(f"{BACKEND_URL}/predict", json=payload, timeout=10)
        response.raise_for_status()
        result = response.json()
        premium = result["predicted_premium"]

        st.success("✅ Prediction complete!")
        st.metric(
            label="Estimated Annual Premium",
            value=f"${premium:,.2f}",
        )

        # Contextual guidance
        if premium < 5000:
            st.info("💚 Great news! Your estimated premium is relatively low.")
        elif premium < 15000:
            st.info("🟡 Your estimated premium is moderate.")
        else:
            st.warning(
                "🔴 Your estimated premium is on the higher side. "
                "Quitting smoking or maintaining a healthy BMI can significantly reduce it."
            )

    except requests.exceptions.ConnectionError:
        st.error(
            f"❌ Could not connect to the backend at `{BACKEND_URL}`. "
            "Please make sure the backend service is running."
        )
    except requests.exceptions.HTTPError as e:
        st.error(f"❌ Backend returned an error: {e}")
    except Exception as e:
        st.error(f"❌ An unexpected error occurred: {e}")

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.divider()
st.caption(
    "This tool provides estimates only. Actual premiums are determined by your insurer."
)
