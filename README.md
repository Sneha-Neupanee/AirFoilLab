# AirfoilLab

AirfoilLab is a Python-based 2D airfoil analysis and optimization platform for
NACA 4-digit airfoils and custom NACA-style geometries. It combines:

- analytical NACA 4-digit coordinate generation,
- a Hess-Smith source/vortex panel method,
- XFOIL viscous aerodynamic analysis,
- aerodynamic polar and airfoil comparison plots,
- Powell-method geometry optimization,
- a Streamlit web interface for interactive analysis and report export.

## Features

### Geometry generation

- Generate symmetric or cambered NACA 4-digit airfoils from a four-character
  designation.
- Generate custom airfoils using maximum camber, camber position, and
  maximum-thickness parameters.
- Scale geometry to a specified chord length.
- Export coordinates in XFOIL `.dat` or CSV format.

Example: `2412` means 2% maximum camber, 40% camber position, and 12%
maximum thickness.

### Potential-flow analysis

- Solve 2D incompressible, inviscid flow with a Hess-Smith source/vortex
  panel method.
- Calculate source strengths, circulation strength, tangential velocities,
  pressure coefficients, and inviscid lift coefficient.
- Calculate and display potential-flow velocity fields and streamlines.

This solver is independent of Reynolds number and does not model boundary
layers, separation, wakes, or compressibility.

### Viscous analysis

- Run XFOIL for Reynolds-number-dependent lift, drag, moment, transition,
  and pressure-drag coefficients.
- Analyze one operating point or a complete angle-of-attack polar.
- Compare multiple NACA airfoils under the same operating conditions.

### Optimization

- Optimize maximum camber, camber-position, and thickness parameters.
- Maximize lift-to-drag ratio (`CL/CD`) with SciPy's Powell method.
- Compare the best candidate against the NACA 2412 baseline geometry.

### Interactive application

The Streamlit interface supports:

- NACA 4-digit and custom-airfoil configuration,
- geometry, flow-field, polar, and comparison plots,
- aerodynamic metric display,
- HTML analysis-report download,
- `.dat` and `.csv` coordinate export,
- geometry optimization.

## Requirements

- Windows is required by the current XFOIL integration.
- Python 3.14 or later, as specified in `pyproject.toml`.
- A local XFOIL executable.
- Internet access is not required after dependencies are installed.

Python dependencies declared by the project:

- NumPy
- SciPy
- Matplotlib
- Pandas
- Plotly

The web interface additionally requires Streamlit. It is imported by
`app.py` but is not currently listed in `pyproject.toml`, so install it
explicitly.

## Installation

From the repository root in PowerShell:

```powershell
py -3.14 -m venv .venv
& .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
python -m pip install streamlit
```

## Configure XFOIL

The default executable path is currently:

```text
C:\Users\Sneha Neupane\Downloads\XFOIL6.99\xfoil.exe
```

This path is hard-coded in
`src/airfoillab/aerodynamics/xfoil.py`:

```python
XFOIL_EXECUTABLE = Path(
    r"C:\Users\Sneha Neupane\Downloads\XFOIL6.99\xfoil.exe"
)
```

To use another installation, change this constant to the absolute path of
`xfoil.exe`, or pass `xfoil_executable=` explicitly when calling
`run_xfoil()` directly.

In the current high-level analysis functions, XFOIL is not selected through
an environment variable or UI setting. The application must point to a valid
local executable before viscous analysis or optimization can run.

## Run the Web Application

```powershell
streamlit run app.py
```

Open the local URL shown by Streamlit, typically
`http://localhost:8501`.

Typical workflow:

1. Select a NACA 4-digit or custom-airfoil configuration.
2. Set angle of attack, Reynolds number, chord, and geometry resolution.
3. Generate the geometry and optional potential-flow visualization.
4. Run aerodynamic analysis.
5. Generate a polar or compare multiple airfoils.
6. Optimize the geometry if needed.
7. Download the HTML report or coordinate files.

## Run the Library

### Generate an airfoil

```python
from airfoillab.geometry.naca import generate_naca4

geometry = generate_naca4("2412", n_points=160, chord=1.0)

upper = geometry["upper"]
lower = geometry["lower"]
camber = geometry["camber"]
```

### Solve inviscid potential flow

```python
from airfoillab.aerodynamics.panel_method import solve_panel_method

result = solve_panel_method(
    designation="2412",
    alpha=5.0,
    n_points=200,
    chord=1.0,
)

print(result["cl"])
print(result["cp"].min(), result["cp"].max())
```

