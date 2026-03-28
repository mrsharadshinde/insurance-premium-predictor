"""Model loading and inference helpers."""

import os
import pathlib
import pandas as pd
import joblib
from sklearn.pipeline import Pipeline

# The trained pipeline is committed alongside this package.
_MODEL_PATH = pathlib.Path(__file__).parent.parent / "model" / "model.joblib"

_pipeline: Pipeline | None = None


def load_model() -> Pipeline:
    """Load (and cache) the trained scikit-learn pipeline."""
    global _pipeline
    if _pipeline is None:
        if not _MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Model file not found at {_MODEL_PATH}. "
                "Run backend/model/train.py to generate it."
            )
        _pipeline = joblib.load(_MODEL_PATH)
    return _pipeline


def predict(
    age: int,
    sex: str,
    bmi: float,
    children: int,
    smoker: str,
    region: str,
) -> float:
    """Return the predicted insurance premium for the given inputs."""
    pipeline = load_model()
    df = pd.DataFrame(
        [{"age": age, "sex": sex, "bmi": bmi, "children": children, "smoker": smoker, "region": region}]
    )
    prediction = pipeline.predict(df)
    return round(float(prediction[0]), 2)
