
import math
import matplotlib.pyplot as plt

from airfoillab.aerodynamics.performance import (
    analyze_performance,
    analyze_custom_airfoil,
)


# Operating conditions
REYNOLDS = 500000
N_POINTS = 160
ANGLES = list(range(-2, 11, 2))

# Best candidate from the optimization run
OPTIMIZED_GEOMETRY = {
    "max_camber": 0.0587,
    "camber_position": 0.4885,
    "thickness": 0.1058,
}

original_results = []
optimized_results = []

print("=" * 60)
print("AIRFOILLAB - ORIGINAL VS OPTIMIZED PERFORMANCE")
print("=" * 60)

for alpha in ANGLES:
    print(f"\nAnalyzing angle of attack: {alpha}°")

    # Original NACA 2412
    try:
        original = analyze_performance(
            designation="2412",
            alpha=alpha,
            reynolds=REYNOLDS,
            n_points=N_POINTS,
        )
        original_results.append(original)
        print(
            f"  NACA 2412: CL={original['viscous_cl']:.4f}, "
            f"CD={original['cd']:.5f}, "
            f"L/D={original['ld']:.2f}"
        )
    except (RuntimeError, TimeoutError, ValueError) as error:
        print(f"  NACA 2412 unavailable: {error}")

    # Optimized airfoil
    try:
        optimized = analyze_custom_airfoil(
            **OPTIMIZED_GEOMETRY,
            alpha=alpha,
            reynolds=REYNOLDS,
            n_points=N_POINTS,
        )
        optimized_results.append(optimized)
        print(
            f"  Optimized: CL={optimized['cl']:.4f}, "
            f"CD={optimized['cd']:.5f}, "
            f"L/D={optimized['ld']:.2f}"
        )
    except (RuntimeError, TimeoutError, ValueError) as error:
        print(f"  Optimized airfoil unavailable: {error}")


if not original_results or not optimized_results:
    raise RuntimeError(
        "Insufficient successful XFOIL results to compare the airfoils."
    )


# Plot aerodynamic performance
fig, axes = plt.subplots(1, 3, figsize=(18, 5))

# Lift coefficient vs angle of attack
axes[0].plot(
    [r["alpha"] for r in original_results],
    [r["viscous_cl"] for r in original_results],
    "o-",
    label="NACA 2412",
)
axes[0].plot(
    [r["alpha"] for r in optimized_results],
    [r["cl"] for r in optimized_results],
    "s-",
    label="Optimized Airfoil",
)
axes[0].set_title("Lift Curve")
axes[0].set_xlabel("Angle of Attack (degrees)")
axes[0].set_ylabel("Lift Coefficient (CL)")
axes[0].grid(True)
axes[0].legend()

# Drag coefficient vs lift coefficient
axes[1].plot(
    [r["viscous_cl"] for r in original_results],
    [r["cd"] for r in original_results],
    "o-",
    label="NACA 2412",
)
axes[1].plot(
    [r["cl"] for r in optimized_results],
    [r["cd"] for r in optimized_results],
    "s-",
    label="Optimized Airfoil",
)
axes[1].set_title("Drag Polar")
axes[1].set_xlabel("Lift Coefficient (CL)")
axes[1].set_ylabel("Drag Coefficient (CD)")
axes[1].grid(True)
axes[1].legend()

# Lift-to-drag ratio vs angle of attack
axes[2].plot(
    [r["alpha"] for r in original_results],
    [r["ld"] for r in original_results],
    "o-",
    label="NACA 2412",
)
axes[2].plot(
    [r["alpha"] for r in optimized_results],
    [r["ld"] for r in optimized_results],
    "s-",
    label="Optimized Airfoil",
)
axes[2].set_title("Aerodynamic Efficiency")
axes[2].set_xlabel("Angle of Attack (degrees)")
axes[2].set_ylabel("Lift-to-Drag Ratio (L/D)")
axes[2].grid(True)
axes[2].legend()

plt.suptitle(
    "NACA 2412 vs Optimized Airfoil "
    f"(Re = {REYNOLDS:,})"
)
plt.tight_layout()
plt.show()
