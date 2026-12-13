
import subprocess
from pathlib import Path

xfoil_exe = Path(
    r"C:\Users\Sneha Neupane\Downloads\XFOIL6.99\xfoil.exe"
)

geometry_file = Path(
    r"C:\AirfoilLabData\naca0012_airfoillab.dat"
)

polar_file = Path(
    r"C:\AirfoilLabData\xfoil_polar.txt"
)

polar_file.parent.mkdir(parents=True, exist_ok=True)

commands = f"""LOAD {geometry_file}
PANE
OPER
VISC 500000
PACC
{polar_file}

ALFA 5
PACC

QUIT
"""

result = subprocess.run(
    [str(xfoil_exe)],
    input=commands,
    capture_output=True,
    text=True,
    timeout=60,
    cwd=str(xfoil_exe.parent),
)

print("XFOIL POLAR AUTOMATION TEST")
print("---------------------------")
print("Return code:", result.returncode)
print("\nXFOIL OUTPUT:")
print(result.stdout)

if result.stderr:
    print("\nERROR OUTPUT:")
    print(result.stderr)

if polar_file.exists():
    print("\nGENERATED POLAR FILE:")
    print(polar_file.read_text(errors="replace"))
else:
    print("\nPolar file was not generated.")
