
import subprocess
import tempfile
import os
from pathlib import Path


XFOIL_EXECUTABLE = Path(
    r"C:\Users\Sneha Neupane\Downloads\XFOIL6.99\xfoil.exe"
)


def run_xfoil(
    geometry_file: str | Path,
    alpha: float = 5.0,
    reynolds: float = 500000,
    xfoil_executable: str | Path = XFOIL_EXECUTABLE,
) -> dict[str, float]:
    """
    Run XFOIL viscous analysis for an airfoil.

    Returns:
        alpha, cl, cd, cdp, cm, top_xtr, bot_xtr, ld
    """

    executable = Path(xfoil_executable)
    geometry = Path(geometry_file)

    if not executable.is_file():
        raise FileNotFoundError(
            f"XFOIL executable not found: {executable}"
        )

    if not geometry.is_file():
        raise FileNotFoundError(
            f"Airfoil geometry file not found: {geometry}"
        )

    if reynolds <= 0:
        raise ValueError("Reynolds number must be positive.")

    with tempfile.TemporaryDirectory(
        prefix="xfoil_",
        dir="C:/"
    ) as temp_dir:
        polar_file = Path(temp_dir) / "polar.txt"

        geometry_for_xfoil = Path(
            os.path.relpath(geometry, executable.parent)
        )

        polar_for_xfoil = Path(
            os.path.relpath(polar_file, executable.parent)
        )

        commands = f"""LOAD {geometry_for_xfoil.as_posix()}
PANE
OPER
VISC {reynolds}
PACC
{polar_for_xfoil.as_posix()}

ALFA {alpha}
PACC

QUIT
"""

        result = subprocess.run(
            [str(executable)],
            input=commands,
            capture_output=True,
            text=True,
            timeout=60,
            cwd=str(executable.parent),
        )

        if result.returncode != 0:
            raise RuntimeError(
                f"XFOIL failed:\n{result.stdout}\n{result.stderr}"
            )

        if not polar_file.exists():
            raise RuntimeError(
                "XFOIL did not generate a polar file.\n\n"
                f"XFOIL output:\n{result.stdout}\n\n"
                f"XFOIL errors:\n{result.stderr}"
            )

        lines = polar_file.read_text(
            errors="replace"
        ).splitlines()

        header_index = None

        for i, line in enumerate(lines):
            columns = line.split()

            if columns[:5] == [
                "alpha", "CL", "CD", "CDp", "CM"
            ]:
                header_index = i
                break

        if header_index is None:
            raise RuntimeError(
                "Could not find aerodynamic data in XFOIL polar."
            )

        data = None

        for line in lines[header_index + 1:]:
            columns = line.split()

            if len(columns) >= 7:
                try:
                    data = [float(value) for value in columns[:7]]
                    break
                except ValueError:
                    continue

        if data is None:
            raise RuntimeError(
                "No valid aerodynamic operating point was found."
            )

        alpha_result, cl, cd, cdp, cm, top_xtr, bot_xtr = data

        if cd <= 0:
            raise RuntimeError(
                "XFOIL returned a non-positive drag coefficient."
            )

        return {
            "alpha": alpha_result,
            "cl": cl,
            "cd": cd,
            "cdp": cdp,
            "cm": cm,
            "top_xtr": top_xtr,
            "bot_xtr": bot_xtr,
            "ld": cl / cd,
        }
