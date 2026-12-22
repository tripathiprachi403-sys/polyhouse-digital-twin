
import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Polyhouse Digital Twin",
    page_icon="🌱",
    layout="wide"
)

st.markdown("""
<style>
.main {
    background-color: #f7faf7;
}

[data-testid="stMetric"] {
    background-color: white !important;
    color: #222222 !important;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #dddddd;
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"],
[data-testid="stMetricDelta"] {
    color: #222222 !important;
}

h1 {
    color: #176b45;
}
</style>
""", unsafe_allow_html=True)

st.title("🌱 Polyhouse Digital Twin")
st.caption("Greenzy Agri Hackathon • Interactive microclimate prototype")

st.info(
    "Prototype note: This application uses a simplified, illustrative "
    "microclimate model. It is not a validated CFD solver and should not "
    "be used for engineering or crop-safety decisions."
)

# --------------------------------------------------
# 2. CROP DATA
# --------------------------------------------------

# FIX: Define crop_data outside the button condition.
# This makes it available throughout the application.

crop_data = {
    "Tomato": {
        "temp": 25,
        "humidity": 65
    },
    "Cucumber": {
        "temp": 26,
        "humidity": 75
    },
    "Capsicum": {
        "temp": 24,
        "humidity": 65
    },
    "Leafy vegetables": {
        "temp": 22,
        "humidity": 70
    }
}

# --------------------------------------------------
# 3. SIDEBAR INPUTS
# --------------------------------------------------

with st.sidebar:

    st.header("🏡 Polyhouse design")

    length = st.number_input(
        "Length (m)",
        min_value=5.0,
        max_value=100.0,
        value=30.0,
        step=1.0
    )

    width = st.number_input(
        "Width (m)",
        min_value=3.0,
        max_value=50.0,
        value=10.0,
        step=1.0
    )

    height = st.number_input(
        "Average height (m)",
        min_value=2.0,
        max_value=10.0,
        value=4.0,
        step=0.5
    )

    crop = st.selectbox(
        "Crop",
        list(crop_data.keys())
    )

    st.divider()

    st.header("🌤️ Outdoor conditions")

    outside_temp = st.slider(
        "Outside temperature (°C)",
        10.0, 50.0, 40.0, 0.5
    )

    outside_rh = st.slider(
        "Outside relative humidity (%)",
        10, 100, 60
    )

    wind = st.slider(
        "Wind speed (m/s)",
        0.0, 10.0, 2.0, 0.1
    )

    solar = st.slider(
        "Solar intensity (W/m²)",
        0, 1000, 650, 25
    )

    st.divider()

    st.header("⚙️ Polyhouse settings")

    ventilation = st.slider(
        "Ventilation opening (%)",
        0, 100, 35
    )

    net_resistance = st.slider(
        "Insect-net resistance (%)",
        0, 100, 40
    )

    canopy = st.slider(
        "Crop canopy density (%)",
        0, 100, 60
    )

# --------------------------------------------------
# 4. OPTIMAL CROP CONDITIONS
# --------------------------------------------------

optimal_temp = crop_data[crop]["temp"]
optimal_humidity = crop_data[crop]["humidity"]

# --------------------------------------------------
# 5. POLYHOUSE CALCULATIONS
# --------------------------------------------------

area = length * width
volume = area * height

vent_effect = (
    ventilation / 100
) * (
    1 - 0.65 * net_resistance / 100
)

wind_effect = min(wind / 5, 1.5)

air_exchange = max(
    0.04,
    0.08 + 0.75 * vent_effect *
    (0.35 + 0.65 * wind_effect)
)

solar_load = solar / 1000

crop_cooling = 0.7 * canopy / 100

heat_gain = (
    1.2 + 5.0 * solar_load *
    (1 - 0.45 * canopy / 100)
)

temp_rise = (
    heat_gain / (1 + 5.0 * air_exchange)
    - crop_cooling
)

mean_temp = outside_temp + temp_rise

mean_temp = float(
    np.clip(
        mean_temp,
        outside_temp - 5,
        outside_temp + 15
    )
)

humidity_drop = (
    (1 - ventilation / 150)
    * (1 - canopy / 250)
    * (solar / 1000)
    * 8
)

