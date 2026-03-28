# 🏥 Insurance Premium Predictor | End-to-End ML Architecture

![Python](https://img.shields.io/badge/Python-3.13-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.135.1-009688)
![Streamlit](https://img.shields.io/badge/Streamlit-1.26.0-FF4B4B)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED)
![AWS](https://img.shields.io/badge/AWS-EC2-FF9900)

## 📌 Project Overview
A decoupled, full-stack machine learning application that predicts insurance premium categories based on user demographics and health metrics. 

Unlike standard single-script monolithic data science projects, this application is engineered with a production-ready mindset, featuring a strictly separated frontend and backend communicating over a RESTful API hosted in the cloud.

### 🏗️ Architecture & Tech Stack
* **Frontend (UI):** [Streamlit](https://streamlit.io/) - Provides a clean, interactive user interface for data entry and prediction visualization.
* **Backend (API):** [FastAPI](https://fastapi.tiangolo.com/) - Serves the machine learning model via a highly performant REST API.
* **Machine Learning:** Scikit-Learn (Regression/Classification), Pandas, NumPy.
* **Containerization:** Docker - Backend packaged into a lightweight container to ensure environment consistency.
* **Cloud Deployment:** Amazon Web Services (AWS EC2) - Hosts the containerized API for remote access.

---

## 🚀 Key Engineering Highlights
* **Microservices Architecture:** Decoupled the machine learning inference engine from the user interface, allowing for independent scaling and maintenance.
* **Docker Optimization:** Successfully reduced container image bloat by transitioning to a `python:3.13-slim` base image and meticulously pruning the `requirements.txt` to include only production-critical dependencies, enabling seamless pushes to Docker Hub.
* **Robust Error Handling:** Implemented structured JSON responses on the FastAPI backend and comprehensive connection error handling on the Streamlit frontend.

---

## 📂 Repository Structure

```text
insurance-premium-predictor/
│
├── backend/                   # FastAPI Server & ML Model
│   ├── app.py                 # Core API endpoints logic
│   ├── model/
│   │   └── model.pkl          # Serialized Scikit-Learn model
│   ├── requirements.txt       # Optimized production dependencies
│   └── Dockerfile             # Multi-stage/Slim image build instructions
│
├── frontend/                  # Streamlit User Interface
│   ├── frontend.py            # UI layout and HTTP request logic
│   └── requirements.txt       # UI dependencies
│
└── README.md

---
### 💻 How to Run Locally

If you want to run this system on your local machine, follow these steps:

### 1. Start the Backend (API)
Navigate to the backend directory and build the Docker container:
```bash
cd backend
docker build -t insurance-api .
docker run -p 8000:8000 insurance-api

The interactive API documentation (Swagger) will be available at http://localhost:8000/docs

---

2. Start the Frontend (UI)
Open a new terminal, navigate to the frontend directory, and install the dependencies:

cd frontend
pip install -r requirements.txt
streamlit run frontend.py

---

📡 API Reference
Request Body (JSON):
{
  "age": 30,
  "weight": 65.0,
  "height": 1.70,
  "income_lpa": 10.0,
  "smoker": false,
  "city": "Mumbai",
  "occupation": "private_job"
}


Response:
{
  "response": {
    "predicted_category": "Medium",
    "confidence": 0.85,
    "class_probabilities": {
      "Low": 0.10,
      "Medium": 0.85,
      "High": 0.05
    }
  }
}


👨‍💻 Author
Sharad Shinde

LinkedIn: https://www.linkedin.com/in/mrsharadshinde/

GitHub: https://github.com/mrsharadshinde