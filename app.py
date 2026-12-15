import html

import numpy as np
import streamlit as st
import matplotlib.pyplot as plt
from airfoillab.optimization.optimizer import optimize_airfoil
from airfoillab.visualization.flow_plots import plot_velocity_field
from airfoillab.aerodynamics.polar import analyze_polar
from airfoillab.visualization.polar_plots import plot_aerodynamic_polar
from airfoillab.visualization.performance_plots import compare_airfoils

from airfoillab.geometry.naca import (
    generate_naca4,
    generate_custom_airfoil,
)
from airfoillab.aerodynamics.performance import (
    analyze_performance,
    analyze_custom_airfoil,
)


st.set_page_config(
    page_title="AirfoilLab",
    page_icon="✈️",
    layout="wide",
)

st.title("✈️ AirfoilLab")
st.subheader("2D Airfoil Analysis and Optimization Platform")

st.markdown(
    """
    Generate airfoil geometries, analyze aerodynamic performance,
    and explore how airfoil design affects lift, drag, and efficiency.
    """
)

st.divider()

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("Analysis Settings")

airfoil_type = st.sidebar.radio(
    "Airfoil Type",
    ["NACA 4-Digit", "Custom Airfoil"],
)

alpha = st.sidebar.slider(
    "Angle of Attack (°)",
    min_value=-5.0,
    max_value=15.0,
    value=5.0,
    step=0.5,
)

reynolds = st.sidebar.number_input(
    "Reynolds Number",
    min_value=10000,
    max_value=10000000,
    value=500000,
    step=50000,
)

chord = st.sidebar.number_input(
    "Chord Length (m)",
    min_value=0.1,
    max_value=10.0,
    value=1.0,
    step=0.1,
)

n_points = st.sidebar.select_slider(
    "Geometry Resolution",
    options=[40, 80, 120, 160, 200, 240],
    value=160,
)

# --------------------------------------------------
# AIRFOIL PARAMETERS
# --------------------------------------------------

st.header("Airfoil Configuration")

if airfoil_type == "NACA 4-Digit":

    designation = st.text_input(
        "NACA Designation",
        value="2412",
        max_chars=4,
    )

    valid_designation = (
        len(designation) == 4 and designation.isdigit()
    )

    geometry = None

    if valid_designation:
        try:
            geometry = generate_naca4(
                designation,
                n_points=n_points,
                chord=chord,
            )
        except ValueError as error:
            st.error(str(error))

else:

    col1, col2, col3 = st.columns(3)

    with col1:
        max_camber = st.number_input(
            "Maximum Camber",
            min_value=0.0,
            max_value=0.06,
            value=0.02,
            step=0.005,
            format="%.3f",
        )

    with col2:
        camber_position = st.number_input(
            "Camber Position",
            min_value=0.1,
            max_value=0.9,
            value=0.4,
            step=0.05,
            format="%.2f",
        )

    with col3:
        thickness = st.number_input(
            "Maximum Thickness",
            min_value=0.01,
            max_value=0.25,
            value=0.12,
            step=0.01,
            format="%.3f",
        )

    geometry = None

    try:
        geometry = generate_custom_airfoil(
            max_camber=max_camber,
            camber_position=camber_position,
            thickness=thickness,
            n_points=n_points,
            chord=chord,
        )
    except ValueError as error:
        st.error(str(error))


# --------------------------------------------------
# GEOMETRY VISUALIZATION
# --------------------------------------------------

st.divider()
st.header("Airfoil Geometry")

if geometry is not None:

    fig, ax = plt.subplots(figsize=(12, 4))

    ax.plot(
        geometry["upper"][:, 0],
        geometry["upper"][:, 1],
        label="Upper Surface",
        linewidth=2,
    )

    ax.plot(
        geometry["lower"][:, 0],
        geometry["lower"][:, 1],
        label="Lower Surface",
        linewidth=2,
    )

    ax.set_title("Airfoil Profile")
    ax.set_xlabel("Chord Position (m)")
    ax.set_ylabel("Vertical Position (m)")
    ax.set_aspect("equal", adjustable="datalim")
    ax.grid(True)
    ax.legend()

    st.pyplot(fig)
    plt.close(fig)

