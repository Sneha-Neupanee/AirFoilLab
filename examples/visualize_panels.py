
import matplotlib.pyplot as plt

from airfoillab.aerodynamics.panels import build_panels


panels = build_panels("2412", n_points=200)

points = panels["points"]
midpoints = panels["midpoints"]
normals = panels["normals"]

fig, ax = plt.subplots(figsize=(14, 6))

# Airfoil contour
ax.plot(
    points[:, 0],
    points[:, 1],
    "b-",
    linewidth=1,
    label="Airfoil panels",
)

# Panel midpoints
ax.scatter(
    midpoints[:, 0],
    midpoints[:, 1],
    s=5,
    color="red",
    label="Panel midpoints",
)

# Outward normal vectors
ax.quiver(
    midpoints[:, 0],
    midpoints[:, 1],
    normals[:, 0],
    normals[:, 1],
    color="green",
    scale=35,
    width=0.002,
    label="Outward normals",
)

ax.set_title("NACA 2412 - Panel Geometry")
ax.set_xlabel("Chord Position (m)")
ax.set_ylabel("Vertical Position (m)")
ax.set_aspect("equal", adjustable="box")
ax.grid(True, alpha=0.3)
ax.legend()

plt.show()
