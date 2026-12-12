
from airfoillab.aerodynamics.panel_method import solve_panel_method


result = solve_panel_method(
    designation="2412",
    alpha=5.0,
    n_points=200,
)

print("\n--- AirfoilLab Aerodynamic Analysis ---")

print("Airfoil: NACA 2412")
print("Angle of attack:", result["alpha"], "degrees")
print("Number of panels:", len(result["cp"]))

print("Vortex strength:", result["gamma"])
print("Lift coefficient (CL):", result["cl"])

print("\nPressure coefficient:")
print("Minimum Cp:", result["cp"].min())
print("Maximum Cp:", result["cp"].max())
