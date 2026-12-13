
import numpy as np

from airfoillab.aerodynamics.flow_field import calculate_velocity_field

print("Velocity Field Angle Comparison")
print("--------------------------------")

for alpha in [0.0, 5.0, 10.0]:
    result = calculate_velocity_field(
        designation="0012",
        alpha=alpha,
        n_points=160,
        grid_resolution=150,
    )

    print(f"\nAngle of attack: {alpha}°")
    print(f"Lift coefficient: {result['cl']:.6f}")
    print(f"Minimum velocity: {np.min(result['speed']):.6f}")
    print(f"Maximum velocity: {np.max(result['speed']):.6f}")

    assert np.all(np.isfinite(result["speed"]))
    assert np.all(result["speed"] >= 0)

print("\nAll velocity-field checks passed.")
