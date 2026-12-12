from airfoillab.visualization.flow_plots import plot_velocity_field

for alpha in [0.0, 5.0, 10.0]:
    plot_velocity_field(
        designation="0012",
        alpha=alpha,
        n_points=160,
        grid_resolution=150,
        save_path=f"velocity_field_{alpha:.0f}.png",
    )