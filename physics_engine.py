
# src/physics_engine.py

import math

from src.vehicle_profiles import get_vehicle_profile


# Physical constants
G = 9.81
AIR_DENSITY = 1.225

# Tire model assumptions
REFERENCE_TIRE_WIDTH = 235
REFERENCE_WHEEL_LOAD = 3500
TIRE_WIDTH_EXPONENT = 0.49


ROAD_FRICTION = {
    "Dry": 0.90,
    "Wet": 0.60
}

TIRE_COMPOUNDS = {
    "High Grip": 1.10,
    "Balanced": 1.00,
    "Long Life": 0.90
}


def calculate_lateral_acceleration(speed_kmh, radius):
    """Calculate lateral acceleration in m/s²."""

    if speed_kmh <= 0 or radius <= 0:
        raise ValueError("Speed and radius must be positive.")

    speed_ms = speed_kmh / 3.6

    return (speed_ms ** 2) / radius


def calculate_downforce(speed_kmh, vehicle):
    """Estimate aerodynamic downforce in Newtons."""

    speed_ms = speed_kmh / 3.6

    return (
        0.5
        * AIR_DENSITY
        * speed_ms ** 2
        * vehicle["aero_cla"]
    )



def calculate_tire_width_factor(tire_width):
    """Estimate the effect of tire width on grip capacity."""

    if tire_width <= 0:
        raise ValueError("Tire width must be positive.")

    factor = (
        tire_width / REFERENCE_TIRE_WIDTH
    ) ** TIRE_WIDTH_EXPONENT

    return max(0.85, min(factor, 1.20))




def calculate_wheel_loads(vehicle, lateral_acceleration, downforce):
    """
    Estimate normal load on all four wheels
    and detect wheel lift.

    Returns:
        wheel_loads: tuple of four wheel loads
        wheel_status: dictionary of contact statuses
    """

    mass = vehicle["mass"]
    front_distribution = vehicle["front_weight_distribution"]

    front_track = vehicle["front_track"]
    rear_track = vehicle["rear_track"]

    front_roll = vehicle["front_roll_distribution"]
    cg_height = vehicle["cg_height"]

    # Static axle loads
    total_weight = mass * G

    front_static = total_weight * front_distribution
    rear_static = total_weight * (1 - front_distribution)

    # Aerodynamic downforce distribution
    aero_balance = vehicle["aero_balance"]

    front_aero = downforce * aero_balance
    rear_aero = downforce * (1 - aero_balance)

    front_axle_load = front_static + front_aero
    rear_axle_load = rear_static + rear_aero

    # Lateral load transfer
    total_transfer = mass * lateral_acceleration * cg_height

    front_transfer = total_transfer * front_roll
    rear_transfer = total_transfer * (1 - front_roll)

    # Raw wheel loads before ground-contact limits
    raw_loads = {
        "Front Outer": (
            front_axle_load / 2
            + front_transfer / (2 * front_track)
        ),
        "Front Inner": (
            front_axle_load / 2
            - front_transfer / (2 * front_track)
        ),
        "Rear Outer": (
            rear_axle_load / 2
            + rear_transfer / (2 * rear_track)
        ),
        "Rear Inner": (
            rear_axle_load / 2
            - rear_transfer / (2 * rear_track)
        )
    }

    # Detect wheel contact
    wheel_status = {
        name: "Ground Contact" if load > 0 else "Wheel Lift"
        for name, load in raw_loads.items()
    }

    # Physical normal loads cannot be negative
    wheel_loads = tuple(
        max(0, load) for load in raw_loads.values()
    )

    return wheel_loads, wheel_status


def calculate_grip_capacity(
    vehicle,
    wheel_loads,
    road_condition,
    tire_compound,
    tire_width
):
    """Estimate total lateral tire force capacity."""

    if road_condition not in ROAD_FRICTION:
        raise ValueError("Unknown road condition.")

    if tire_compound not in TIRE_COMPOUNDS:
        raise ValueError("Unknown tire compound.")

    road_mu = ROAD_FRICTION[road_condition]
    compound_factor = TIRE_COMPOUNDS[tire_compound]

    width_factor = calculate_tire_width_factor(tire_width)

    mu = road_mu * compound_factor

    sensitivity = vehicle["tire_load_sensitivity"]

    total_capacity = 0

    for load in wheel_loads:

        if load <= 0:
            continue

        load_factor = (
            load / REFERENCE_WHEEL_LOAD
        ) ** (-sensitivity)

        tire_capacity = (
            mu
            * load
            * load_factor
            * width_factor
        )

        total_capacity += tire_capacity

    return total_capacity


