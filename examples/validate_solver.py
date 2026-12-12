
from airfoillab.aerodynamics.panel_method import solve_panel_method


cases = [
    ("0012", 0.0),
    ("0012", 5.0),
    ("2412", 0.0),
    ("2412", 5.0),
    ("2412", 10.0),
]

print("\n--- AirfoilLab Solver Validation ---")

for designation, alpha in cases:
    result = solve_panel_method(
        designation=designation,
        alpha=alpha,
        n_points=200,
    )

    print(
        f"NACA {designation} | "
        f"Alpha: {alpha:5.1f}° | "
        f"CL: {result['cl']: .5f} | "
        f"Min Cp: {result['cp'].min(): .5f} | "
        f"Max Cp: {result['cp'].max(): .5f}"
    )

