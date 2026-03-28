"""FastAPI application for the Insurance Premium Predictor."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.schemas import PredictionRequest, PredictionResponse
from app import model as ml_model


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Pre-load the model on startup to avoid a cold-start delay."""
    ml_model.load_model()
    yield


app = FastAPI(
    title="Insurance Premium Predictor",
    description=(
        "Predict annual insurance premiums based on individual characteristics "
        "such as age, BMI, smoking status, and region."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/health", summary="Health check")
def health() -> dict:
    """Return service health status."""
    return {"status": "ok"}


@app.post(
    "/predict",
    response_model=PredictionResponse,
    summary="Predict insurance premium",
)
def predict(request: PredictionRequest) -> PredictionResponse:
    """
    Given an individual's profile, return the predicted annual insurance
    premium in USD.
    """
    try:
        premium = ml_model.predict(
            age=request.age,
            sex=request.sex,
            bmi=request.bmi,
            children=request.children,
            smoker=request.smoker,
            region=request.region,
        )
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return PredictionResponse(predicted_premium=premium)
