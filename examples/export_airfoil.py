
from pathlib import Path

import numpy as np

from airfoillab.geometry.naca import generate_naca4


# Generate NACA 0012 geometry
geometry = generate_naca4("0012", n_points=160)

upper = geometry["upper"]
lower = geometry["lower"]

# Coordinate order:
# Upper trailing edge -> leading edge -> lower trailing edge
coordinates = np.vstack((
    upper[::-1],
    lower[1:],
))

# Export coordinates for XFOIL
output_dir = Path(r"C:\AirfoilLabData")
output_dir.mkdir(parents=True, exist_ok=True)

output_file = output_dir / "naca0012_airfoillab.dat"

with output_file.open("w", encoding="ascii") as file:
    file.write("NACA 0012 - AirfoilLab geometry\n")
    np.savetxt(file, coordinates, fmt="%.10f")

# Geometry checks
chord = np.max(coordinates[:, 0]) - np.min(coordinates[:, 0])
thickness = np.max(upper[:, 1]) - np.min(lower[:, 1])
te_gap = np.linalg.norm(coordinates[0] - coordinates[-1])

print("Airfoil exported successfully.")
print(f"File: {output_file}")
print(f"Coordinate points: {len(coordinates)}")
print(f"Chord: {chord:.6f}")
print(f"Maximum thickness: {thickness:.6f}")
print(f"Trailing-edge gap: {te_gap:.12f}")
