from typing import List
from core.data_structures import PlateConfiguration, ThermalInputs, DesignSolution
from core.design_evaluator import evaluate_design

def optimize_brute_force(catalog: List[PlateConfiguration], 
                         inputs: ThermalInputs,
                         objective='cost') -> tuple:
    """
    Exhaustive search over entire catalog
    
    Args:
        catalog: List of all plate configurations (~2,268)
        inputs: Thermal inputs
        objective: 'cost' or 'area'
    
    Returns:
        tuple: (best_solution, all_feasible_solutions)
    """
    print(f"Evaluating {len(catalog)} configurations...")
    
    all_feasible = []
    
    for i, config in enumerate(catalog):
        if (i + 1) % 100 == 0:
            print(f"  Progress: {i+1}/{len(catalog)}")
        
        solution = evaluate_design(config, inputs)
        
        if solution.feasible:
            all_feasible.append(solution)
    
    print(f"Found {len(all_feasible)} feasible solutions")
    
    if len(all_feasible) == 0:
        raise ValueError("No feasible solutions found! Try relaxing constraints.")
    
    # Select best based on objective
    if objective == 'cost':
        best = min(all_feasible, key=lambda x: x.cost_total)
    elif objective == 'area':
        best = min(all_feasible, key=lambda x: x.area_total)
    else:
        raise ValueError(f"Unknown objective: {objective}")
    
    return best, all_feasible