
import joblib
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = PROJECT_ROOT / "models" / "ica_model.pkl"

model = joblib.load(MODEL_PATH)


def predict_risk(
    vehicle,
    speed,
    radius,
    road_condition,
    tire_compound,
    tire_width
):
    scenario = pd.DataFrame([{
        "Vehicle": vehicle,
        "Speed": speed,
        "Corner Radius": radius,
        "Road Condition": road_condition,
        "Tire Compound": tire_compound,
        "Tire Width": tire_width
    }])

    scenario["Lateral Acceleration Demand"] = (
        (scenario["Speed"] / 3.6) ** 2
    ) / scenario["Corner Radius"]

    probabilities = model.predict_proba(scenario)[0]

    risk_probability = probabilities[1]
    safe_probability = probabilities[0]

    # Apply custom decision threshold
    prediction = int(risk_probability >= 0.45)

    return {
        "Risk Probability": round(risk_probability * 100, 2),
        "Safe Probability": round(safe_probability * 100, 2),
        "ML Prediction": prediction,
        "ML Verdict": "High Risk" if prediction == 1 else "Low Risk"
    }


if __name__ == "__main__":
    result = predict_risk(
        vehicle="Mercedes-AMG GT S",
        speed=100,
        radius=100,
        road_condition="Dry",
        tire_compound="Balanced",
        tire_width=280
    )

    print("========== ICA ML PREDICTION ==========")

    for key, value in result.items():
        print(f"{key}: {value}")

    print("=======================================")
