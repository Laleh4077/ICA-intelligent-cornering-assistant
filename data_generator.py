
# src/data_generator.py

import numpy as np
import pandas as pd
from pathlib import Path

from src.vehicle_profiles import VEHICLES, TIRE_WIDTH_OPTIONS
from src.physics_engine import (
    calculate_lateral_acceleration,
    calculate_downforce,
    calculate_max_grip_acceleration
)


# Dataset settings
DATASET_SIZE = 5000
RANDOM_SEED = 42

MIN_SPEED = 40
MAX_SPEED = 220

MIN_RADIUS = 30
MAX_RADIUS = 250

ROAD_CONDITIONS = ["Dry", "Wet"]

TIRE_COMPOUNDS = [
    "High Grip",
    "Balanced",
    "Long Life"
]


def generate_scenario(rng):
    """Generate one scenario using the ICA physics engine."""

    # Random scenario inputs
    vehicle_name = rng.choice(list(VEHICLES.keys()))

    speed = float(rng.uniform(MIN_SPEED, MAX_SPEED))
    radius = float(rng.uniform(MIN_RADIUS, MAX_RADIUS))

    road = rng.choice(ROAD_CONDITIONS)
    tire = rng.choice(TIRE_COMPOUNDS)
    tire_width = int(rng.choice(TIRE_WIDTH_OPTIONS))

    # Get vehicle profile
    vehicle = VEHICLES[vehicle_name]

    # 1. Required lateral acceleration
    lateral_acceleration = calculate_lateral_acceleration(
        speed,
        radius
    )

    # 2. Aerodynamic downforce
    downforce = calculate_downforce(
        speed,
        vehicle
    )

    # 3. Maximum available lateral acceleration
    max_acceleration = calculate_max_grip_acceleration(
        vehicle,
        downforce,
        road,
        tire,
        tire_width
    )

    # 4. Grip utilization
    grip_utilization = (
        lateral_acceleration / max_acceleration
    )

    # 5. Physical classification
    target = int(grip_utilization > 1.0)

    return {
        "Vehicle": vehicle_name,
        "Speed": round(speed, 2),
        "Corner Radius": round(radius, 2),
        "Road Condition": road,
        "Tire Compound": tire,
        "Tire Width": tire_width,
        "Lateral Acceleration": round(
            lateral_acceleration, 3
        ),
        "Max Lateral Acceleration": round(
            max_acceleration, 3
        ),
        "Grip Utilization": round(
            grip_utilization, 4
        ),
        "Target": target
    }


def generate_dataset():
    """Generate the complete ICA dataset."""

    rng = np.random.default_rng(RANDOM_SEED)

    scenarios = []

    for i in range(DATASET_SIZE):
        scenario = generate_scenario(rng)
        scenarios.append(scenario)

    return pd.DataFrame(scenarios)


if __name__ == "__main__":

    dataset = generate_dataset()

    # Save dataset in the project's data folder
    project_root = Path(__file__).resolve().parents[1]
    output_path = project_root / "data" / "ICA_dataset.csv"

    output_path.parent.mkdir(parents=True, exist_ok=True)

    dataset.to_csv(output_path, index=False)

    print("========== ICA DATASET ==========")
    print(f"Dataset saved: {output_path}")
    print(f"Total scenarios: {len(dataset)}")

    print("\nFirst 5 scenarios:")
    print(dataset.head())

    print("\nTarget Distribution:")
    print(dataset["Target"].value_counts())

    print("\nTarget Percentage:")
    print(
        (dataset["Target"].value_counts(normalize=True) * 100)
        .round(2)
    )

    print("\nVehicle Distribution:")
    print(dataset["Vehicle"].value_counts())

    print("\nRoad and Tire Distribution:")
    print(
        dataset.groupby(
            ["Road Condition", "Tire Compound"]
        ).size()
    )

    print("=================================")
