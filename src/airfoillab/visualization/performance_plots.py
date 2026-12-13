
import matplotlib.pyplot as plt

from airfoillab.aerodynamics.performance import analyze_polar


def plot_aerodynamic_polar(
    designation: str = "0012",
    angles: list[float] | None = None,
    reynolds: float = 500000,
    n_points: int = 160,
):
    results = analyze_polar(
        designation=designation,
        angles=angles,
        reynolds=reynolds,
        n_points=n_points,
    )

    alpha = [r["alpha"] for r in results]
    cl = [r["viscous_cl"] for r in results]
    cd = [r["cd"] for r in results]
    ld = [r["ld"] for r in results]

    fig, axes = plt.subplots(1, 3, figsize=(17, 5))

    # Lift curve
    axes[0].plot(alpha, cl, "o-", linewidth=2)
    axes[0].set_title("Lift Curve")
    axes[0].set_xlabel("Angle of Attack (degrees)")
    axes[0].set_ylabel("Lift Coefficient (CL)")
    axes[0].grid(alpha=0.3)

    # Drag polar
    axes[1].plot(cl, cd, "o-", linewidth=2)
    axes[1].set_title("Drag Polar")
    axes[1].set_xlabel("Lift Coefficient (CL)")
    axes[1].set_ylabel("Drag Coefficient (CD)")
    axes[1].grid(alpha=0.3)

    # Efficiency curve
    axes[2].plot(alpha, ld, "o-", linewidth=2)
    axes[2].set_title("Lift-to-Drag Ratio")
    axes[2].set_xlabel("Angle of Attack (degrees)")
    axes[2].set_ylabel("L/D")
    axes[2].grid(alpha=0.3)

    fig.suptitle(
        f"NACA {designation} - Aerodynamic Polar "
        f"(Re = {reynolds:,.0f})",
        fontsize=14,
    )

    plt.tight_layout()
    plt.show()

    return fig, axes


def compare_airfoils(
    designations: list[str] = ["0012", "2412", "4412"],
    angles: list[float] | None = None,
    reynolds: float = 500000,
    n_points: int = 160,
):
    if angles is None:
        angles = list(range(-4, 13, 2))

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))

    for designation in designations:
        print(f"\nAnalyzing NACA {designation}...")

        results = analyze_polar(
            designation=designation,
            angles=angles,
            reynolds=reynolds,
            n_points=n_points,
        )

        # Preserve missing operating points as gaps in the graphs.
        by_alpha = {r["alpha"]: r for r in results}

        alpha = angles

        cl = [
            by_alpha[a]["viscous_cl"]
            if a in by_alpha else float("nan")
            for a in angles
        ]

        cd = [
            by_alpha[a]["cd"]
            if a in by_alpha else float("nan")
            for a in angles
        ]

        # Show conventional positive-lift aerodynamic efficiency.
        ld = [
            by_alpha[a]["ld"]
            if a in by_alpha and by_alpha[a]["viscous_cl"] > 0
            else float("nan")
            for a in angles
        ]

        axes[0].plot(
            alpha, cl, "o-", label=f"NACA {designation}"
        )

        axes[1].plot(
            cl, cd, "o-", label=f"NACA {designation}"
        )

        axes[2].plot(
            alpha, ld, "o-", label=f"NACA {designation}"
        )

    axes[0].set_title("Lift Curve")
    axes[0].set_xlabel("Angle of Attack (degrees)")
    axes[0].set_ylabel("Lift Coefficient (CL)")

    axes[1].set_title("Drag Polar")
    axes[1].set_xlabel("Lift Coefficient (CL)")
    axes[1].set_ylabel("Drag Coefficient (CD)")

    axes[2].set_title("Aerodynamic Efficiency")
    axes[2].set_xlabel("Angle of Attack (degrees)")
    axes[2].set_ylabel("Lift-to-Drag Ratio (L/D)")

    for ax in axes:
        ax.grid(alpha=0.3)
        ax.legend()

    fig.suptitle(
        f"Airfoil Comparison (Re = {reynolds:,.0f})",
        fontsize=14,
    )

    plt.tight_layout()
    plt.show()

    return fig, axes
