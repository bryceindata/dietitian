
import streamlit as st
import pandas as pd
from pathlib import Path
import subprocess

st.set_page_config(page_title="Dietary & Financial Dashboard", layout="wide")
DATA_DIR = Path("data/sample_uploads")

@st.cache_data(ttl=300)
def load_data():
    patients = pd.read_csv(DATA_DIR / "patients.csv")
    dietary = pd.read_csv(DATA_DIR / "dietary.csv")
    inventory = pd.read_csv(DATA_DIR / "inventory.csv")
    staff = pd.read_csv(DATA_DIR / "staff_schedule.csv")
    menu_alts = pd.read_csv(DATA_DIR / "menu_alternatives.csv")
    return patients, dietary, inventory, staff, menu_alts

patients, dietary, inventory, staff, menu_alts = load_data()

st.title("Dietary & Financial Dashboard (Prototype)")

# Top KPIs
col1, col2, col3, col4 = st.columns(4)
col1.metric("Active Residents", int(patients['Resident_ID'].nunique()))
col2.metric("Avg Food Cost / Resident / Day", f"${dietary['Cost_per_Item'].sum()/max(1,patients['Resident_ID'].nunique()):.2f}")
col3.metric("Meal Compliance Rate", f"{int((dietary['Compliance_Status']=='Yes').mean()*100)}%")
col4.metric("Inventory Alerts", inventory[inventory['Current_Stock']<=inventory['Reorder_Level']].shape[0])

st.markdown("----")
st.header("Dietary Data")
st.dataframe(dietary)

st.header("Menu Alternatives")
st.dataframe(menu_alts)

st.header("Run Expert Analysis Agent (MBA + PhD Dietitian)")
if st.button("Run Analysis"):
    # Run the analysis script and show output file path
    import analysis_agent.analysis_agent as agent
    rpt, avg_cost, issues, alerts = agent.generate_executive_summary(patients, dietary, menu_alts, inventory)
    st.success(f"Executive summary generated: {rpt} (avg cost ${avg_cost:.2f} ; issues {issues} ; inventory alerts {alerts})")

st.header("Downloads")
st.download_button("Download Executive Summary (latest)", open("reports/executive_summary_2025-10-31.md","r").read() if Path("reports/executive_summary_2025-10-31.md").exists() else "Run the analysis to generate report", file_name="executive_summary.md", mime="text/markdown")
