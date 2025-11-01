
"""
menu_optimizer.py - Enhanced LP with Protein, Fiber, and Kitchen Changeover Costs
"""

from pathlib import Path
import pandas as pd
import pulp

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "sample_uploads"

def load_menu_data():
    dietary = pd.read_csv(DATA_DIR / "dietary.csv")
    menu_alts = pd.read_csv(DATA_DIR / "menu_alternatives.csv")
    return dietary, menu_alts

def prepare_problem(dietary, menu_alts):
    demand = dietary['Menu_Item'].value_counts().to_dict()
    cost_map = dietary.groupby('Menu_Item')['Cost_per_Item'].mean().to_dict()
    calories_map = dietary.groupby('Menu_Item')['Calories'].mean().to_dict()
    sodium_map = dietary.groupby('Menu_Item')['Sodium_mg'].mean().to_dict()
    protein_map = dietary.groupby('Menu_Item')['Protein_g'].mean().to_dict()
    fiber_map = dietary.groupby('Menu_Item')['Fiber_g'].mean().to_dict()
    
    alts = menu_alts.set_index('Menu_Item').to_dict(orient='index') if not menu_alts.empty else {}
    items_with_alts = [item for item in demand.keys() if item in alts]
    return demand, cost_map, calories_map, sodium_map, protein_map, fiber_map, alts, items_with_alts

def optimize_swaps(dietary, menu_alts, max_calorie_dev=0.05):
    demand, cost_map, calories_map, sodium_map, protein_map, fiber_map, alts, items_with_alts = prepare_problem(dietary, menu_alts)
    total_calories = sum(demand[i]*calories_map[i] for i in demand)
    total_sodium = sum(demand[i]*sodium_map[i] for i in demand)
    total_protein = sum(demand[i]*protein_map[i] for i in demand)
    total_fiber = sum(demand[i]*fiber_map[i] for i in demand)
    
    prob = pulp.LpProblem("Menu_Swap_Optimization", pulp.LpMinimize)
    swap = {i: pulp.LpVariable(f"swap_{i.replace(' ','_')}", 0, demand[i], cat='Integer') for i in items_with_alts}
    use_alt = {i: pulp.LpVariable(f"use_alt_{i.replace(' ','_')}", cat='Binary') for i in items_with_alts}
    
    # Objective: cost + changeover
    prob += pulp.lpSum(
        (demand[i]-swap[i])*cost_map[i] + swap[i]*float(alts[i].get('Alt_Cost_per_Serving',0)) + use_alt[i]*float(alts[i].get('Changeover_Cost',0))
        for i in items_with_alts
    ) + pulp.lpSum(demand[i]*cost_map[i] for i in demand if i not in items_with_alts)
    
    # Calorie constraint ± max_calorie_dev
    swapped_calories = [ (demand[i]-swap[i])*calories_map[i] + swap[i]*float(alts[i].get('Alt_Calories',calories_map[i])) for i in items_with_alts]
    swapped_calories += [demand[i]*calories_map[i] for i in demand if i not in items_with_alts]
    prob += pulp.lpSum(swapped_calories) >= (1-max_calorie_dev)*total_calories
    prob += pulp.lpSum(swapped_calories) <= (1+max_calorie_dev)*total_calories
    
    # Sodium constraint ≤ total_sodium
    swapped_sodium = [ (demand[i]-swap[i])*sodium_map[i] + swap[i]*float(alts[i].get('Alt_Sodium_mg', sodium_map[i])) for i in items_with_alts]
    swapped_sodium += [demand[i]*sodium_map[i] for i in demand if i not in items_with_alts]
    prob += pulp.lpSum(swapped_sodium) <= total_sodium
    
    # Protein ≥ 98% total_protein
    swapped_protein = [ (demand[i]-swap[i])*protein_map[i] + swap[i]*float(alts[i].get('Alt_Protein_g', protein_map[i])) for i in items_with_alts]
    swapped_protein += [demand[i]*protein_map[i] for i in demand if i not in items_with_alts]
    prob += pulp.lpSum(swapped_protein) >= 0.98*total_protein
    
    # Fiber ≥ 95% total_fiber
    swapped_fiber = [ (demand[i]-swap[i])*fiber_map[i] + swap[i]*float(alts[i].get('Alt_Fiber_g', fiber_map[i])) for i in items_with_alts]
    swapped_fiber += [demand[i]*fiber_map[i] for i in demand if i not in items_with_alts]
    prob += pulp.lpSum(swapped_fiber) >= 0.95*total_fiber
    
    # Link swap & use_alt: if swap >0 → use_alt=1
    for i in items_with_alts:
        prob += swap[i] <= demand[i]*use_alt[i]
    
    prob.solve(pulp.PULP_CBC_CMD(msg=False))
    
    swaps_result = {i:int(pulp.value(var)) for i,var in swap.items()}
    use_alt_result = {i:int(pulp.value(var)) for i,var in use_alt.items()}
    new_cost = pulp.value(prob.objective)
    savings = sum(demand[i]*cost_map[i] for i in demand) - new_cost
    recommendations = []
    for i in items_with_alts:
        alt = alts[i]
        recommendations.append({
            'Menu_Item': i,
            'Current_Demand': demand[i],
            'Swap_Count': swaps_result[i],
            'Original_Cost': cost_map[i],
            'Alt_Item': alt.get('Alternative_Item',''),
            'Alt_Cost': float(alt.get('Alt_Cost_per_Serving',0)),
            'Changeover_Cost': float(alt.get('Changeover_Cost',0)),
            'Potential_Saving_Total': (cost_map[i]-float(alt.get('Alt_Cost_per_Serving',0)))*swaps_result[i]-float(alt.get('Changeover_Cost',0))*use_alt_result[i]
        })
    return {
        'status': pulp.LpStatus[prob.status],
        'original_total_cost': sum(demand[i]*cost_map[i] for i in demand),
        'optimized_total_cost': new_cost,
        'total_savings': savings,
        'recommendations': recommendations
    }

if __name__ == '__main__':
    dietary, menu_alts = load_menu_data()
    result = optimize_swaps(dietary, menu_alts)
    print(result)
