
import numpy as np

from airfoillab.aerodynamics.panel_method import solve_panel_method


def calculate_velocity_field(
    designation: str,
    alpha: float = 5.0,
    n_points: int = 160,
    chord: float = 1.0,
    v_inf: float = 1.0,
    grid_resolution: int = 100,
    x_range: tuple[float, float] = (-0.5, 1.5),
    y_range: tuple[float, float] = (-0.5, 0.5),
) -> dict[str, np.ndarray | float]:
    """
    Calculate the velocity field around an airfoil using
    the Hess-Smith panel method.
    """

    if grid_resolution < 2:
        raise ValueError("Grid resolution must be at least 2.")

    result = solve_panel_method(
        designation=designation,
        alpha=alpha,
        n_points=n_points,
        chord=chord,
        v_inf=v_inf,
    )

    panels = result["panels"]
    starts = panels["starts"]
    lengths = panels["lengths"]
    tangents = panels["tangents"]

    source_strengths = result["source_strengths"]
    gamma = result["gamma"]
    freestream = result["freestream"]

    x = np.linspace(*x_range, grid_resolution)
    y = np.linspace(*y_range, grid_resolution)

    X, Y = np.meshgrid(x, y)

    points = np.column_stack((X.ravel(), Y.ravel()))

    velocity = np.tile(freestream, (len(points), 1))

    gauss_nodes, gauss_weights = np.polynomial.legendre.leggauss(16)

    for j in range(len(lengths)):
        s = 0.5 * lengths[j] * (gauss_nodes + 1)
        weights = 0.5 * lengths[j] * gauss_weights

        panel_points = (
            starts[j][None, :]
            + s[:, None] * tangents[j][None, :]
        )

        r = points[:, None, :] - panel_points[None, :, :]

        r_squared = np.sum(r**2, axis=2)

        valid = r_squared > 1e-20

        source_contribution = np.zeros_like(r)

        source_contribution[valid] = (
            r[valid] / r_squared[valid, None]
        )

        source_velocity = np.sum(
            weights[None, :, None] * source_contribution,
            axis=1,
        ) / (2.0 * np.pi)

        vortex_velocity = np.column_stack((
            -source_velocity[:, 1],
            source_velocity[:, 0],
        ))

        velocity += (
            source_strengths[j] * source_velocity
            + gamma * vortex_velocity
        )

    U = velocity[:, 0].reshape(X.shape)
    V = velocity[:, 1].reshape(Y.shape)

    speed = np.sqrt(U**2 + V**2)

    return {
        "X": X,
        "Y": Y,
        "U": U,
        "V": V,
        "speed": speed,
        "alpha": alpha,
        "cl": result["cl"],
    }
