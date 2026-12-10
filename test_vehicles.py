
from src.vehicle_profiles import get_vehicle_profile
from src.physics_engine import calculate_max_grip_acceleration

vehicles = [
    ("Mercedes-AMG GT S", 280),
    ("Lexus RC F", 265),
    ("Peugeot 207 TU5", 185)
]

for name, width in vehicles:
    vehicle = get_vehicle_profile(name)

    print("\n--------------------------")
    print("Vehicle:", name)
    print("Calibration Factor:", vehicle["vehicle_calibration_factor"])

    result = calculate_max_grip_acceleration(
        vehicle=vehicle,
        downforce=0,
        road_condition="Dry",
        tire_compound="Balanced",
        tire_width=width
    )

    print("Max Acceleration:", round(result, 3))
