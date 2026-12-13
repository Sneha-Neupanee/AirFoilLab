
from airfoillab.aerodynamics.performance import analyze_performance


results = analyze_performance(
    designation="0012",
    alpha=5.0,
    reynolds=500000,
    n_points=160,
)

print("\nAIRFOILLAB PERFORMANCE ANALYSIS")
print("--------------------------------")

print(f"Airfoil: NACA {results['designation']}")
print(f"Angle of attack: {results['alpha']} degrees")
print(f"Reynolds number: {results['reynolds']:.0f}")

print("\nLift:")
print(f"AirfoilLab inviscid CL: {results['inviscid_cl']:.6f}")
print(f"XFOIL viscous CL:       {results['viscous_cl']:.6f}")

print("\nXFOIL aerodynamic coefficients:")
print(f"CD:  {results['cd']:.6f}")
print(f"CDp: {results['cdp']:.6f}")
print(f"CM:  {results['cm']:.6f}")
print(f"L/D: {results['ld']:.6f}")

print("\nBoundary-layer transition:")
print(f"Upper surface: {results['top_xtr']:.4f}")
print(f"Lower surface: {results['bot_xtr']:.4f}")
