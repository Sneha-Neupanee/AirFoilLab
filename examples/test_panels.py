import numpy as np

from airfoillab.aerodynamics.panels import build_panels


panels = build_panels("2412")

print("Number of panels:", len(panels["lengths"]))
print("Total panel length:", np.sum(panels["lengths"]))
print("First 5 panel lengths:", panels["lengths"][:5])
print("First 5 panel midpoints:\n", panels["midpoints"][:5])
print("First 5 outward normals:\n", panels["normals"][:5])

print(
    "All panel lengths positive:",
    np.all(panels["lengths"] > 0),
)