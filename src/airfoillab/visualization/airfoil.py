
import matplotlib.pyplot as plt

from airfoillab.geometry.naca import generate_naca4


def plot_airfoil(
    designation: str,
    n_points: int = 200,
    chord: float = 1.0,
    show_camber: bool = True,
    save_path: str | None = None,
) -> None:
    """
    Plot the geometry of a NACA 4-digit airfoil.
    """

    airfoil = generate_naca4(
        designation=designation,
        n_points=n_points,
        chord=chord,
    )

    upper = airfoil["upper"]
    lower = airfoil["lower"]
    camber = airfoil["camber"]

    fig, ax = plt.subplots(figsize=(12, 5))

    ax.plot(upper[:, 0], upper[:, 1], label="Upper Surface", linewidth=2)
    ax.plot(lower[:, 0], lower[:, 1], label="Lower Surface", linewidth=2)

    if show_camber:
        ax.plot(
            camber[:, 0],
            camber[:, 1],
            linestyle="--",
            label="Mean Camber Line",
        )

    ax.axhline(y=0, linestyle=":", linewidth=1, label="Chord Line")

    ax.set_title(f"NACA {designation} Airfoil Geometry")
    ax.set_xlabel("Chord Position (m)")
    ax.set_ylabel("Vertical Position (m)")
    ax.set_aspect("equal", adjustable="box")
    ax.grid(True, alpha=0.3)
    ax.legend()

    if save_path:
        fig.savefig(save_path, dpi=300, bbox_inches="tight")

    plt.show()


def compare_airfoils(
    designations: list[str] | None = None,
    n_points: int = 200,
    chord: float = 1.0,
) -> None:
    """
    Compare multiple NACA 4-digit airfoil geometries.
    """

    if designations is None:
        designations = ["0012", "2412", "4412"]

    fig, ax = plt.subplots(figsize=(12, 6))

    for designation in designations:
        airfoil = generate_naca4(
            designation=designation,
            n_points=n_points,
            chord=chord,
        )

        upper = airfoil["upper"]
        lower = airfoil["lower"]

        ax.plot(
            upper[:, 0] / chord,
            upper[:, 1] / chord,
            label=f"NACA {designation}",
        )

        ax.plot(
            lower[:, 0] / chord,
            lower[:, 1] / chord,
            linestyle="--",
        )

    ax.set_title("Comparison of NACA 4-Digit Airfoils")
    ax.set_xlabel("Normalized Chord Position (x/c)")
    ax.set_ylabel("Normalized Vertical Position (y/c)")
    ax.set_aspect("equal", adjustable="box")
    ax.grid(True, alpha=0.3)
    ax.legend()

    plt.show()