# --------------------------------------------------
# FLOW FIELD VISUALIZATION
# --------------------------------------------------

st.divider()
st.header("Flow Field Visualization")

if airfoil_type == "NACA 4-Digit" and geometry is not None:

    st.write(
        "Visualize airflow velocity magnitude and streamlines "
        "around the selected airfoil."
    )

    if st.button("Generate Flow Visualization"):

        try:
            with st.spinner("Calculating flow field..."):

                fig, ax = plot_velocity_field(
                    designation=designation,
                    alpha=alpha,
                    n_points=n_points,
                    grid_resolution=150,
                    chord=chord,
                )

                st.pyplot(fig)
                plt.close(fig)

            st.caption(
                "Potential-flow (inviscid) result from AirfoilLab's "
                "panel solver. It does not model the boundary layer, "
                "wake, or flow separation, and it is not a CFD "
                "simulation. It also does not depend on Reynolds number."
            )

        except (RuntimeError, ValueError) as error:
            st.error(f"Flow visualization failed: {error}")

else:
    st.info(
        "Flow visualization currently supports NACA 4-digit "
        "airfoils. Custom-airfoil flow visualization can be "
        "integrated separately."
    )

# --------------------------------------------------
# AERODYNAMIC ANALYSIS
# --------------------------------------------------

st.divider()
st.header("Aerodynamic Performance")

if st.button(
    "Run Aerodynamic Analysis",
    type="primary",
    disabled=geometry is None,
):

    try:
        with st.spinner(
            "Running aerodynamic analysis with AirfoilLab and XFOIL..."
        ):

            if airfoil_type == "NACA 4-Digit":

                result = analyze_performance(
                    designation=designation,
                    alpha=alpha,
                    reynolds=reynolds,
                    n_points=n_points,
                    chord=chord,
                )

                cl = result["viscous_cl"]

            else:

                result = analyze_custom_airfoil(
                    max_camber=max_camber,
                    camber_position=camber_position,
                    thickness=thickness,
                    alpha=alpha,
                    reynolds=reynolds,
                    n_points=n_points,
                    chord=chord,
                )

                cl = result["cl"]

            st.session_state["analysis_result"] = result
            st.session_state["analysis_cl"] = cl
            st.session_state["analysis_settings"] = {
                "airfoil_type": airfoil_type,
                "designation": designation if airfoil_type == "NACA 4-Digit" else "Custom Airfoil",
                "alpha": alpha,
                "reynolds": reynolds,
                "chord": chord,
            }

        st.success("Aerodynamic analysis completed.")

        # Performance metrics
        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Lift Coefficient (CL)",
            f"{cl:.5f}",
        )

        col2.metric(
            "Drag Coefficient (CD)",
            f"{result['cd']:.5f}",
        )

        col3.metric(
            "Lift-to-Drag Ratio",
            f"{result['ld']:.2f}",
        )

        col4.metric(
            "Moment Coefficient (CM)",
            f"{result['cm']:.5f}",
        )

        # Additional aerodynamic data
        st.subheader("Detailed Results")

        details = {
            "Angle of Attack": f"{result['alpha']}°",
            "Reynolds Number": f"{reynolds:,}",
            "Lift Coefficient": cl,
            "Drag Coefficient": result["cd"],
            "Pressure Drag Coefficient": result.get("cdp", "Not available"),
            "Moment Coefficient": result["cm"],
            "Upper Surface Transition": result["top_xtr"],
            "Lower Surface Transition": result["bot_xtr"],
            "Lift-to-Drag Ratio": result["ld"],
        }

        st.table(details)

        if airfoil_type == "NACA 4-Digit":
            st.caption(
                f"AirfoilLab inviscid panel-method CL: "
                f"{result['inviscid_cl']:.5f}"
            )

        st.info(
            "XFOIL provides viscous aerodynamic predictions. "
            "AirfoilLab's panel solver provides inviscid lift "
            "predictions; these are different aerodynamic models."
        )

    except (RuntimeError, TimeoutError, ValueError) as error:
        st.error(f"Analysis could not be completed: {error}")

# --------------------------------------------------
# AERODYNAMIC ANALYSIS REPORT
# --------------------------------------------------

