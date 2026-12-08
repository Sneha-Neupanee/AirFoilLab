
import numpy as np


def generate_naca4(
    designation: str,
    n_points: int = 100,
    chord: float = 1.0,
) -> dict:
    """
    Generate the geometry of a NACA 4-digit airfoil.

    Parameters
    ----------
    designation : str
        Four-digit NACA designation, e.g. "0012" or "2412".
    n_points : int
        Number of points along each airfoil surface.
    chord : float
        Airfoil chord length in meters (or another consistent unit).

    Returns
    -------
    dict
        x, camber, upper, and lower surface coordinates.
    """

    # Validate inputs
    if len(designation) != 4 or not designation.isdigit():
        raise ValueError("Designation must contain exactly four digits.")

    if n_points < 2:
        raise ValueError("n_points must be at least 2.")

    if chord <= 0:
        raise ValueError("Chord length must be positive.")

    # Extract NACA parameters
    m = int(designation[0]) / 100
    p = int(designation[1]) / 10
    t = int(designation[2:]) / 100

    if t <= 0:
        raise ValueError("Airfoil thickness must be positive.")

    if m > 0 and p == 0:
        raise ValueError("A cambered airfoil must have a nonzero camber position.")

    # Cosine spacing: more points near the leading and trailing edges
    beta = np.linspace(0, np.pi, n_points)
    x = (1 - np.cos(beta)) / 2

    # Mean camber line
    yc = np.zeros_like(x)
    dyc_dx = np.zeros_like(x)

    if m > 0:
        forward = x < p
        aft = ~forward

        yc[forward] = (
            m / p**2
            * (2 * p * x[forward] - x[forward]**2)
        )

        yc[aft] = (
            m / (1 - p)**2
            * ((1 - 2 * p) + 2 * p * x[aft] - x[aft]**2)
        )

        dyc_dx[forward] = (
            2 * m / p**2 * (p - x[forward])
        )

        dyc_dx[aft] = (
            2 * m / (1 - p)**2 * (p - x[aft])
        )

    # Thickness distribution
    yt = 5 * t * (
        0.2969 * np.sqrt(x)
        - 0.1260 * x
        - 0.3516 * x**2
        + 0.2843 * x**3
        - 0.1015 * x**4
    )

    # Local camber-line angle
    theta = np.arctan(dyc_dx)

    # Upper surface
    xu = x - yt * np.sin(theta)
    yu = yc + yt * np.cos(theta)

    # Lower surface
    xl = x + yt * np.sin(theta)
    yl = yc - yt * np.cos(theta)

    # Scale coordinates by chord length
    upper = np.column_stack((xu, yu)) * chord
    lower = np.column_stack((xl, yl)) * chord
    camber = np.column_stack((x, yc)) * chord

    return {
        "x": x * chord,
        "camber": camber,
        "upper": upper,
        "lower": lower,
    }
