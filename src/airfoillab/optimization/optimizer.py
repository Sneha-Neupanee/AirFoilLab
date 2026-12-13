
from scipy.optimize import minimize

from airfoillab.aerodynamics.performance import analyze_custom_airfoil


def optimize_airfoil(
    alpha: float = 5.0,
    reynolds: float = 500000,
    n_points: int = 160,
    initial_guess: tuple[float, float, float] = (0.02, 0.4, 0.12),
    max_evaluations: int = 40,
) -> dict:
    """
    Optimize airfoil geometry to maximize lift-to-drag ratio.

    Design variables:
        max_camber
        camber_position
        thickness

    Parameters are represented as fractions:
        0.02 = 2% camber
        0.40 = 40% chord
        0.12 = 12% thickness
    """

    # Design-variable bounds.
    bounds = [
        (0.0, 0.06),   # Maximum camber: 0–6%
        (0.2, 0.6),    # Camber position: 20–60%
        (0.06, 0.18),  # Thickness: 6–18%
    ]

    evaluation_count = 0

    def objective(parameters):
        nonlocal evaluation_count

        evaluation_count += 1

        max_camber, camber_position, thickness = parameters

        print(
            f"Evaluation {evaluation_count}/{max_evaluations}: "
            f"camber={max_camber:.4f}, "
            f"position={camber_position:.3f}, "
            f"thickness={thickness:.4f}"
        )

        try:
            result = analyze_custom_airfoil(
                max_camber=max_camber,
                camber_position=camber_position,
                thickness=thickness,
                alpha=alpha,
                reynolds=reynolds,
                n_points=n_points,
            )

            if result["cl"] <= 0 or result["cd"] <= 0:
                return 1e6

            # Minimize negative L/D to maximize L/D.
            return -result["ld"]

        except (RuntimeError, TimeoutError, ValueError) as error:
            print(f"Candidate rejected: {error}")
            return 1e6

    result = minimize(
        objective,
        x0=initial_guess,
        method="Powell",
        bounds=bounds,
        options={
            "maxfev": max_evaluations,
            "xtol": 0.002,
            "ftol": 0.01,
            "disp": True,
        },
    )

    if not result.success and evaluation_count >= max_evaluations:
        print("Optimization stopped after reaching the evaluation limit.")

    if result.fun >= 1e6:
        raise RuntimeError(
            "Optimization failed: no valid aerodynamic candidate found."
        )

    max_camber, camber_position, thickness = result.x

    # Evaluate the best geometry once more for complete results.
    best_result = analyze_custom_airfoil(
        max_camber=max_camber,
        camber_position=camber_position,
        thickness=thickness,
        alpha=alpha,
        reynolds=reynolds,
        n_points=n_points,
    )

    return {
        "optimization_success": result.success,
        "evaluations": evaluation_count,
        "max_camber": float(max_camber),
        "camber_position": float(camber_position),
        "thickness": float(thickness),
        "best_result": best_result,
        "best_ld": float(best_result["ld"]),
    }
