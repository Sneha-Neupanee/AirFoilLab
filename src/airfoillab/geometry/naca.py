
import numpy as np


def _generate_geometry(
    m: float,
    p: float,
    t: float,
    n_points: int,
    chord: float,
) -> dict:
    """Generate a four-digit NACA-style airfoil from continuous parameters."""

    if n_points < 2:
        raise ValueError("n_points must be at least 2.")

    if chord <= 0:
        raise ValueError("Chord length must be positive.")

    if not 0 <= m < 1:
        raise ValueError("Maximum camber must be between 0 and 1.")

    if not 0 < t < 1:
        raise ValueError("Thickness must be between 0 and 1.")

    if m > 0 and not 0 < p < 1:
        raise ValueError("Camber position must be between 0 and 1.")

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

    # Thickness distribution (closed trailing edge)
    yt = 5 * t * (
        0.2969 * np.sqrt(x)
        - 0.1260 * x
        - 0.3516 * x**2
        + 0.2843 * x**3
        - 0.1036 * x**4
    )

    theta = np.arctan(dyc_dx)

    xu = x - yt * np.sin(theta)
    yu = yc + yt * np.cos(theta)

    xl = x + yt * np.sin(theta)
    yl = yc - yt * np.cos(theta)

    upper = np.column_stack((xu, yu)) * chord
    lower = np.column_stack((xl, yl)) * chord
    camber = np.column_stack((x, yc)) * chord

    return {
        "x": x * chord,
        "camber": camber,
        "upper": upper,
        "lower": lower,
    }


def generate_naca4(
    designation: str,
    n_points: int = 100,
    chord: float = 1.0,
) -> dict:
    """
    Generate a standard four-digit NACA airfoil.

    Example: NACA 2412
    Maximum camber = 2%
    Camber position = 40%
    Thickness = 12%
    """

    if (
        len(designation) != 4
        or not designation.isdigit()
    ):
        raise ValueError(
            "Designation must contain exactly four digits."
        )

    m = int(designation[0]) / 100
    p = int(designation[1]) / 10
    t = int(designation[2:]) / 100

    if t <= 0:
        raise ValueError("Airfoil thickness must be positive.")

    if m > 0 and p == 0:
        raise ValueError(
            "A cambered airfoil must have a nonzero camber position."
        )

    return _generate_geometry(
        m=m,
        p=p,
        t=t,
        n_points=n_points,
        chord=chord,
    )


def generate_custom_airfoil(
    max_camber: float = 0.02,
    camber_position: float = 0.4,
    thickness: float = 0.12,
    n_points: int = 160,
    chord: float = 1.0,
) -> dict:
    """
    Generate a custom four-digit NACA-style airfoil.

    Parameters are fractions, not percentages.

    Example:
        max_camber=0.025 means 2.5%
        camber_position=0.35 means 35% chord
        thickness=0.13 means 13%
    """

    return _generate_geometry(
        m=max_camber,
        p=camber_position,
        t=thickness,
        n_points=n_points,
        chord=chord,
    )
