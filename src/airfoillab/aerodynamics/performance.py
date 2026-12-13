
import tempfile
from pathlib import Path

import numpy as np

from airfoillab.aerodynamics.panel_method import solve_panel_method
from airfoillab.aerodynamics.xfoil import run_xfoil
from airfoillab.geometry.naca import generate_naca4


def analyze_performance(
    designation: str = "0012",
    alpha: float = 5.0,
    reynolds: float = 500000,
    n_points: int = 160,
    chord: float = 1.0,
    v_inf: float = 1.0,
) -> dict[str, float | str]:
    """
    Analyze an airfoil using the AirfoilLab panel solver and XFOIL.

    The panel solver provides inviscid lift.
    XFOIL provides viscous aerodynamic coefficients.
    """

    if chord <= 0:
        raise ValueError("Chord must be positive.")

    if v_inf <= 0:
        raise ValueError("Freestream velocity must be positive.")

    if reynolds <= 0:
        raise ValueError("Reynolds number must be positive.")

    # 1. Calculate inviscid lift using AirfoilLab.
    panel_result = solve_panel_method(
        designation=designation,
        alpha=alpha,
        n_points=n_points,
        chord=chord,
        v_inf=v_inf,
    )

    # 2. Generate the same airfoil geometry for XFOIL.
    geometry = generate_naca4(
        designation=designation,
        n_points=n_points,
        chord=chord,
    )

    coordinates = np.vstack((
        geometry["upper"][::-1],
        geometry["lower"][1:],
    ))

    # 3. Export geometry temporarily and run XFOIL.
    with tempfile.TemporaryDirectory() as temp_dir:
        geometry_file = Path(temp_dir) / "airfoil.dat"

        with geometry_file.open("w", encoding="ascii") as file:
            file.write(f"NACA {designation} - AirfoilLab\n")
            np.savetxt(file, coordinates, fmt="%.10f")

        xfoil_result = run_xfoil(
            geometry_file=geometry_file,
            alpha=alpha,
            reynolds=reynolds,
        )

    # 4. Combine the results.
    return {
        "designation": designation,
        "alpha": float(alpha),
        "reynolds": float(reynolds),
        "inviscid_cl": float(panel_result["cl"]),
        "viscous_cl": xfoil_result["cl"],
        "cd": xfoil_result["cd"],
        "cdp": xfoil_result["cdp"],
        "cm": xfoil_result["cm"],
        "top_xtr": xfoil_result["top_xtr"],
        "bot_xtr": xfoil_result["bot_xtr"],
        "ld": xfoil_result["ld"],
    }

def analyze_polar(
    designation: str = "0012",
    angles: list[float] | None = None,
    reynolds: float = 500000,
    n_points: int = 160,
    chord: float = 1.0,
    v_inf: float = 1.0,
) -> list[dict[str, float | str]]:

    if angles is None:
        angles = list(range(-4, 13, 2))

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

def analyze_custom_airfoil(
    max_camber: float = 0.02,
    camber_position: float = 0.4,
    thickness: float = 0.12,
    alpha: float = 5.0,
    reynolds: float = 500000,
    n_points: int = 160,
    chord: float = 1.0,
) -> dict[str, float]:

    from airfoillab.geometry.naca import generate_custom_airfoil

    if chord <= 0:
        raise ValueError("Chord must be positive.")

    if reynolds <= 0:
        raise ValueError("Reynolds number must be positive.")

    # Generate custom geometry.
    geometry = generate_custom_airfoil(
        max_camber=max_camber,
        camber_position=camber_position,
        thickness=thickness,
        n_points=n_points,
        chord=chord,
    )

    # Arrange coordinates for XFOIL.
    coordinates = np.vstack((
        geometry["upper"][::-1],
        geometry["lower"][1:],
    ))

    # Export geometry and evaluate using XFOIL.
    with tempfile.TemporaryDirectory() as temp_dir:
        geometry_file = Path(temp_dir) / "custom_airfoil.dat"

        with geometry_file.open("w", encoding="ascii") as file:
            file.write("AirfoilLab Custom Airfoil\n")
            np.savetxt(file, coordinates, fmt="%.10f")

        xfoil_result = run_xfoil(
            geometry_file=geometry_file,
            alpha=alpha,
            reynolds=reynolds,
        )

    return {
        "max_camber": max_camber,
        "camber_position": camber_position,
        "thickness": thickness,
        "alpha": xfoil_result["alpha"],
        "reynolds": reynolds,
        "cl": xfoil_result["cl"],
        "cd": xfoil_result["cd"],
        "cm": xfoil_result["cm"],
        "ld": xfoil_result["ld"],
        "top_xtr": xfoil_result["top_xtr"],
        "bot_xtr": xfoil_result["bot_xtr"],
    }
