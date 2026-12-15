
import matplotlib.pyplot as plt

from airfoillab.aerodynamics.polar import analyze_polar


def compare_airfoils(
    designations: list[str] | None = None,
    angles: list[float] | None = None,
    reynolds: float = 500000,
    n_points: int = 160,
    chord: float = 1.0,
):
    """Compare aerodynamic performance of multiple NACA airfoils."""

    if designations is None:
        designations = ["0012", "2412", "4412"]

    if angles is None:
        angles = list(range(-4, 13, 2))

    if not designations:
        raise ValueError("At least one airfoil is required.")

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))

    for designation in designations:
        print(f"\nAnalyzing NACA {designation}...")

        results = analyze_polar(
            designation=designation,
            angles=angles,
            reynolds=reynolds,
            n_points=n_points,
            chord=chord,
        )

        by_alpha = {r["alpha"]: r for r in results}

        cl = [
            by_alpha[a]["viscous_cl"] if a in by_alpha else float("nan")
            for a in angles
        ]

        cd = [
            by_alpha[a]["cd"] if a in by_alpha else float("nan")
            for a in angles
        ]

        ld = [
            by_alpha[a]["ld"]
            if a in by_alpha and by_alpha[a]["viscous_cl"] > 0
            else float("nan")
            for a in angles
        ]

        axes[0].plot(angles, cl, "o-", label=f"NACA {designation}")
        axes[1].plot(cl, cd, "o-", label=f"NACA {designation}")
        axes[2].plot(angles, ld, "o-", label=f"NACA {designation}")

    axes[0].set_title("Lift Curve")
    axes[0].set_xlabel("Angle of Attack (°)")
    axes[0].set_ylabel("Lift Coefficient (CL)")

    axes[1].set_title("Drag Polar")
    axes[1].set_xlabel("Lift Coefficient (CL)")
    axes[1].set_ylabel("Drag Coefficient (CD)")

    axes[2].set_title("Aerodynamic Efficiency")
    axes[2].set_xlabel("Angle of Attack (°)")
    axes[2].set_ylabel("Lift-to-Drag Ratio (L/D)")

    for ax in axes:
        ax.grid(alpha=0.3)
        ax.legend()

    fig.suptitle(
        f"Airfoil Comparison (Re = {reynolds:,.0f})",
        fontsize=14,
    )

    fig.tight_layout()

    return fig, axes