st.divider()
st.header("Aerodynamic Analysis Report")

if "analysis_result" in st.session_state:

    result = st.session_state["analysis_result"]
    settings = st.session_state["analysis_settings"]
    cl = st.session_state["analysis_cl"]

    report_data = {
        "Airfoil": settings["designation"],
        "Airfoil Type": settings["airfoil_type"],
        "Angle of Attack": f"{settings['alpha']}°",
        "Reynolds Number": f"{settings['reynolds']:,}",
        "Chord Length": f"{settings['chord']} m",
        "Lift Coefficient (CL)": cl,
        "Drag Coefficient (CD)": result["cd"],
        "Pressure Drag Coefficient": result.get("cdp", "Not available"),
        "Moment Coefficient (CM)": result["cm"],
        "Lift-to-Drag Ratio": result["ld"],
        "Upper Surface Transition": result["top_xtr"],
        "Lower Surface Transition": result["bot_xtr"],
    }

    if "inviscid_cl" in result:
        report_data["AirfoilLab Inviscid CL"] = result["inviscid_cl"]

    table_rows = ""

    for label, value in report_data.items():
        table_rows += (
            f"<tr><td>{html.escape(str(label))}</td>"
            f"<td>{html.escape(str(value))}</td></tr>"
        )

    report_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>AirfoilLab Analysis Report</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                max-width: 900px;
                margin: 40px auto;
                padding: 20px;
                color: #222;
            }}
            h1 {{ color: #1769aa; }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 25px;
            }}
            th, td {{
                border: 1px solid #ddd;
                padding: 12px;
                text-align: left;
            }}
            th {{ background-color: #1769aa; color: white; }}
            tr:nth-child(even) {{ background-color: #f2f2f2; }}
            .note {{
                margin-top: 30px;
                padding: 15px;
                background: #f2f2f2;
            }}
        </style>
    </head>
    <body>
        <h1>AirfoilLab</h1>
        <h2>Aerodynamic Analysis Report</h2>
        <p>2D Airfoil Analysis and Optimization Platform</p>

        <h3>Analysis Results</h3>

        <table>
            <tr>
                <th>Parameter</th>
                <th>Value</th>
            </tr>
            {table_rows}
        </table>

        <div class="note">
            <strong>Methodology:</strong>
            XFOIL provides viscous aerodynamic predictions.
            AirfoilLab's panel solver provides inviscid lift predictions.
            These represent different aerodynamic models.
        </div>

        <p>Generated by AirfoilLab.</p>
    </body>
    </html>
    """

    st.download_button(
        "Download HTML Analysis Report",
        data=report_html,
        file_name="AirfoilLab_Analysis_Report.html",
        mime="text/html",
        type="primary",
    )

else:
    st.info(
        "Run an aerodynamic analysis first to generate a report."
    )

# ============================================================
# AERODYNAMIC POLAR ANALYSIS
# ============================================================

st.divider()
st.header("Aerodynamic Polar Analysis")

st.write(
    "Analyze aerodynamic performance across multiple "
    "angles of attack."
)

polar_min = st.number_input(
    "Minimum angle of attack (°)",
    min_value=-15.0,
    max_value=10.0,
    value=-4.0,
    step=1.0,
    key="polar_min",
)

polar_max = st.number_input(
    "Maximum angle of attack (°)",
    min_value=-5.0,
    max_value=25.0,
    value=12.0,
    step=1.0,
    key="polar_max",
)

polar_step = st.number_input(
    "Angle increment (°)",
    min_value=0.5,
    max_value=5.0,
    value=2.0,
    step=0.5,
    key="polar_step",
)

if st.button("Generate Aerodynamic Polar"):

    if polar_min >= polar_max:
        st.error("Maximum angle must exceed minimum angle.")

    elif airfoil_type != "NACA 4-Digit":
        st.warning(
            "Polar analysis currently supports NACA 4-digit "
            "airfoils only."
        )

    elif not valid_designation:
        st.error("Enter a valid four-digit NACA designation.")

    else:
        angles = np.arange(
            polar_min,
            polar_max + polar_step / 2,
            polar_step,
        ).tolist()

        try:
            with st.spinner("Calculating aerodynamic polar..."):

                polar_results = analyze_polar(
                    designation=designation,
                    angles=angles,
                    reynolds=reynolds,
                    n_points=n_points,
                    chord=chord,
                )

            st.session_state["polar_results"] = polar_results

        except (RuntimeError, TimeoutError, ValueError) as error:
            st.error(f"Polar analysis failed: {error}")

if "polar_results" in st.session_state:

    polar_results = st.session_state["polar_results"]

    st.subheader("Aerodynamic Polar Curves")

    polar_fig = plot_aerodynamic_polar(polar_results)

    st.pyplot(polar_fig)
    plt.close(polar_fig)

    st.subheader("Polar Data")
    st.dataframe(polar_results, use_container_width=True)

# ============================================================
# MULTI-AIRFOIL COMPARISON
# ============================================================

st.divider()
st.header("Multi-Airfoil Comparison")

st.write(
    "Compare aerodynamic performance of multiple NACA "
    "airfoils under the same operating conditions."
)

comparison_designations = st.multiselect(
    "Select airfoils",
    options=["0009", "0012", "0015", "0018", "2412", "4412", "4415", "6412"],
    default=["0012", "2412", "4412"],
)

if st.button("Compare Airfoils"):

    if len(comparison_designations) < 2:
        st.warning("Select at least two airfoils.")

    else:
        try:
            with st.spinner("Comparing airfoils using XFOIL..."):

                comparison_fig, comparison_axes = compare_airfoils(
                    designations=comparison_designations,
                    angles=list(range(-4, 13, 2)),
                    reynolds=reynolds,
                    n_points=n_points,
                    chord=chord,
                )

            plt.close(comparison_fig)

            st.session_state["comparison_fig"] = comparison_fig
            st.session_state["comparison_settings"] = {
                "designations": list(comparison_designations),
                "reynolds": reynolds,
            }

        except (RuntimeError, TimeoutError, ValueError) as error:
            st.error(f"Airfoil comparison failed: {error}")

if "comparison_fig" in st.session_state:

    st.pyplot(st.session_state["comparison_fig"])

    comparison_settings = st.session_state["comparison_settings"]

    st.caption(
        f"Airfoils: {', '.join(comparison_settings['designations'])} | "
        f"Reynolds number: {comparison_settings['reynolds']:,}"
    )

# --------------------------------------------------
# AIRFOIL OPTIMIZATION
# --------------------------------------------------

st.divider()
st.header("Airfoil Optimization")

st.write(
    "Optimize airfoil geometry to maximize its lift-to-drag "
    "ratio at a selected operating condition."
)

st.markdown(
    """
    **Optimization objective:** Maximize L/D using XFOIL's
    viscous aerodynamic predictions.
    
    The optimizer adjusts maximum camber, camber position,
    and maximum thickness.
    """
)

opt_alpha = st.number_input(
    "Optimization Angle of Attack (°)",
    min_value=-5.0,
    max_value=15.0,
    value=5.0,
    step=0.5,
    key="opt_alpha",
)

if st.button("Optimize Airfoil", type="primary"):

    try:
        with st.spinner(
            "Optimizing airfoil geometry. XFOIL evaluations may take some time..."
        ):

            optimization = optimize_airfoil(
                alpha=opt_alpha,
                reynolds=reynolds,
                n_points=n_points,
                initial_guess=(0.02, 0.4, 0.12),
                max_evaluations=40,
            )

        st.success("Optimization completed.")

        # Extract optimized parameters
        best_camber = optimization["max_camber"]
        best_position = optimization["camber_position"]
        best_thickness = optimization["thickness"]
        best_result = optimization["best_result"]

        st.subheader("Optimized Geometry")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Maximum Camber",
            f"{best_camber * 100:.2f}%",
        )

        col2.metric(
            "Camber Position",
            f"{best_position * 100:.2f}%",
        )

        col3.metric(
            "Maximum Thickness",
            f"{best_thickness * 100:.2f}%",
        )

        st.subheader("Optimized Aerodynamic Performance")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Lift Coefficient",
            f"{best_result['cl']:.5f}",
        )

        col2.metric(
            "Drag Coefficient",
            f"{best_result['cd']:.5f}",
        )

        col3.metric(
            "Lift-to-Drag Ratio",
            f"{best_result['ld']:.2f}",
        )

        # Generate original and optimized geometries
        original_geometry = generate_naca4(
            "2412",
            n_points=n_points,
            chord=chord,
        )

        optimized_geometry = generate_custom_airfoil(
            max_camber=best_camber,
            camber_position=best_position,
            thickness=best_thickness,
            n_points=n_points,
            chord=chord,
        )

        # Geometry comparison
        fig, ax = plt.subplots(figsize=(12, 5))

        ax.plot(
            original_geometry["upper"][:, 0],
            original_geometry["upper"][:, 1],
            "b-",
            label="NACA 2412",
        )

        ax.plot(
            original_geometry["lower"][:, 0],
            original_geometry["lower"][:, 1],
            "b-",
        )

        ax.plot(
            optimized_geometry["upper"][:, 0],
            optimized_geometry["upper"][:, 1],
            "r-",
            label="Optimized Airfoil",
        )

        ax.plot(
            optimized_geometry["lower"][:, 0],
            optimized_geometry["lower"][:, 1],
            "r-",
        )

        ax.set_title("Original vs Optimized Airfoil")
        ax.set_xlabel("Chord Position (m)")
        ax.set_ylabel("Vertical Position (m)")
        ax.set_aspect("equal", adjustable="datalim")
        ax.grid(True)
        ax.legend()

        st.pyplot(fig)
        plt.close(fig)

        st.write(
            f"Optimizer evaluations: {optimization['evaluations']}"
        )

        st.write(
            f"Optimization convergence: "
            f"{'Converged' if optimization['optimization_success'] else 'Evaluation limit or stopping condition reached'}"
        )

        st.info(
            "The optimized geometry maximizes L/D at the selected "
            "operating condition. It is not necessarily optimal "
            "across all angles of attack or flight conditions."
        )

    except (RuntimeError, TimeoutError, ValueError) as error:
        st.error(f"Optimization failed: {error}")

# --------------------------------------------------
# AIRFOIL GEOMETRY EXPORT
# --------------------------------------------------

st.divider()
st.header("Export Airfoil Geometry")

st.write(
    "Download the generated airfoil coordinates for use "
    "in external aerodynamic analysis software."
)

if geometry is not None:

    upper_coords = np.asarray(geometry["upper"], dtype=float)
    lower_coords = np.asarray(geometry["lower"], dtype=float)

    valid_geometry = (
        upper_coords.ndim == 2
        and lower_coords.ndim == 2
        and upper_coords.shape[1] == 2
        and lower_coords.shape[1] == 2
        and len(upper_coords) == len(lower_coords)
        and len(upper_coords) >= 3
        and np.all(np.isfinite(upper_coords))
        and np.all(np.isfinite(lower_coords))
    )

    if not valid_geometry:
        st.error("Cannot export: geometry coordinates are invalid.")

    else:
        # Upper trailing edge -> leading edge -> lower trailing edge
        coordinates = upper_coords[::-1].tolist()
        coordinates += lower_coords[1:].tolist()

        if airfoil_type == "NACA 4-Digit":
            file_name = f"NACA_{designation}.dat"
            airfoil_name = f"NACA {designation}"
        else:
            file_name = "Custom_Airfoil.dat"
            airfoil_name = "AirfoilLab Custom Airfoil"

        dat_content = airfoil_name + "\n"
        csv_content = "x,y\n"

        for x, y in coordinates:
            dat_content += f"{x:.8f} {y:.8f}\n"
            csv_content += f"{x:.8f},{y:.8f}\n"

        col1, col2 = st.columns(2)

        with col1:
            st.download_button(
                "Download XFOIL DAT File",
                data=dat_content,
                file_name=file_name,
                mime="text/plain",
                type="primary",
            )

        with col2:
            st.download_button(
                "Download Coordinates CSV",
                data=csv_content,
                file_name=file_name.replace(".dat", ".csv"),
                mime="text/csv",
            )

        st.caption(
            f"Exported {len(coordinates)} coordinate points "
            f"for {airfoil_name}."
        )

st.divider()

st.caption(
    "AirfoilLab | 2D Aerodynamic Analysis and Airfoil Optimization"
)