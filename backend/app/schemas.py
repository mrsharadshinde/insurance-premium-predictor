"""Pydantic schemas for the Insurance Premium Predictor API."""

from pydantic import BaseModel, Field
from typing import Literal


class PredictionRequest(BaseModel):
    age: int = Field(..., ge=18, le=100, description="Age of the insured person")
    sex: Literal["male", "female"] = Field(..., description="Sex of the insured person")
    bmi: float = Field(..., ge=10.0, le=60.0, description="Body Mass Index")
    children: int = Field(..., ge=0, le=10, description="Number of dependent children")
    smoker: Literal["yes", "no"] = Field(..., description="Smoking status")
    region: Literal["northeast", "northwest", "southeast", "southwest"] = Field(
        ..., description="Residential region in the US"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "age": 35,
                "sex": "male",
                "bmi": 27.5,
                "children": 2,
                "smoker": "no",
                "region": "northeast",
            }
        }
    }


class PredictionResponse(BaseModel):
    predicted_premium: float = Field(..., description="Predicted annual insurance premium in USD")
    currency: str = Field(default="USD", description="Currency of the predicted premium")
