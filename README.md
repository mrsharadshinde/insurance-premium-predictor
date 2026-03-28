# Insurance Premium Predictor

A decoupled, full-stack machine learning application that predicts annual
insurance premiums.  The backend is a containerised **FastAPI** service
(deployable on AWS EC2) and the frontend is a **Streamlit** UI.

---

## Architecture

```
┌──────────────────────────┐          ┌──────────────────────────────────┐
│  Streamlit UI            │  POST    │  FastAPI Backend                 │
│  frontend/app.py         │ ──────▶  │  backend/app/main.py             │
│  (port 8501)             │ /predict │  (port 8000)                     │
│                          │          │                                  │
│  BACKEND_URL env var     │          │  Gradient Boosting model         │
│  configures the API URL  │          │  backend/model/model.joblib      │
└──────────────────────────┘          └──────────────────────────────────┘
```

| Component | Technology |
|---|---|
| ML Model | scikit-learn GradientBoostingRegressor |
| API | FastAPI + Uvicorn |
| Containerisation | Docker (multi-stage build) |
| UI | Streamlit |
| Orchestration | Docker Compose |

---

## Project layout

```
insurance-premium-predictor/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI application
│   │   ├── model.py         # Model loading & inference
│   │   └── schemas.py       # Pydantic request/response schemas
│   ├── model/
│   │   ├── train.py         # Training script
│   │   └── model.joblib     # Trained pipeline (committed artefact)
│   ├── tests/
│   │   └── test_api.py      # Pytest test suite
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── app.py               # Streamlit application
│   └── requirements.txt
├── docker-compose.yml
└── README.md
```

---

## Quick start

### Option A – Docker Compose (recommended)

```bash
# Build and start both services
docker compose up --build

# Frontend: http://localhost:8501
# API docs: http://localhost:8000/docs
```

### Option B – Run locally (no Docker)

**1. Train the model (one-time)**

```bash
cd backend
pip install -r requirements.txt
python model/train.py
```

**2. Start the FastAPI backend**

```bash
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**3. Start the Streamlit frontend**

```bash
cd frontend
pip install -r requirements.txt
BACKEND_URL=http://localhost:8000 streamlit run app.py
```

---

## API reference

### `GET /health`

Returns service health status.

```json
{ "status": "ok" }
```

### `POST /predict`

**Request body**

| Field | Type | Constraints | Description |
|---|---|---|---|
| `age` | int | 18–100 | Age of the insured person |
| `sex` | string | `male` / `female` | Sex |
| `bmi` | float | 10.0–60.0 | Body Mass Index |
| `children` | int | 0–10 | Number of dependent children |
| `smoker` | string | `yes` / `no` | Smoking status |
| `region` | string | `northeast` / `northwest` / `southeast` / `southwest` | US region |

**Example**

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "age": 35,
    "sex": "male",
    "bmi": 27.5,
    "children": 2,
    "smoker": "no",
    "region": "northeast"
  }'
```

**Response**

```json
{
  "predicted_premium": 17440.91,
  "currency": "USD"
}
```

Interactive API docs are available at `http://localhost:8000/docs`.

---

## Deploying the backend to AWS EC2

```bash
# 1. Build and push the image
docker build -t insurance-predictor-backend ./backend
docker tag insurance-predictor-backend:latest <ECR_URI>/insurance-predictor-backend:latest
docker push <ECR_URI>/insurance-predictor-backend:latest

# 2. On your EC2 instance
docker pull <ECR_URI>/insurance-predictor-backend:latest
docker run -d -p 8000:8000 --name insurance-backend \
  <ECR_URI>/insurance-predictor-backend:latest

# 3. Point the frontend at the EC2 public IP/domain
BACKEND_URL=http://<EC2_PUBLIC_IP>:8000 streamlit run frontend/app.py
```

Make sure port 8000 is open in your EC2 security group.

---

## Running tests

```bash
cd backend
pip install -r requirements.txt pytest
pytest tests/ -v
```

---

## Model details

The model is a **Gradient Boosting Regressor** (scikit-learn) wrapped in a
preprocessing pipeline:

* **Numerical features** – `age`, `bmi`, `children` → `StandardScaler`
* **Categorical features** – `sex`, `smoker`, `region` → `OneHotEncoder`

Key drivers of premium:
1. **Smoking status** – the strongest single predictor; smokers pay ~3–4× more.
2. **Age** – premiums increase nonlinearly with age.
3. **BMI** – higher BMI (especially combined with smoking) increases premiums.

To retrain on new data, replace the dataset in `backend/model/train.py` and
re-run `python backend/model/train.py`.
