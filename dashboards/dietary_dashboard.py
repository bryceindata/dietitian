
import streamlit as st
import pandas as pd
from pathlib import Path
from analysis_agent.menu_optimizer import optimize_swaps

st.set_page_config(page_title="Dietitian Optimization Dashboard", layout="wide")
st.title("Assisted Living Dietitian Dashboard")

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "sample_uploads"

# --- Upload / Preview Data ---
st.header("1️⃣ Upload or Review Sample Data")
dietary_file = st.file_uploader("Upload dietary CSV (optional)", type=["csv"])
menu_alt_file = st.file_uploader("Upload menu alternatives CSV (optional)", type=["csv"])

if dietary_file:
    dietary = pd.read_csv(dietary_file)
else:
    dietary = pd.read_csv(DATA_DIR / "dietary.csv")
st.subheader("Dietary Data Preview")
st.dataframe(dietary.head())

if menu_alt_file:
    menu_alts = pd.read_csv(menu_alt_file)
else:
    menu_alts = pd.read_csv(DATA_DIR / "menu_alternatives.csv")
st.subheader("Menu Alternatives Preview")
st.dataframe(menu_alts.head())

# --- Nutrition Summary ---
st.header("2️⃣ Current Nutrition & Costs Summary")
total_calories = dietary['Calories'].sum()
total_protein = dietary['Protein_g'].sum()
total_fiber = dietary['Fiber_g'].sum()
total_sodium = dietary['Sodium_mg'].sum()
total_cost = dietary['Cost_per_Item'].sum()

st.metric("Total Calories", f"{total_calories:.0f} kcal")
st.metric("Total Protein", f"{total_protein:.1f} g")
st.metric("Total Fiber", f"{total_fiber:.1f} g")
st.metric("Total Sodium", f"{total_sodium:.0f} mg")
st.metric("Total Cost", f"${total_cost:.2f}")

# --- Run Optimization ---
st.header("3️⃣ Run LP Menu Optimizer")
if st.button("Run Optimization"):
    with st.spinner("Running optimization..."):
        result = optimize_swaps(dietary, menu_alts)
    st.success(f"Optimization Status: {result['status']}")
    
    st.subheader("📊 Cost Summary")
    st.write(f"Original Total Cost: ${result['original_total_cost']:.2f}")
    st.write(f"Optimized Total Cost: ${result['optimized_total_cost']:.2f}")
    st.write(f"Estimated Savings: ${result['total_savings']:.2f}")
    
    st.subheader("📝 Recommended Swaps")
    rec_df = pd.DataFrame(result['recommendations'])
    st.dataframe(rec_df)
    
    # Export executive summary
    export_md = DATA_DIR.parent / "reports" / "executive_summary_dashboard.md"
    export_md.parent.mkdir(parents=True, exist_ok=True)
    
    with open(export_md, 'w') as f:
        f.write("# Executive Summary - LP Optimization\n\n")
        f.write(f"**Status:** {result['status']}\n")
        f.write(f"Original Total Cost: ${result['original_total_cost']:.2f}\n")
        f.write(f"Optimized Total Cost: ${result['optimized_total_cost']:.2f}\n")
        f.write(f"Estimated Savings: ${result['total_savings']:.2f}\n\n")
        f.write("## Recommended Swaps\n")
        f.write(rec_df.to_markdown(index=False))
    st.success(f"Executive summary exported to: {export_md}")