mean_rh = float(
    np.clip(
        outside_rh - humidity_drop + canopy / 100 * 5,
        15,
        100
    )
)

airflow_index = float(
    np.clip(air_exchange * 100, 0, 100)
)

# --------------------------------------------------
# 6. SPATIAL TEMPERATURE AND HUMIDITY MODEL
# --------------------------------------------------

rows, cols = 3, 4

x = np.linspace(-1, 1, cols)
y = np.linspace(-1, 1, rows)

xx, yy = np.meshgrid(x, y)

center_factor = 1 - np.abs(xx) * 0.35

poor_vent_factor = (
    (1 - ventilation / 150)
    * (1 + net_resistance / 200)
)

zone_temp = (
    mean_temp
    + (0.9 * yy + 0.65 * center_factor)
    * poor_vent_factor
)

zone_rh = np.clip(
    mean_rh - (zone_temp - mean_temp) * 1.8,
    15,
    100
)

# --------------------------------------------------
# 7. DASHBOARD OVERVIEW
# --------------------------------------------------

st.subheader("Live simulation overview")

m1, m2, m3, m4 = st.columns(4)

m1.metric(
    "Estimated internal temperature",
    f"{mean_temp:.1f} °C",
    f"{mean_temp - outside_temp:+.1f} °C vs outside"
)

m2.metric(
    "Estimated relative humidity",
    f"{mean_rh:.0f}%"
)

m3.metric(
    "Airflow index",
    f"{airflow_index:.0f}/100"
)

m4.metric(
    "Floor area",
    f"{area:.0f} m²"
)

# --------------------------------------------------
# 8. CROP CONDITION COMPARISON
# --------------------------------------------------

st.subheader("🌿 Crop health environment indicators")

c1, c2 = st.columns(2)

with c1:
    st.metric(
        "Crop optimal temperature",
        f"{optimal_temp} °C",
        f"{mean_temp - optimal_temp:+.1f} °C from target"
    )

    if abs(mean_temp - optimal_temp) <= 2:
        st.success("Temperature is close to the selected crop target.")
    else:
        st.warning("Temperature differs from the selected crop target.")

with c2:
    st.metric(
        "Crop optimal humidity",
        f"{optimal_humidity}%"
    )

    if abs(mean_rh - optimal_humidity) <= 5:
        st.success("Humidity is close to the selected crop target.")
    else:
        st.warning("Humidity differs from the selected crop target.")

st.caption(
    "Crop targets are illustrative reference values, not universal "
    "agronomic recommendations."
)

# --------------------------------------------------
# 9. TEMPERATURE AND HUMIDITY VISUALIZATION
# --------------------------------------------------

left, right = st.columns([1.15, 1])

with left:

    st.subheader("🌡️ Temperature distribution")

    fig, ax = plt.subplots(figsize=(8, 4.5))

    im = ax.imshow(
        zone_temp,
        cmap="RdYlBu_r",
        aspect="auto"
    )

    ax.set_xticks(
        range(cols),
        [f"Zone {i+1}" for i in range(cols)]
    )

    ax.set_yticks(
        range(rows),
        ["Rear", "Middle", "Front"]
    )

    ax.set_title("Estimated temperature by zone (°C)")

    for i in range(rows):
        for j in range(cols):
            ax.text(
                j,
                i,
                f"{zone_temp[i, j]:.1f}°",
                ha="center",
                va="center",
                color="black",
                fontweight="bold"
            )

    fig.colorbar(
        im,
        ax=ax,
        label="Temperature (°C)"
    )

    st.pyplot(fig, use_container_width=True)

    plt.close(fig)

with right:

    st.subheader("💧 Zone humidity")

    rh_df = pd.DataFrame(
        zone_rh,
        index=["Rear", "Middle", "Front"],
        columns=[f"Zone {i+1}" for i in range(cols)]
    )

    st.dataframe(
        rh_df.style
        .format("{:.0f}%")
        .background_gradient(cmap="Blues", axis=None),
        use_container_width=True
    )

    st.subheader("📐 Polyhouse summary")

    st.write(f"**Selected crop:** {crop}")
    st.write(f"**Approximate volume:** {volume:.0f} m³")
    st.write(f"**Ventilation setting:** {ventilation}%")
    st.write(f"**Insect-net resistance:** {net_resistance}%")