### Run a viscous operating point

```python
from airfoillab.aerodynamics.performance import analyze_performance

result = analyze_performance(
    designation="2412",
    alpha=5.0,
    reynolds=500000,
    n_points=160,
)

print(result["viscous_cl"])
print(result["cd"])
print(result["ld"])
```

### Analyze an aerodynamic polar

```python
from airfoillab.aerodynamics.polar import analyze_polar

polar = analyze_polar(
    designation="0012",
    angles=[-4, -2, 0, 2, 4, 6, 8, 10, 12],
    reynolds=500000,
    n_points=160,
)
```

### Optimize an airfoil

```python
from airfoillab.optimization.optimizer import optimize_airfoil

result = optimize_airfoil(
    alpha=5.0,
    reynolds=500000,
    n_points=160,
    initial_guess=(0.02, 0.4, 0.12),
    max_evaluations=40,
)

print(result["max_camber"])
print(result["camber_position"])
print(result["thickness"])
print(result["best_ld"])
```

## Examples

The `examples/` directory contains scripts for geometry export, panel-method
validation, pressure distributions, velocity fields, polars, comparisons,
and optimization.

Examples that do not depend on XFOIL can be run directly:

```powershell
python examples\run_panel_method.py
python examples\validate_solver.py
python examples\test_velocity_field.py
python examples\test_convergence.py
python examples\export_airfoil.py
```

Examples that call `analyze_performance`, `analyze_polar`, or
`optimize_airfoil` require a valid XFOIL executable.

## Project Structure

```text
app.py                         Streamlit interactive application
examples/                      Runnable analysis and visualization examples
src/airfoillab/
  geometry/
    naca.py                    NACA 4-digit and custom geometry generation
  aerodynamics/
    panels.py                  Airfoil-to-panel geometry conversion
    panel_method.py            Hess-Smith potential-flow solver
    flow_field.py              Grid velocity-field calculation
    xfoil.py                   XFOIL process integration
    performance.py             Combined panel/XFOIL results
    polar.py                   Multi-angle aerodynamic analysis
  visualization/
    airfoil.py                 Geometry plots
    flow_plots.py              Velocity-field and streamline plots
    polar_plots.py             Lift, drag, and drag-polar plots
    performance_plots.py       Multi-airfoil performance plots
  optimization/
    optimizer.py               Powell-method L/D optimization
tests/
  test_naca.py                 NACA geometry unit tests
```

## Testing

Run the test suite from the repository root:

```powershell
pytest
```

The current tests cover NACA geometry shape, chord scaling, symmetry,
thickness, camber, and invalid parameter handling.

## Methodology and Result Interpretation

AirfoilLab uses two different aerodynamic models:

- **Panel method:** an inviscid, incompressible potential-flow model. It is
  useful for geometry behavior and lift trends, but it cannot predict drag
  or Reynolds-dependent boundary-layer effects.
- **XFOIL:** a viscous 2D integral-boundary-layer method. It provides the
  lift, drag, moment, transition, and polar values used for viscous
  comparisons and optimization.

For this reason, the panel-method lift coefficient and XFOIL lift coefficient
will not generally be identical.

Important limitations:

- Analysis is two-dimensional and does not model 3D wing effects.
- XFOIL is intended for attached or moderately separated low-Reynolds/low-speed
  flows; its predictions are not guaranteed near stall or for strongly
  separated flow.
- The optimization is limited to one operating point and three bounded
  geometry parameters.
- The custom-airfoil implementation is NACA-style and is not a general
  CAD/shape-optimization representation.
- Maximum evaluations may stop optimization before a formal convergence
  result is achieved.
- Potential-flow and XFOIL results should be validated against higher-fidelity
  CFD or experimental data before engineering use.

## Troubleshooting

### XFOIL executable not found

Confirm that `XFOIL_EXECUTABLE` points to a real `xfoil.exe` file. Direct
calls can also pass a custom executable path with `xfoil_executable=`.

### XFOIL did not generate a polar file

Verify that XFOIL can read and write the temporary paths, and try a less
extreme angle or Reynolds number. XFOIL can fail for operating points outside
its stable convergence range.

### Streamlit is missing

Install it into the active environment:

```powershell
python -m pip install streamlit
```

### Python 3.14 is unavailable

The package metadata declares Python 3.14 as the minimum. A compatible
Python 3.14 installation is required unless the requirement is changed in
`pyproject.toml` and dependencies are verified under another interpreter.
