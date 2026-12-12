
import numpy as np

from airfoillab.aerodynamics.panel_method import solve_panel_method

angles = [-6, -4, -2, 0, 2, 4, 6]

print("\n--- NACA 0012 Lift Curve Validation ---")
print(f"{'Alpha':>8} {'Panel CL':>12} {'Theory CL':>12}")

for alpha in angles:
    result = solve_panel_method(
        "0012",
        alpha=alpha,
        n_points=160,
    )

    theoretical_cl = 2 * np.pi * np.radians(alpha)

    print(
        f"{alpha:8.1f} "
        f"{result['cl']:12.6f} "
        f"{theoretical_cl:12.6f}"
    )
