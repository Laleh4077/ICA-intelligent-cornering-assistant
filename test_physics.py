from src.physics_engine import run_physics_test

result = run_physics_test(
    vehicle_name="Mercedes-AMG GT S",
    speed_kmh=100,
    radius=100,
    road_condition="Wet",
    tire_compound="Balanced",
    tire_width=280
)

print("\n========== ICA PHYSICS TEST ==========")

for key, value in result.items():
    print(f"{key}: {value}")

print("======================================")