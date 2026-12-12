
import matplotlib.pyplot as plt

from airfoillab.aerodynamics.panel_method import solve_panel_method

result = solve_panel_method(
    "0012",
    alpha=5.0,
    n_points=160,
)

panels = result["panels"]
cp = result["cp"]

x = panels["midpoints"][:, 0]
y = panels["midpoints"][:, 1]

upper = y >= 0
lower = y < 0

plt.figure(figsize=(10, 6))

plt.plot(x[upper], cp[upper], label="Upper surface")
plt.plot(x[lower], cp[lower], label="Lower surface")

plt.axhline(0, color="black", linewidth=0.8)
plt.gca().invert_yaxis()

plt.xlabel("Chord position (x/c)")
plt.ylabel("Pressure coefficient (Cp)")
plt.title("NACA 0012 Pressure Distribution at 5°")
plt.legend()
plt.grid(True)

plt.tight_layout()
plt.show()
