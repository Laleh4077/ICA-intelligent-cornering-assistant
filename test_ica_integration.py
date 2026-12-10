
from src.physics_engine import run_physics_test
from src.model_predictor import predict_risk


# Test scenario
scenario = {
    "vehicle": "Peugeot 207 TU5",
    "speed": 100,
    "radius": 100,
    "road_condition": "Wet",
    "tire_compound": "Long Life",
    "tire_width": 185
}


# 1. Physics Engine
physics_result = run_physics_test(
    scenario["vehicle"],
    scenario["speed"],
    scenario["radius"],
    scenario["road_condition"],
    scenario["tire_compound"],
    scenario["tire_width"]
)


# 2. Machine Learning
ml_result = predict_risk(
    scenario["vehicle"],
    scenario["speed"],
    scenario["radius"],
    scenario["road_condition"],
    scenario["tire_compound"],
    scenario["tire_width"]
)


# 3. Display comparison
print("\n========== ICA INTEGRATION TEST ==========")

print("\nPHYSICS ENGINE")
print("------------------------------")

for key, value in physics_result.items():
    print(f"{key}: {value}")

print("\nMACHINE LEARNING")
print("------------------------------")

for key, value in ml_result.items():
    print(f"{key}: {value}")

print("\nFINAL COMPARISON")
print("------------------------------")

print(
    "Physics Verdict:",
    "High Risk" if physics_result["Exceeds Grip Limit"]
    else "Low Risk"
)

print("ML Verdict:", ml_result["ML Verdict"])

print("ML Risk Probability:", ml_result["Risk Probability"], "%")

print("==========================================")
