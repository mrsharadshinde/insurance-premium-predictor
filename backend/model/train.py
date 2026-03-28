"""
Train a Gradient Boosting model on the insurance dataset and persist it.

Run this script once to produce backend/model/model.joblib, which is loaded
at API start-up.  The model is trained on a synthetic dataset whose
statistical properties closely mirror the classic Medical Cost Personal
Dataset (Kaggle / UCI).
"""

import os
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.metrics import mean_absolute_error, r2_score
import joblib


# ---------------------------------------------------------------------------
# Synthetic dataset that mirrors real-world insurance data relationships
# ---------------------------------------------------------------------------

def generate_insurance_data(n: int = 1200, seed: int = 42) -> pd.DataFrame:
    """
    Generate a synthetic insurance dataset using the well-known structural
    relationships in the Medical Cost Personal Dataset:
      charges ≈ base + age_effect + bmi_effect + smoker_effect + children_effect
               + sex_effect + region_effect + noise
    """
    rng = np.random.default_rng(seed)

    age = rng.integers(18, 65, size=n)
    sex = rng.choice(["male", "female"], size=n)
    bmi = np.clip(rng.normal(30.7, 6.1, size=n), 15.0, 55.0).round(2)
    children = rng.choice([0, 1, 2, 3, 4, 5], p=[0.43, 0.24, 0.18, 0.10, 0.03, 0.02], size=n)
    smoker = rng.choice(["yes", "no"], p=[0.205, 0.795], size=n)
    region = rng.choice(["northeast", "northwest", "southeast", "southwest"], size=n)

    # Base charge
    charges = 1500.0 + rng.normal(0, 500, size=n)

    # Age effect (nonlinear)
    charges += 250 * age + 2.0 * age ** 2

    # BMI effect
    charges += 120 * bmi

    # Smoker effect – dominant driver, interacts with BMI
    is_smoker = smoker == "yes"
    charges[is_smoker] += 23000 + 1400 * bmi[is_smoker]
    charges[~is_smoker] += 0

    # Children
    charges += 500 * children

    # Sex – slight male premium
    charges[sex == "male"] += 200

    # Region – small adjustments
    region_adj = {"northeast": 500, "northwest": 100, "southeast": -100, "southwest": -300}
    for reg, adj in region_adj.items():
        charges[region == reg] += adj

    # Multiplicative noise
    charges *= rng.uniform(0.85, 1.15, size=n)
    charges = np.clip(charges, 1000, 65000).round(2)

    return pd.DataFrame(
        {
            "age": age,
            "sex": sex,
            "bmi": bmi,
            "children": children,
            "smoker": smoker,
            "region": region,
            "charges": charges,
        }
    )


def build_pipeline() -> Pipeline:
    """Return a scikit-learn Pipeline with preprocessing + GBR model."""
    numeric_features = ["age", "bmi", "children"]
    categorical_features = ["sex", "smoker", "region"]

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeric_features),
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                categorical_features,
            ),
        ]
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "model",
                GradientBoostingRegressor(
                    n_estimators=300,
                    learning_rate=0.05,
                    max_depth=4,
                    random_state=42,
                ),
            ),
        ]
    )
    return pipeline


def main() -> None:
    df = generate_insurance_data(n=1200, seed=42)

    X = df.drop(columns=["charges"])
    y = df["charges"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    print(f"Test MAE : ${mae:,.2f}")
    print(f"Test R²  : {r2:.4f}")

    out_dir = os.path.dirname(__file__)
    joblib.dump(pipeline, os.path.join(out_dir, "model.joblib"))
    print(f"Model saved to {out_dir}/model.joblib")


if __name__ == "__main__":
    main()
