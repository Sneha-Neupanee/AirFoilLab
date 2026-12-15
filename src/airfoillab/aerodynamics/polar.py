
from airfoillab.aerodynamics.performance import analyze_performance


def analyze_polar(
    designation: str = "0012",
    angles: list[float] | None = None,
    reynolds: float = 500000,
    n_points: int = 160,
    chord: float = 1.0,
    v_inf: float = 1.0,
) -> list[dict[str, float | str]]:
    """Calculate aerodynamic performance across multiple angles of attack."""

    if angles is None:
        angles = list(range(-4, 13, 2))

    if not angles:
        raise ValueError("At least one angle of attack is required.")

    results = []

    for alpha in angles:
        print(f"Analyzing angle of attack: {alpha}°")

        try:
            result = analyze_performance(
                designation=designation,
                alpha=alpha,
                reynolds=reynolds,
                n_points=n_points,
                chord=chord,
                v_inf=v_inf,
            )
            results.append(result)

        except (RuntimeError, TimeoutError) as error:
            print(f"XFOIL failed at {alpha}°: {error}")

    if not results:
        raise RuntimeError("No valid polar points were calculated.")

    return results
