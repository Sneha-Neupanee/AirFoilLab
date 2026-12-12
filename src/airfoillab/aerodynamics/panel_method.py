
import numpy as np

from airfoillab.aerodynamics.panels import build_panels


def solve_panel_method(
    designation: str,
    alpha: float = 5.0,
    n_points: int = 200,
    chord: float = 1.0,
    v_inf: float = 1.0,
) -> dict[str, np.ndarray | float]:
    """
    Solve 2D incompressible, inviscid potential flow around
    an airfoil using a Hess-Smith source/vortex panel method.

    Parameters
    ----------
    designation : str
        Four-digit NACA airfoil designation.
    alpha : float
        Freestream angle of attack in degrees.
    n_points : int
        Number of coordinate points per surface.
    chord : float
        Airfoil chord length.
    v_inf : float
        Freestream velocity magnitude.

    Returns
    -------
    Dictionary containing panel geometry, source strengths,
    tangential velocities, pressure coefficients and lift coefficient.
    """

    if v_inf <= 0:
        raise ValueError("Freestream velocity must be positive.")

    if chord <= 0:
        raise ValueError("Chord must be positive.")

    panels = build_panels(
        designation=designation,
        n_points=n_points,
        chord=chord,
    )

    starts = panels["starts"]
    lengths = panels["lengths"]
    midpoints = panels["midpoints"]
    tangents = panels["tangents"]
    normals = panels["normals"]

    n = len(lengths)

    alpha_rad = np.radians(alpha)

    freestream = v_inf * np.array([
        np.cos(alpha_rad),
        np.sin(alpha_rad),
    ])

    # Gauss-Legendre integration points for panel influence.
    gauss_nodes, gauss_weights = np.polynomial.legendre.leggauss(16)

    # Source and vortex influence matrices.
    source_velocity = np.zeros((n, n, 2))
    vortex_velocity = np.zeros((n, n, 2))

    for i in range(n):
        control_point = midpoints[i]

        for j in range(n):

            if i == j:
                # Self-influence of a source panel.
                source_velocity[i, j] = 0.5 * normals[i]

            else:
                panel_start = starts[j]
                panel_tangent = tangents[j]
                panel_length = lengths[j]

                # Map integration points onto the panel.
                s = 0.5 * panel_length * (gauss_nodes + 1)
                weights = 0.5 * panel_length * gauss_weights

                panel_points = (
                    panel_start[None, :]
                    + s[:, None] * panel_tangent[None, :]
                )

                r = control_point[None, :] - panel_points

                r_squared = np.sum(r**2, axis=1)

                if np.any(r_squared < 1e-24):
                    raise ValueError(
                        "Unexpected singularity in panel influence calculation."
                    )

                # Velocity induced by a unit-strength source panel.
                source_velocity[i, j] = np.sum(
                    weights[:, None] * r / r_squared[:, None],
                    axis=0,
                ) / (2.0 * np.pi)

            # A vortex influence is a 90-degree rotation
            # of the corresponding source influence.
            sx, sy = source_velocity[i, j]

            vortex_velocity[i, j] = np.array([
                -sy,
                sx,
            ])

    # Build the Hess-Smith linear system.
    #
    # Unknowns:
    #   sigma_1 ... sigma_n : source strengths
    #   gamma               : uniform vortex-sheet strength
    #
    # Equations:
    #   n no-penetration conditions
    #   1 Kutta condition

    matrix = np.zeros((n + 1, n + 1))
    rhs = np.zeros(n + 1)

    # No-penetration boundary condition.
    for i in range(n):
        for j in range(n):
            matrix[i, j] = np.dot(
                source_velocity[i, j],
                normals[i],
            )

        matrix[i, n] = np.sum(
            vortex_velocity[i] @ normals[i]
        )

        rhs[i] = -np.dot(freestream, normals[i])

    # Kutta condition at the trailing edge:
    # upper and lower tangential velocities sum to zero.
    upper_te = 0
    lower_te = n - 1

    for j in range(n):
        matrix[n, j] = (
            np.dot(source_velocity[upper_te, j], tangents[upper_te])
            + np.dot(source_velocity[lower_te, j], tangents[lower_te])
        )

    matrix[n, n] = (
        np.sum(vortex_velocity[upper_te] @ tangents[upper_te])
        + np.sum(vortex_velocity[lower_te] @ tangents[lower_te])
    )

    rhs[n] = -(
        np.dot(freestream, tangents[upper_te])
        + np.dot(freestream, tangents[lower_te])
    )

    # Solve for source strengths and circulation strength.
    solution = np.linalg.solve(matrix, rhs)

    source_strengths = solution[:n]
    gamma = solution[n]

    # Calculate tangential velocity on each panel.
    tangential_velocity = np.zeros(n)

    for i in range(n):
        induced_source = np.sum(
            source_strengths[:, None] * source_velocity[i],
            axis=0,
        )

        induced_vortex = gamma * np.sum(
            vortex_velocity[i],
            axis=0,
        )

        total_velocity = (
            freestream + induced_source + induced_vortex
        )

        tangential_velocity[i] = np.dot(
            total_velocity,
            tangents[i],
        )

    # Bernoulli equation:
    # Cp = 1 - (V / V_inf)^2
    cp = 1.0 - (tangential_velocity / v_inf) ** 2

    # Pressure-force lift coefficient.
    cl = -np.sum(
        cp * normals[:, 1] * lengths
    ) / chord

    return {
    "panels": panels,
    "source_strengths": source_strengths,
    "gamma": float(gamma),
    "source_velocity": source_velocity,
    "vortex_velocity": vortex_velocity,
    "freestream": freestream,
    "tangential_velocity": tangential_velocity,
    "cp": cp,
    "cl": float(cl),
    "alpha": float(alpha),
    "v_inf": float(v_inf),
}
