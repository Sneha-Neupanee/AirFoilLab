
from airfoillab.visualization.performance_plots import compare_airfoils

compare_airfoils(
    designations=["0012", "2412", "4412"],
    angles=list(range(-4, 13, 2)),
    reynolds=500000,
    n_points=160,
)
