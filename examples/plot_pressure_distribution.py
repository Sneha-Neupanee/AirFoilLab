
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

# Panel ordering follows the airfoil contour.
upper_x = x[:159]
upper_cp = cp[:159]

lower_x = x[159:]
lower_cp = cp[159:]

# Sort each surface from leading edge to trailing edge.
upper_order = upper_x.argsort()
lower_order = lower_x.argsort()

plt.figure(figsize=(10, 6))

plt.plot(
    upper_x[upper_order],
    upper_cp[upper_order],
    label="Upper surface",
)

plt.plot(
    lower_x[lower_order],
    lower_cp[lower_order],
    label="Lower surface",
)

plt.axhline(0, color="black", linewidth=0.8)
plt.gca().invert_yaxis()

plt.xlabel("Chord position (x/c)")
plt.ylabel("Pressure coefficient (Cp)")
plt.title("NACA 0012 Pressure Distribution at 5°")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
