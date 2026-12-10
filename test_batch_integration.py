
import random

from src.physics_engine import run_physics_test
from src.model_predictor import predict_risk


# ==========================================
# CONFIGURATION
# ==========================================

TOTAL_SCENARIOS = 1000
RANDOM_SEED = 2026


# ==========================================
# RANDOM SCENARIO GENERATOR
# ==========================================

def generate_scenario(rng):

    vehicles = [
        "Mercedes-AMG GT S",
        "Lexus RC F",
        "Peugeot 207 TU5"
    ]

    road_conditions = ["Dry", "Wet"]

    tire_compounds = [
        "High Grip",
        "Balanced",
        "Long Life"
    ]

    tire_widths = [185, 205, 235, 265, 295, 305]

    return {
        "vehicle": rng.choice(vehicles),
        "speed": rng.randint(40, 220),
        "radius": rng.randint(30, 250),
        "road_condition": rng.choice(road_conditions),
        "tire_compound": rng.choice(tire_compounds),
        "tire_width": rng.choice(tire_widths)
    }


# ==========================================
# BATCH INTEGRATION TEST
# ==========================================

def run_batch_test():

    rng = random.Random(RANDOM_SEED)

    true_positive = 0
    true_negative = 0
    false_positive = 0
    false_negative = 0

    high_risk_probabilities = []
    low_risk_probabilities = []

    mismatches = []

    for i in range(1, TOTAL_SCENARIOS + 1):

        scenario = generate_scenario(rng)

        physics_result = run_physics_test(
            vehicle_name=scenario["vehicle"],
            speed_kmh=scenario["speed"],
            radius=scenario["radius"],
            road_condition=scenario["road_condition"],
            tire_compound=scenario["tire_compound"],
            tire_width=scenario["tire_width"]
        )

        ml_result = predict_risk(
            vehicle=scenario["vehicle"],
            speed=scenario["speed"],
            radius=scenario["radius"],
            road_condition=scenario["road_condition"],
            tire_compound=scenario["tire_compound"],
            tire_width=scenario["tire_width"]
        )

        physics_prediction = int(
            physics_result["Exceeds Grip Limit"]
        )

        ml_prediction = ml_result["ML Prediction"]

        risk_probability = ml_result["Risk Probability"]

        # ----------------------------------
        # CONFUSION MATRIX
        # ----------------------------------

        if physics_prediction == 1 and ml_prediction == 1:
            true_positive += 1

        elif physics_prediction == 0 and ml_prediction == 0:
            true_negative += 1

        elif physics_prediction == 0 and ml_prediction == 1:
            false_positive += 1

        elif physics_prediction == 1 and ml_prediction == 0:
            false_negative += 1

        # ----------------------------------
        # PROBABILITY COLLECTION
        # ----------------------------------

        if physics_prediction == 1:
            high_risk_probabilities.append(risk_probability)
        else:
            low_risk_probabilities.append(risk_probability)

        # ----------------------------------
        # MISMATCH RECORDING
        # ----------------------------------

        if physics_prediction != ml_prediction:

            mismatches.append({
                "Scenario": i,
                "Vehicle": scenario["vehicle"],
                "Speed": scenario["speed"],
                "Radius": scenario["radius"],
                "Road Condition": scenario["road_condition"],
                "Tire Compound": scenario["tire_compound"],
                "Tire Width": scenario["tire_width"],
                "Physics": physics_prediction,
                "ML": ml_prediction,
                "ML Risk Probability": risk_probability,
                "Lateral Acceleration": physics_result["Lateral Acceleration"],
                "Max Lateral Acceleration": physics_result["Max Lateral Acceleration"],
                "Grip Utilization": physics_result["Grip Utilization"]
            })

    # ======================================
    # PERFORMANCE METRICS
    # ======================================

    total = (
        true_positive
        + true_negative
        + false_positive
        + false_negative
    )

    agreement = (
        (true_positive + true_negative) / total * 100
    )

    precision = (
        true_positive / (true_positive + false_positive) * 100
        if (true_positive + false_positive) > 0
        else 0
    )

    recall = (
        true_positive / (true_positive + false_negative) * 100
        if (true_positive + false_negative) > 0
        else 0
    )

    high_risk_average = (
        sum(high_risk_probabilities) / len(high_risk_probabilities)
        if high_risk_probabilities
        else 0
    )

    low_risk_average = (
        sum(low_risk_probabilities) / len(low_risk_probabilities)
        if low_risk_probabilities
        else 0
    )

    # ======================================
    # RESULTS
    # ======================================

    print("\n========== ICA BATCH INTEGRATION TEST ==========")

    print(f"\nTOTAL SCENARIOS: {total}")
    print(f"RANDOM SEED: {RANDOM_SEED}")
    print("ML DECISION THRESHOLD: 45%")

    print("\nCONFUSION MATRIX")
    print("------------------------------")
    print(f"True Positive: {true_positive}")
    print(f"True Negative: {true_negative}")
    print(f"False Positive: {false_positive}")
    print(f"False Negative: {false_negative}")

    print("\nPERFORMANCE")
    print("------------------------------")
    print(f"Agreement: {agreement:.2f}%")
    print(f"Precision: {precision:.2f}%")
    print(f"Recall: {recall:.2f}%")

    print("\nAVERAGE ML RISK PROBABILITY")
    print("------------------------------")
    print(f"Physics High Risk: {high_risk_average:.2f}%")
    print(f"Physics Low Risk: {low_risk_average:.2f}%")

    print("\nMISMATCHED SCENARIOS")
    print("------------------------------")

    if mismatches:

        for item in mismatches:

            print("\n------------------------------")

            for key, value in item.items():
                print(f"{key}: {value}")

    else:
        print("No mismatches found.")

    print(f"\nTotal Mismatches: {len(mismatches)}")

    print("\n==============================================")
    print("BATCH TEST COMPLETED")
    print("==============================================")


if __name__ == "__main__":
    run_batch_test()
