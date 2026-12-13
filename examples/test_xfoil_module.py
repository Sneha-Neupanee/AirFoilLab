from airfoillab.aerodynamics.xfoil import run_xfoil


results = run_xfoil(
    geometry_file=r"C:\AirfoilLabData\naca0012_airfoillab.dat",
    alpha=5.0,
    reynolds=500000,
)

print("AirfoilLab XFOIL Analysis")
print("-------------------------")

for key, value in results.items():
    print(f"{key.upper():10s}: {value:.6f}")