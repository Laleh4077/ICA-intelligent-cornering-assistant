
# src/vehicle_profiles.py

# Vehicle profiles for ICA
# All dimensions are in meters unless stated otherwise.
# Some dynamic parameters are engineering estimates.
# Vehicle calibration factors are experimental project adjustments.

VEHICLES = {

    "Mercedes-AMG GT S": {
        "year": 2016,
        "mass": 1676,
        "wheelbase": 2.629,
        "front_track": 1.679,
        "rear_track": 1.651,
        "cg_height": 0.46,
        "front_weight_distribution": 0.47,
        "aero_cla": 0.35,
        "aero_balance": 0.45,
        "front_roll_distribution": 0.50,
        "tire_load_sensitivity": 0.10,
        "factory_tire_width": 280,
        "drivetrain": "RWD",
        "vehicle_calibration_factor": 1.20
    },

    "Lexus RC F": {
        "year": 2015,
        "mass": 1795,
        "wheelbase": 2.730,
        "front_track": 1.555,
        "rear_track": 1.560,
        "cg_height": 0.52,
        "front_weight_distribution": 0.546,
        "aero_cla": 0.20,
        "aero_balance": 0.40,
        "front_roll_distribution": 0.55,
        "tire_load_sensitivity": 0.11,
        "factory_tire_width": 265,
        "drivetrain": "RWD",
        "vehicle_calibration_factor": 1.15
    },

    "Peugeot 207 TU5": {
        "year": 2020,
        "mass": 1087,
        "wheelbase": 2.443,
        "front_track": 1.423,
        "rear_track": 1.418,
        "cg_height": 0.55,
        "front_weight_distribution": 0.60,
        "aero_cla": 0.05,
        "aero_balance": 0.40,
        "front_roll_distribution": 0.60,
        "tire_load_sensitivity": 0.12,
        "factory_tire_width": 185,
        "drivetrain": "FWD",
        "vehicle_calibration_factor": 0.80
    },

    "Bentley Continental GT Speed": {
        "year": 2025,
        "mass": 2458,
        "wheelbase": 2.851,
        "front_track": 1.68,
        "rear_track": 1.66,
        "cg_height": 0.50,
        "front_weight_distribution": 0.54,
        "aero_cla": 0.45,
        "aero_balance": 0.50,
        "front_roll_distribution": 0.54,
        "tire_load_sensitivity": 0.10,
        "factory_tire_width": 295,
        "drivetrain": "AWD",
        "vehicle_calibration_factor": 1.15,
    },

    "Toyota Land Cruiser 80 1FZ-FE": {
        "year": 1995,
        "mass": 2240,
        "wheelbase": 2.850,
        "front_track": 1.595,
        "rear_track": 1.600,
        "cg_height": 0.80,
        "front_weight_distribution": 0.53,
        "aero_cla": 0.05,
        "aero_balance": 0.50,
        "front_roll_distribution": 0.55,
        "tire_load_sensitivity": 0.13,
        "factory_tire_width": 275,
        "drivetrain": "AWD",
        "vehicle_calibration_factor": 1.00
    }
}

TIRE_WIDTH_OPTIONS = [185, 205, 235, 265, 275, 295, 305]


def get_vehicle_profile(vehicle_name):
    if vehicle_name not in VEHICLES:
        raise ValueError(f"Unknown vehicle: {vehicle_name}")

    return VEHICLES[vehicle_name].copy()
