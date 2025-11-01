
# Assisted Living - Expert Dietitian Analysis Agent (MBA + PhD)

This repository is an expanded prototype for assisted living facilities combining advanced dietary science and business analysis. The "Analysis Agent" is designed to act like an expert with both a PhD-level dietetics background and an MBA business lens — producing executive summaries focused on cost savings, compliance, and operational recommendations.

## Key features
- Data templates for Patients, Dietary, Inventory, Staff Schedule, Procurement, and Menu Alternatives.
- Streamlit dashboards for dietary & financial insights.
- `analysis_agent` module that runs a heuristic analysis to:
  - Calculate average food cost per resident/day
  - Identify high-cost menu items and suggest substitutions
  - Flag compliance issues and inventory alerts
  - Produce an executive summary (Markdown) suitable for leadership
- Sample data to test the workflow quickly.

## How to use
1. Unzip the repo and `cd` into the folder.
2. Create and activate a Python virtual environment.
3. `pip install -r requirements.txt`
4. Run the Streamlit dashboard:
   ```bash
   streamlit run dashboards/dietary_financial_dashboard.py
   ```
5. In the dashboard, click **Run Analysis** to generate an executive summary in `reports/`.

## GitHub repo creation (how you push this to GitHub)
### Using `git` and GitHub web
```bash
git init
git add .
git commit -m "Initial commit - expert dietitian analysis agent prototype"
# Create a repo on GitHub web, then:
git remote add origin https://github.com/<YOUR_USERNAME>/<REPO_NAME>.git
git branch -M main
git push -u origin main
```
### Using GitHub CLI (`gh`)
```bash
gh repo create <YOUR_USERNAME>/<REPO_NAME> --public --source=. --remote=origin --push
```

## Next steps (recommended)
- Add tests and CI for data validation.
- Improve the optimization engine (use linear programming for menu optimization).
- Add authentication and secure storage for resident data (HIPAA considerations).
- Extend to other dashboards: census, staffing optimization, and procurement automation.