# --------------------------------------------------
# 10. DESIGN RECOMMENDATIONS
# --------------------------------------------------

st.subheader("🧠 Design recommendations")

recommendations = []

if mean_temp > optimal_temp + 2:
    recommendations.append(
        "Temperature is above the selected crop target. "
        "Consider increasing effective ventilation or shading."
    )

elif mean_temp < optimal_temp - 2:
    recommendations.append(
        "Temperature is below the selected crop target. "
        "Review heating and ventilation requirements."
    )

if mean_rh > optimal_humidity + 5:
    recommendations.append(
        "Humidity is above the selected crop target. "
        "Review ventilation and moisture management."
    )

elif mean_rh < optimal_humidity - 5:
    recommendations.append(
        "Humidity is below the selected crop target. "
        "Review irrigation and humidity management."
    )

if ventilation < 30:
    recommendations.append(
        "Ventilation opening is low; consider larger "
        "or additional side/roof vents."
    )

if net_resistance > 60:
    recommendations.append(
        "High insect-net resistance may restrict airflow. "
        "Evaluate a lower-resistance net while preserving pest protection."
    )

if canopy > 75:
    recommendations.append(
        "Dense crop canopy may obstruct airflow. "
        "Review plant spacing and pruning."
    )

if airflow_index < 25:
    recommendations.append(
        "Airflow index is low. Review vent placement "
        "and cross-ventilation."
    )

if not recommendations:
    recommendations.append(
        "Current settings look comparatively balanced in this "
        "simplified model. Validate with sensors before making decisions."
    )

for item in recommendations:
    st.markdown(f"- {item}")

# --------------------------------------------------
# 11. DESIGN SCENARIO COMPARISON
# --------------------------------------------------

st.subheader("📊 Compare design scenarios")

st.caption(
    "Compare the current setup with a higher-ventilation "
    "scenario using the same simplified model."
)

vent_alt = min(100, ventilation + 20)

vent_alt_effect = (
    vent_alt / 100
) * (
    1 - 0.65 * net_resistance / 100
)

alt_exchange = max(
    0.04,
    0.08 + 0.75 * vent_alt_effect *
    (0.35 + 0.65 * wind_effect)
)

alt_temp = (
    outside_temp
    + heat_gain / (1 + 5.0 * alt_exchange)
    - crop_cooling
)

alt_temp = float(
    np.clip(
        alt_temp,
        outside_temp - 5,
        outside_temp + 15
    )
)

compare = pd.DataFrame({
    "Scenario": [
        "Current design",
        f"Ventilation {vent_alt}%"
    ],
    "Estimated internal temperature (°C)": [
        mean_temp,
        alt_temp
    ],
    "Airflow index": [
        airflow_index,
        min(100, alt_exchange * 100)
    ]
})

st.dataframe(
    compare.style.format({
        "Estimated internal temperature (°C)": "{:.1f}",
        "Airflow index": "{:.0f}"
    }),
    use_container_width=True
)

# --------------------------------------------------
# 12. DOWNLOAD SIMULATION DATA
# --------------------------------------------------

st.subheader("📥 Export simulation results")

csv = pd.DataFrame({
    "row": np.repeat(
        ["Rear", "Middle", "Front"],
        cols
    ),
    "zone": [
        f"Zone {i}"
        for _ in range(rows)
        for i in range(1, cols + 1)
    ],
    "estimated_temperature_c": zone_temp.flatten(),
    "estimated_relative_humidity_pct": zone_rh.flatten()
}).to_csv(index=False).encode("utf-8")

st.download_button(
    "⬇ Download zone simulation CSV",
    data=csv,
    file_name="polyhouse_zone_simulation.csv",
    mime="text/csv"
)

# --------------------------------------------------
# 13. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Greenzy Prototype | Polyhouse Digital Twin | "
    "Results are illustrative estimates. Replace the heuristic "
    "model with calibrated CFD/validated sensor data for real deployment."
)
