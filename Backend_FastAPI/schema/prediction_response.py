from pydantic import BaseModel, Field
from typing import Dict

class PredictionResponse(BaseModel):
    predicted_category: str = Field(..., description="The predicted category for the given input data",  example= "High")
    confidence: float = Field( description="The confidence for the given predicted category 0 to 1", example=0.8432
    )
    class_probabilities: Dict[str, float] = Field(description="The class probabilities for the given predicted category 0 to 1", example={"low": 0.01, "medium": 0.15, "high": 0.84},
    )