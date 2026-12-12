
from pathlib import Path

import numpy as np

from airfoillab.aerodynamics.panel_method import solve_panel_method


# Run AirfoilLab at the same operating condition as XFOIL
result = solve_panel_method(
    designation="0012",
    alpha=5.0,
    n_points=160,
    chord=1.0,
    v_inf=1.0,
)

panels = result["panels"]

# One Cp value exists at each panel midpoint
midpoints = panels["midpoints"]
cp = result["cp"]

# Export x, y and Cp
data = np.column_stack((
    midpoints[:, 0],
    midpoints[:, 1],
    cp,
))

output_dir = Path(r"C:\AirfoilLabData")
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "airfoillab_cp.txt"

np.savetxt(
    output_file,
    data,
    header="x y Cp",
    fmt="%.10f",
)

print("AirfoilLab pressure distribution exported.")
print(f"File: {output_file}")
print(f"Number of panels: {len(cp)}")
print(f"Angle of attack: {result['alpha']:.2f} degrees")
print(f"Lift coefficient: {result['cl']:.6f}")
print(f"Minimum Cp: {np.min(cp):.6f}")
print(f"Maximum Cp: {np.max(cp):.6f}")
