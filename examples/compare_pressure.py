
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt


data_dir = Path(r"C:\AirfoilLabData")

# Load both datasets
airfoillab = np.loadtxt(
    data_dir / "airfoillab_cp.txt",
    skiprows=1,
)

xfoil = np.loadtxt(
    data_dir / "xfoil_cp.txt",
    comments="#",
    skiprows=2,
)

# AirfoilLab columns: x, y, Cp
x_air = airfoillab[:, 0]
y_air = airfoillab[:, 1]
cp_air = airfoillab[:, 2]

# XFOIL columns: x, y, Cp
x_xfoil = xfoil[:, 0]
y_xfoil = xfoil[:, 1]
cp_xfoil = xfoil[:, 2]

# Separate upper and lower surfaces.
# AirfoilLab contour: upper TE -> LE -> lower TE
air_upper = y_air >= 0
air_lower = y_air < 0

# XFOIL coordinates: upper and lower surfaces
xfoil_upper = y_xfoil >= 0
xfoil_lower = y_xfoil < 0

# Sort each surface by x/c for plotting
def sorted_surface(x, cp, mask):
    indices = np.argsort(x[mask])
    return x[mask][indices], cp[mask][indices]


xa_u, cpa_u = sorted_surface(x_air, cp_air, air_upper)
xa_l, cpa_l = sorted_surface(x_air, cp_air, air_lower)

xx_u, cpx_u = sorted_surface(x_xfoil, cp_xfoil, xfoil_upper)
xx_l, cpx_l = sorted_surface(x_xfoil, cp_xfoil, xfoil_lower)

# Plot comparison
plt.figure(figsize=(10, 6))

plt.plot(xa_u, cpa_u, label="AirfoilLab - Upper", linewidth=2)
plt.plot(xa_l, cpa_l, label="AirfoilLab - Lower", linewidth=2)

plt.plot(xx_u, cpx_u, "--", label="XFOIL - Upper", linewidth=2)
plt.plot(xx_l, cpx_l, "--", label="XFOIL - Lower", linewidth=2)

plt.gca().invert_yaxis()

plt.xlabel("Chord position (x/c)")
plt.ylabel("Pressure coefficient (Cp)")
plt.title("NACA 0012 - AirfoilLab vs XFOIL at 5°")
plt.grid(True)
plt.legend()
plt.tight_layout()

output_file = data_dir / "pressure_comparison.png"
plt.savefig(output_file, dpi=300)
plt.show()

print(f"Comparison graph saved to: {output_file}")
