
import matplotlib.pyplot as plt


def plot_aerodynamic_polar(results):
    """Plot aerodynamic polar curves from analyze_polar() results."""

    if not results:
        raise ValueError("No polar results available.")

    angles = [r["alpha"] for r in results]
    cl = [r["viscous_cl"] for r in results]
    cd = [r["cd"] for r in results]
    ld = [r["ld"] for r in results]

    fig, axes = plt.subplots(2, 2, figsize=(12, 9))

    # Lift coefficient vs angle of attack
    axes[0, 0].plot(angles, cl, marker="o")
    axes[0, 0].set_title("Lift Curve")
    axes[0, 0].set_xlabel("Angle of Attack (°)")
    axes[0, 0].set_ylabel("Lift Coefficient (CL)")
    axes[0, 0].grid(True)

    # Drag coefficient vs angle of attack
    axes[0, 1].plot(angles, cd, marker="o")
    axes[0, 1].set_title("Drag Curve")
    axes[0, 1].set_xlabel("Angle of Attack (°)")
    axes[0, 1].set_ylabel("Drag Coefficient (CD)")
    axes[0, 1].grid(True)

    # Lift-to-drag ratio vs angle of attack
    axes[1, 0].plot(angles, ld, marker="o")
    axes[1, 0].set_title("Lift-to-Drag Ratio")
    axes[1, 0].set_xlabel("Angle of Attack (°)")
    axes[1, 0].set_ylabel("CL / CD")
    axes[1, 0].grid(True)

    # Drag polar
    axes[1, 1].plot(cd, cl, marker="o")
    axes[1, 1].set_title("Drag Polar")
    axes[1, 1].set_xlabel("Drag Coefficient (CD)")
    axes[1, 1].set_ylabel("Lift Coefficient (CL)")
    axes[1, 1].grid(True)

    fig.tight_layout()

    return fig
