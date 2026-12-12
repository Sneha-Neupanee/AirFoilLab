
import matplotlib.pyplot as plt
from matplotlib.path import Path as MplPath
import numpy as np
from airfoillab.aerodynamics.flow_field import calculate_velocity_field
from airfoillab.geometry.naca import generate_naca4


def plot_velocity_field(
    designation: str = "0012",
    alpha: float = 5.0,
    n_points: int = 160,
    grid_resolution: int = 150,
    chord: float = 1.0,
    save_path: str | None = None,
):
    result = calculate_velocity_field(
        designation=designation,
        alpha=alpha,
        n_points=n_points,
        chord=chord,
        grid_resolution=grid_resolution,
    )

    geometry = generate_naca4(
        designation=designation,
        n_points=n_points,
        chord=chord,
    )

    # Create a polygon representing the solid airfoil.
    airfoil_polygon = np.vstack((
        geometry["upper"],
        geometry["lower"][::-1],
    ))

    airfoil_path = MplPath(airfoil_polygon)

    grid_points = np.column_stack((
        result["X"].ravel(),
        result["Y"].ravel(),
    ))

    inside_airfoil = airfoil_path.contains_points(
        grid_points
    ).reshape(result["X"].shape)

    X = result["X"]
    Y = result["Y"]
    speed = result["speed"]
    U = result["U"]
    V = result["V"]

    speed = np.ma.array(speed, mask=inside_airfoil)
    U = np.ma.array(U, mask=inside_airfoil)
    V = np.ma.array(V, mask=inside_airfoil)

    fig, ax = plt.subplots(figsize=(12, 5))

    contour = ax.contourf(
        X,
        Y,
        speed,
        levels=50,
        cmap="jet",
    )

    ax.streamplot(
        X,
        Y,
        U,
        V,
        color="white",
        density=1.5,
        linewidth=0.8,
        arrowsize=1.0,
        
    )

    plt.colorbar(
        contour,
        ax=ax,
        label="Velocity magnitude",
    )

    ax.plot(
        geometry["upper"][:, 0],
        geometry["upper"][:, 1],
        color="black",
        linewidth=2,
    )

    ax.plot(
        geometry["lower"][:, 0],
        geometry["lower"][:, 1],
        color="black",
        linewidth=2,
    )

    ax.set_title(
        f"NACA {designation} - Velocity Field at {alpha}°"
    )

    ax.set_xlabel("Chord position (x)")
    ax.set_ylabel("Vertical position (y)")

    ax.set_aspect("equal")
    ax.grid(alpha=0.2)

    plt.tight_layout()

    if save_path:
        fig.savefig(save_path, dpi=300, bbox_inches="tight")

    plt.show()

    return fig, ax
