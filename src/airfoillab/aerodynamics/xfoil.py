
import os
import subprocess
import tempfile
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

    executable = Path(xfoil_executable).resolve()
    geometry = Path(geometry_file).resolve()

    # Validate input files.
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

    # Use a temporary directory without spaces in its path.
    with tempfile.TemporaryDirectory(
        prefix="xfoil_",
        dir="C:/",
    ) as temp_dir:

        temp_path = Path(temp_dir)
        polar_file = temp_path / "polar.txt"

        # Convert paths to relative paths from XFOIL's directory.
        geometry_for_xfoil = Path(
            os.path.relpath(geometry, executable.parent)
        )

        polar_for_xfoil = Path(
            os.path.relpath(polar_file, executable.parent)
        )

        # Build the XFOIL command sequence.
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

        # Execute XFOIL.
        result = subprocess.run(
            [str(executable)],
            input=commands,
            capture_output=True,
            text=True,
            timeout=60,
            cwd=str(executable.parent),
        )

        # Check process execution.
        if result.returncode != 0:
            raise RuntimeError(
                f"XFOIL process failed.\n\n"
                f"Output:\n{result.stdout}\n\n"
                f"Errors:\n{result.stderr}"
            )

        # Check whether XFOIL generated the polar file.
        if not polar_file.exists():
            raise RuntimeError(
                "XFOIL did not generate a polar file.\n\n"
                f"XFOIL output:\n{result.stdout}\n\n"
                f"XFOIL errors:\n{result.stderr}"
            )

        # Read generated polar data.
        lines = polar_file.read_text(
            errors="replace"
        ).splitlines()

        # Locate the aerodynamic data header.
        header_index = None

        for i, line in enumerate(lines):
            columns = line.split()

            if columns[:5] == [
                "alpha",
                "CL",
                "CD",
                "CDp",
                "CM",
            ]:
                header_index = i
                break

        if header_index is None:
            raise RuntimeError(
                "Could not find aerodynamic data in XFOIL polar.\n\n"
                f"Polar contents:\n{chr(10).join(lines)}"
            )

        # Extract the first valid operating point.
        data = None

        for line in lines[header_index + 1:]:
            columns = line.split()

            if len(columns) >= 7:
                try:
                    data = [
                        float(value)
                        for value in columns[:7]
                    ]
                    break

                except ValueError:
                    continue

        if data is None:
            raise RuntimeError(
                "No valid aerodynamic operating point was found.\n\n"
                f"Polar contents:\n{chr(10).join(lines)}"
            )

        # Unpack aerodynamic coefficients.
        (
            alpha_result,
            cl,
            cd,
            cdp,
            cm,
            top_xtr,
            bot_xtr,
        ) = data

        if cd <= 0:
            raise RuntimeError(
                "XFOIL returned a non-positive drag coefficient."
            )

        # Calculate lift-to-drag ratio.
        ld = cl / cd

        return {
            "alpha": alpha_result,
            "cl": cl,
            "cd": cd,
            "cdp": cdp,
            "cm": cm,
            "top_xtr": top_xtr,
            "bot_xtr": bot_xtr,
            "ld": ld,
        }
