#!/usr/bin/env python3
from analysis_agent.analysis_agent import generate_executive_summary, load_data
if __name__ == "__main__":
    patients, dietary, menu_alts, inventory = load_data()
    rpt, avg_cost, issues, alerts = generate_executive_summary(patients, dietary, menu_alts, inventory)
    print("Report generated at:", rpt)
