"""Sensitivity analysis"""

from core.data_structures import ThermalInputs, DesignSolution, SensitivityResult
from core.design_evaluator import evaluate_design
from core.energy_balance import calculate_energy_balance

SENSITIVITY_PARAMETERS = {
    'm_dot_cold': [-0.10, +0.10],  # ±10%
    'T_hot_in': [-5, +5],           # ±5°C
    'T_hot_out': [-5, +5],
    'T_cold_in': [-5, +5],
    'T_cold_out': [-5, +5],
    'delta_p_max_hot': [-0.10, +0.10],
    'delta_p_max_cold': [-0.10, +0.10],
}

def perform_sensitivity_analysis(solution: DesignSolution, 
                                 inputs_nominal: ThermalInputs) -> list:
    """
    Perform sensitivity analysis on a solution
    
    Re-evaluates the SAME design with perturbed inputs
    
    Args:
        solution: Design solution to analyze
        inputs_nominal: Nominal inputs
    
    Returns:
        list[SensitivityResult]: Sensitivity results
    """
    results = []
    
    print("\n=== SENSITIVITY ANALYSIS ===")
    print(f"Base case: Cost=${solution.cost_total:.0f}, Area={solution.area_total:.2f}m²\n")
    
    for param, variations in SENSITIVITY_PARAMETERS.items():
        for delta in variations:
            # Create perturbed inputs
            inputs_perturbed = ThermalInputs(
                T_hot_in=inputs_nominal.T_hot_in,
                T_hot_out=inputs_nominal.T_hot_out,
                T_cold_in=inputs_nominal.T_cold_in,
                T_cold_out=inputs_nominal.T_cold_out,
                m_dot_cold=inputs_nominal.m_dot_cold,
                delta_p_max_hot=inputs_nominal.delta_p_max_hot,
                delta_p_max_cold=inputs_nominal.delta_p_max_cold,
            )
            
            # Apply perturbation
            if param == 'm_dot_cold':
                inputs_perturbed.m_dot_cold *= (1 + delta)
                variation_str = f"{delta*100:+.0f}%"
            elif param in ['T_hot_in', 'T_hot_out', 'T_cold_in', 'T_cold_out']:
                setattr(inputs_perturbed, param, getattr(inputs_perturbed, param) + delta)
                variation_str = f"{delta:+.0f}°C"
            elif param in ['delta_p_max_hot', 'delta_p_max_cold']:
                setattr(inputs_perturbed, param, getattr(inputs_perturbed, param) * (1 + delta))
                variation_str = f"{delta*100:+.0f}%"
            
            # Recalculate energy balance
            inputs_perturbed = calculate_energy_balance(inputs_perturbed)
            
            # Re-evaluate SAME design
            try:
                solution_perturbed = evaluate_design(solution.config, inputs_perturbed)
                
                cost_change_pct = (solution_perturbed.cost_total / solution.cost_total - 1) * 100
                area_change_pct = (solution_perturbed.area_total / solution.area_total - 1) * 100
                
                result = SensitivityResult(
                    parameter=param,
                    variation=variation_str,
                    cost_change_pct=cost_change_pct,
                    area_change_pct=area_change_pct,
                    still_feasible=solution_perturbed.feasible,
                    violation_reason=', '.join(solution_perturbed.violations) if not solution_perturbed.feasible else None
                )
                
                results.append(result)
                
                # Print result
                if solution_perturbed.feasible:
                    print(f"{param} {variation_str}: "
                          f"Cost {cost_change_pct:+.1f}%, "
                          f"Area {area_change_pct:+.1f}% "
                          f"✓ Feasible")
                else:
                    print(f"{param} {variation_str}: ✗ INFEASIBLE - {result.violation_reason}")
            
            except Exception as e:
                print(f"{param} {variation_str}: ✗ ERROR - {str(e)}")
                result = SensitivityResult(
                    parameter=param,
                    variation=variation_str,
                    cost_change_pct=0,
                    area_change_pct=0,
                    still_feasible=False,
                    violation_reason=str(e)
                )
                results.append(result)
    
    return results