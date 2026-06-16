# ==========================================================
# LIBYA OIL DIGITAL TWIN DASHBOARD
# Streamlit App - Control Room v1.0
# ==========================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="Libya Digital Twin", layout="wide")

# ==========================================================
# TITLE
# ==========================================================

st.title("🛢️ Libya Oil Digital Twin - Risk Control Room")
st.markdown("### HSE Risk & Asset Integrity Dashboard")

# ==========================================================
# ASSET SIMULATION DATA
# ==========================================================

assets_data = pd.DataFrame([
    {"Asset":"P101","Type":"Pump","Criticality":0.8},
    {"Asset":"P102","Type":"Pump","Criticality":0.7},
    {"Asset":"P103","Type":"Pump","Criticality":0.5},
    {"Asset":"T201","Type":"Tank","Criticality":1.0},
    {"Asset":"T202","Type":"Tank","Criticality":0.9},
    {"Asset":"PL301","Type":"Pipeline","Criticality":1.0},
    {"Asset":"C401","Type":"Compressor","Criticality":0.9}
])

# ==========================================================
# SIMULATED SENSOR DATA
# ==========================================================

np.random.seed(42)

sensor_data = pd.DataFrame({
    "Temperature": np.random.rand(len(assets_data)),
    "Vibration": np.random.rand(len(assets_data)),
    "OperatingHours": np.random.rand(len(assets_data)),
    "MaintenanceGap": np.random.rand(len(assets_data)),
    "Corrosion": np.random.rand(len(assets_data)),
    "Pressure": np.random.rand(len(assets_data)),
    "Age": np.random.rand(len(assets_data)),
})

df = pd.concat([assets_data, sensor_data], axis=1)

# ==========================================================
# MODEL FUNCTIONS
# ==========================================================

def compute_pof(row):

    if row["Type"] == "Pump":
        return (
            0.35*row["Vibration"] +
            0.25*row["Temperature"] +
            0.20*row["OperatingHours"] +
            0.20*row["MaintenanceGap"]
        )

    elif row["Type"] == "Tank":
        return (
            0.40*row["Corrosion"] +
            0.30*row["Age"] +
            0.30*row["MaintenanceGap"]
        )

    elif row["Type"] == "Pipeline":
        return (
            0.35*row["Corrosion"] +
            0.25*row["Pressure"] +
            0.40*row["Age"]
        )

    else:  # Compressor
        return (
            0.40*row["Vibration"] +
            0.30*row["Temperature"] +
            0.30*row["MaintenanceGap"]
        )


def compute_consequence(row):

    if row["Type"] == "Pump":
        return 0.7*0.6 + 0.3*0.4

    elif row["Type"] == "Tank":
        return 0.4*0.8 + 0.3*0.7 + 0.3*0.6

    elif row["Type"] == "Pipeline":
        return 0.4*0.9 + 0.35*0.8 + 0.25*0.7

    else:
        return 0.5*0.7 + 0.3*0.6 + 0.2*0.5


def classify(risk):

    if risk > 0.7:
        return "🔴 CRITICAL", "STOP OPERATION"
    elif risk > 0.4:
        return "🟠 HIGH", "INSPECT"
    elif risk > 0.2:
        return "🟡 MEDIUM", "MONITOR"
    else:
        return "🟢 LOW", "NORMAL"


# ==========================================================
# CALCULATION ENGINE
# ==========================================================

results = []

for _, row in df.iterrows():

    pof = compute_pof(row)
    cons = compute_consequence(row)

    risk = pof * cons * row["Criticality"]

    level, action = classify(risk)

    results.append([
        row["Asset"],
        row["Type"],
        round(pof,3),
        round(cons,3),
        round(risk,3),
        level,
        action,
        row["Criticality"]
    ])

result_df = pd.DataFrame(results, columns=[
    "Asset","Type","PoF","Consequence","Risk","Level","Action","Criticality"
])

# ==========================================================
# KPI SECTION
# ==========================================================

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Assets", len(result_df))
col2.metric("Avg Risk", round(result_df["Risk"].mean(),3))
col3.metric("Max Risk", result_df["Risk"].max())
col4.metric("Critical Assets", len(result_df[result_df["Level"]=="🔴 CRITICAL"]))

st.markdown("---")

# ==========================================================
# RISK RANKING CHART
# ==========================================================

st.subheader("📊 Risk Ranking")

rank_df = result_df.sort_values("Risk", ascending=True)

fig1 = px.bar(
    rank_df,
    x="Risk",
    y="Asset",
    color="Risk",
    orientation="h",
    title="Asset Risk Ranking"
)

st.plotly_chart(fig1, use_container_width=True)

# ==========================================================
# RISK MATRIX
# ==========================================================

st.subheader("📈 Risk Matrix (PoF vs Consequence)")

fig2 = px.scatter(
    result_df,
    x="PoF",
    y="Consequence",
    size="Risk",
    color="Type",
    text="Asset",
    title="Risk Matrix"
)

st.plotly_chart(fig2, use_container_width=True)

# ==========================================================
# DECISION TABLE
# ==========================================================

st.subheader("⚠️ Decision Center")

st.dataframe(result_df)

# ==========================================================
# SIMULATOR
# ==========================================================

st.markdown("---")
st.subheader("🧪 Digital Twin Simulator")

asset_choice = st.selectbox("Select Asset", result_df["Asset"])

temp = st.slider("Temperature", 0.0, 1.0, 0.5)
vib = st.slider("Vibration", 0.0, 1.0, 0.5)
corr = st.slider("Corrosion", 0.0, 1.0, 0.5)
pressure = st.slider("Pressure", 0.0, 1.0, 0.5)

if st.button("Run Simulation"):

    sim_pof = 0.4*vib + 0.3*temp + 0.3*corr
    sim_cons = 0.6*pressure + 0.4*temp
    sim_risk = sim_pof * sim_cons

    level, action = classify(sim_risk)

    st.success(f"""
    Asset: {asset_choice}
    PoF: {round(sim_pof,3)}
    Consequence: {round(sim_cons,3)}
    Risk: {round(sim_risk,3)}
    Level: {level}
    Action: {action}
    """)