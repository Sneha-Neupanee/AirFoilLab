
import numpy as np

from airfoillab.aerodynamics.flow_field import calculate_velocity_field


result = calculate_velocity_field(
    designation="0012",
    alpha=5.0,
    n_points=160,
    grid_resolution=100,
)

print("Velocity Field Test")
print("-------------------")
print(f"Lift coefficient: {result['cl']:.6f}")
print(f"Grid shape: {result['speed'].shape}")
print(f"Minimum velocity: {np.min(result['speed']):.6f}")
print(f"Maximum velocity: {np.max(result['speed']):.6f}")

assert result["speed"].shape == (100, 100)
assert np.all(np.isfinite(result["speed"]))
assert np.all(result["speed"] >= 0)

print("\nVelocity field calculation successful.")
