from airfoillab.visualization.performance_plots import (
    plot_aerodynamic_polar,
)

plot_aerodynamic_polar(
    designation="0012",
    angles=[-4, -2, 0, 2, 4, 6, 8, 10, 12],
    reynolds=500000,
    n_points=160,
)