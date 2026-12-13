
from airfoillab.aerodynamics.performance import analyze_polar

results = analyze_polar(
    designation="0012",
    angles=[-4, -2, 0, 2, 4, 6, 8, 10, 12],
    reynolds=500000,
    n_points=160,
)

print("\nNACA 0012 AERODYNAMIC POLAR")
print("-" * 65)
print(
    f"{'Alpha':>8} {'CL':>10} {'CD':>10} "
    f"{'CM':>10} {'L/D':>10}"
)

for result in results:
    print(
        f"{result['alpha']:8.2f} "
        f"{result['viscous_cl']:10.5f} "
        f"{result['cd']:10.5f} "
        f"{result['cm']:10.5f} "
        f"{result['ld']:10.3f}"
    )

print(f"\nSuccessful operating points: {len(results)}")
