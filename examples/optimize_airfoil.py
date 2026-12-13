
import matplotlib.pyplot as plt

from airfoillab.aerodynamics.performance import (
    analyze_performance,
    analyze_custom_airfoil,
)
from airfoillab.geometry.naca import (
    generate_naca4,
    generate_custom_airfoil,
)
from airfoillab.optimization.optimizer import optimize_airfoil


# Operating conditions
ALPHA = 5.0
REYNOLDS = 500000
N_POINTS = 160


print("=" * 55)
print("AIRFOILLAB - AIRFOIL OPTIMIZATION")
print("=" * 55)


# 1. Analyze the original NACA 2412.
print("\nAnalyzing original NACA 2412...")

original_result = analyze_performance(
    designation="2412",
    alpha=ALPHA,
    reynolds=REYNOLDS,
    n_points=N_POINTS,
)

original_geometry = generate_naca4(
    designation="2412",
    n_points=N_POINTS,
)


# 2. Run the optimization.
print("\nStarting optimization...")

optimization = optimize_airfoil(
    alpha=ALPHA,
    reynolds=REYNOLDS,
    n_points=N_POINTS,
    initial_guess=(0.02, 0.4, 0.12),
    max_evaluations=40,
)


# 3. Retrieve optimized geometry and performance.
best = optimization["best_result"]

optimized_geometry = generate_custom_airfoil(
    max_camber=optimization["max_camber"],
    camber_position=optimization["camber_position"],
    thickness=optimization["thickness"],
    n_points=N_POINTS,
)


# 4. Print comparison.
print("\n" + "=" * 55)
print("OPTIMIZATION RESULTS")
print("=" * 55)

print("\nOriginal NACA 2412")
print(f"CL:  {original_result['viscous_cl']:.5f}")
print(f"CD:  {original_result['cd']:.5f}")
print(f"L/D: {original_result['ld']:.3f}")

print("\nOptimized Airfoil")
print(f"Camber:          {optimization['max_camber'] * 100:.2f}%")
print(f"Camber position: {optimization['camber_position'] * 100:.2f}%")
print(f"Thickness:       {optimization['thickness'] * 100:.2f}%")
print(f"CL:              {best['cl']:.5f}")
print(f"CD:              {best['cd']:.5f}")
print(f"L/D:             {best['ld']:.3f}")

improvement = (
    (best["ld"] - original_result["ld"])
    / original_result["ld"]
) * 100

print(f"\nL/D improvement: {improvement:.2f}%")
print(f"Evaluations: {optimization['evaluations']}")


# 5. Visualize original and optimized geometries.
fig, ax = plt.subplots(figsize=(12, 5))

ax.plot(
    original_geometry["upper"][:, 0],
    original_geometry["upper"][:, 1],
    "b-",
    label="NACA 2412",
)

ax.plot(
    original_geometry["lower"][:, 0],
    original_geometry["lower"][:, 1],
    "b-",
)

ax.plot(
    optimized_geometry["upper"][:, 0],
    optimized_geometry["upper"][:, 1],
    "r-",
    label="Optimized Airfoil",
)

ax.plot(
    optimized_geometry["lower"][:, 0],
    optimized_geometry["lower"][:, 1],
    "r-",
)

ax.set_title("Original vs Optimized Airfoil")
ax.set_xlabel("Chord Position (m)")
ax.set_ylabel("Vertical Position (m)")
ax.axis("equal")
ax.grid(alpha=0.3)
ax.legend()

plt.tight_layout()
plt.show()
