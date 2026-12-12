
import numpy as np

from airfoillab.geometry.naca import generate_naca4


def build_panels(
    designation: str,
    n_points: int = 200,
    chord: float = 1.0,
) -> dict[str, np.ndarray]:
    """
    Convert NACA airfoil coordinates into an ordered panel geometry.

    Returns panel endpoints, midpoints, lengths, tangents and
    outward-facing normals.
    """

    airfoil = generate_naca4(
        designation=designation,
        n_points=n_points,
        chord=chord,
    )

    upper = airfoil["upper"]
    lower = airfoil["lower"]

    # Build one continuous contour:
    # upper surface: trailing edge -> leading edge
    # lower surface: leading edge -> trailing edge
    points = np.vstack((upper[::-1], lower[1:-1]))

    # Ensure the contour has counterclockwise orientation.
    x = points[:, 0]
    y = points[:, 1]

    signed_area = 0.5 * np.sum(
        x * np.roll(y, -1) - np.roll(x, -1) * y
    )

    if signed_area < 0:
        points = points[::-1]

    # Each point connects to the next point.
    # The final point connects back to the first.
    starts = points
    ends = np.roll(points, -1, axis=0)

    dx = ends[:, 0] - starts[:, 0]
    dy = ends[:, 1] - starts[:, 1]

    lengths = np.sqrt(dx**2 + dy**2)

    if np.any(lengths <= 1e-12):
        raise ValueError("Airfoil geometry contains zero-length panels.")

    midpoints = (starts + ends) / 2

    # Unit tangent vectors.
    tangents = np.column_stack((dx / lengths, dy / lengths))

    # For a counterclockwise contour, these normals point outward.
    normals = np.column_stack((dy / lengths, -dx / lengths))

    return {
        "points": points,
        "starts": starts,
        "ends": ends,
        "midpoints": midpoints,
        "lengths": lengths,
        "tangents": tangents,
        "normals": normals,
    }