def run_physics_test(
    vehicle_name,
    speed_kmh,
    radius,
    road_condition,
    tire_compound,
    tire_width
):
    """Run the complete simplified physics simulation."""

    vehicle = get_vehicle_profile(vehicle_name)

    # 1. Required lateral acceleration
    lateral_acceleration = calculate_lateral_acceleration(
        speed_kmh,
        radius
    )

    # 2. Aerodynamic downforce
    downforce = calculate_downforce(
        speed_kmh,
        vehicle
    )

    # 3. Maximum available lateral acceleration
    max_lateral_acceleration = calculate_max_grip_acceleration(
        vehicle,
        downforce,
        road_condition,
        tire_compound,
        tire_width
    )

    # 4. Wheel loads and wheel status
    wheel_loads, wheel_status = calculate_wheel_loads(
        vehicle,
        max_lateral_acceleration,
        downforce
    )

    # 5. Grip force at estimated limit
    grip_force = calculate_grip_capacity(
        vehicle,
        wheel_loads,
        road_condition,
        tire_compound,
        tire_width
    )

    # 6. Grip utilization
    grip_utilization = (
        lateral_acceleration
        / max_lateral_acceleration
    )

    # 7. Recommended corner speed
    recommended_speed = calculate_recommended_speed(
        max_lateral_acceleration,
        radius,
        speed_kmh
    )

    # 8. Physical risk verdict
    exceeds_grip_limit = grip_utilization > 1.0

    # 9. Return results
    return {
        "Vehicle": vehicle_name,
        "Speed": speed_kmh,
        "Corner Radius": radius,

        "Lateral Acceleration": round(
            lateral_acceleration, 2
        ),

        "Downforce": round(downforce, 0),

        "Wheel Loads": tuple(
            round(load, 0) for load in wheel_loads
        ),

        "Wheel Status": wheel_status,

        "Grip Force": round(grip_force, 0),

        "Max Lateral Acceleration": round(
            max_lateral_acceleration, 2
        ),

        "Recommended Speed": round(
            recommended_speed, 0
        ),

        "Grip Utilization": round(
            grip_utilization, 3
        ),

        "Exceeds Grip Limit": exceeds_grip_limit
    }


def calculate_max_grip_acceleration(
    vehicle,
    downforce,
    road_condition,
    tire_compound,
    tire_width,
    tolerance=0.0001,
    max_iterations=1000
):
    acceleration = 0.1

    for _ in range(max_iterations):

        wheel_loads, wheel_status = calculate_wheel_loads(
            vehicle,
            acceleration,
            downforce
        )

        grip_force = calculate_grip_capacity(
            vehicle,
            wheel_loads,
            road_condition,
            tire_compound,
            tire_width
        )

        calibration_factor = vehicle["vehicle_calibration_factor"]

        new_acceleration = (
            grip_force * calibration_factor / vehicle["mass"]
        )

        if abs(new_acceleration - acceleration) < tolerance:
            return new_acceleration

        acceleration = new_acceleration

    return acceleration

def calculate_recommended_speed(max_lateral_acceleration, radius, current_speed):
    """
    Calculate a conservative recommended cornering speed.
    Returns speed in km/h.
    """

    if radius <= 0:
        raise ValueError("Corner radius must be positive.")

    if max_lateral_acceleration <= 0:
        raise ValueError("Maximum lateral acceleration must be positive.")

    safety_factor = 0.90

    speed_ms = (max_lateral_acceleration * radius) ** 0.5
    speed_kmh = speed_ms * 3.6

    recommended_speed = speed_kmh * safety_factor

    return min(recommended_speed, current_speed)