"""Parametric analysis plots for selected geometry - INTEGRATED WITH YOUR CODE"""

import matplotlib.pyplot as plt
import numpy as np
from typing import List, Dict
from core.data_structures import PlateConfiguration, ThermalInputs, DesignSolution
from core.design_evaluator import evaluate_design

def filter_variations(
    catalog: List[PlateConfiguration],
    base_config: PlateConfiguration,
    vary_param: str
) -> List[PlateConfiguration]:
    """
    Filter catalog to find all variations of base geometry
    
    Args:
        catalog: Full catalog
        base_config: The optimal/selected configuration
        vary_param: Which parameter to vary ('Phi', 'Beta', 'N_plates')
    
    Returns:
        List of configurations matching base geometry except for vary_param
    """
    variations = []
    
    for config in catalog:
        # Must match base plate model ID
        if config.ID != base_config.ID:
            continue
        
        # Must match geometry (except the parameter we're varying)
        if vary_param != 'Phi' and config.Phi != base_config.Phi:
            continue
        if vary_param != 'Beta' and config.Beta != base_config.Beta:
            continue
        if vary_param != 'N_plates' and config.N_plates != base_config.N_plates:
            continue
        if vary_param != 'b' and config.b != base_config.b:
            continue
        
        # L_v, L_w, Dp must always match (same base plate model)
        if config.L_v != base_config.L_v:
            continue
        if config.L_w != base_config.L_w:
            continue
        if config.Dp != base_config.Dp:
            continue
        
        variations.append(config)
    
    return variations


def analyze_variations(
    variations: List[PlateConfiguration],
    inputs: ThermalInputs,
    param_name: str
) -> Dict:
    """
    Evaluate all variations and collect results
    
    Returns dict with:
        - param_values: list of parameter values
        - Q_actual: list of heat duties (kW)
        - delta_p_hot: list of hot side pressure drops (kPa)
        - delta_p_cold: list of cold side pressure drops (kPa)
        - delta_p_total: list of total pressure drops (kPa)
        - feasible: list of feasibility flags
    """
    if not variations:
        return {
            'param_values': [],
            'Q_actual': [],
            'delta_p_hot': [],
            'delta_p_cold': [],
            'delta_p_total': [],
            'feasible': []
        }
    
    results = {
        'param_values': [],
        'Q_actual': [],
        'delta_p_hot': [],
        'delta_p_cold': [],
        'delta_p_total': [],
        'feasible': []
    }
    
    for config in variations:
        # Get parameter value
        if param_name == 'Phi':
            param_val = config.Phi
        elif param_name == 'Beta':
            param_val = config.Beta
        elif param_name == 'N_plates':
            param_val = config.N_plates
        elif param_name == 'b':
            param_val = config.b * 1000  # Convert to mm
        else:
            continue
        
        # Evaluate design
        try:
            solution = evaluate_design(config, inputs)
            
            # Collect results
            results['param_values'].append(param_val)
            results['Q_actual'].append(solution.Q_actual / 1000)  # Convert to kW
            results['delta_p_hot'].append(solution.delta_p_hot / 1000)  # Convert to kPa
            results['delta_p_cold'].append(solution.delta_p_cold / 1000)  # Convert to kPa
            results['delta_p_total'].append(
                (solution.delta_p_hot + solution.delta_p_cold) / 1000  # Convert to kPa
            )
            results['feasible'].append(solution.feasible)
        except Exception as e:
            # Skip configurations that cause errors
            print(f"  Warning: Could not evaluate {param_name}={param_val}: {e}")
            continue
    
    # Sort by parameter value
    if results['param_values']:
        sorted_indices = np.argsort(results['param_values'])
        for key in results:
            results[key] = [results[key][i] for i in sorted_indices]
    
    return results


def plot_heat_duty_vs_param(results: Dict, param_name: str, ax, Q_required: float):
    """Plot Q_actual vs parameter"""
    if not results['param_values']:
        ax.text(0.5, 0.5, f'No {param_name} variations found',
                ha='center', va='center', transform=ax.transAxes)
        ax.set_title(f'Heat Duty vs {param_name}')
        return
    
    param_vals = results['param_values']
    Q_actual = results['Q_actual']
    
    # Plot all points the same way (no feasibility classification)
    ax.plot(param_vals, Q_actual, 'o-', color='steelblue', 
            linewidth=2, markersize=8, label='Heat Duty')
    
    # Add Q_required line
    ax.axhline(y=Q_required/1000, color='red', linestyle='--', 
               linewidth=2, label='Q_required')
    
    ax.set_xlabel(param_name, fontsize=12, fontweight='bold')
    ax.set_ylabel('Heat Duty (kW)', fontsize=12, fontweight='bold')
    ax.set_title(f'Heat Duty vs {param_name}', fontsize=14, fontweight='bold')
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)


def plot_pressure_drop_vs_param(results: Dict, param_name: str, ax, inputs: ThermalInputs):
    """Plot ΔP_hot and ΔP_cold vs parameter (separate lines)"""
    if not results['param_values']:
        ax.text(0.5, 0.5, f'No {param_name} variations found',
                ha='center', va='center', transform=ax.transAxes)
        ax.set_title(f'Pressure Drop vs {param_name}')
        return
    
    param_vals = results['param_values']
    delta_p_hot = results['delta_p_hot']
    delta_p_cold = results['delta_p_cold']
    
    # Plot hot and cold pressure drops separately
    ax.plot(param_vals, delta_p_hot, 'o-', color='#E74C3C', 
            linewidth=2, markersize=8, label='ΔP_hot')
    ax.plot(param_vals, delta_p_cold, 's-', color='#3498DB',
            linewidth=2, markersize=8, label='ΔP_cold')
    
    # Add constraint lines
    ax.axhline(y=inputs.delta_p_max_hot / 1000, color='#E74C3C', linestyle='--', 
               linewidth=1.5, alpha=0.7, label='ΔP_hot limit')
    ax.axhline(y=inputs.delta_p_max_cold / 1000, color='#3498DB', linestyle='--',
               linewidth=1.5, alpha=0.7, label='ΔP_cold limit')
    
    ax.set_xlabel(param_name, fontsize=12, fontweight='bold')
    ax.set_ylabel('Pressure Drop (kPa)', fontsize=12, fontweight='bold')
    ax.set_title(f'Pressure Drop vs {param_name}', fontsize=14, fontweight='bold')
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)


def plot_parametric_analysis(
    optimal_solution: DesignSolution,
    catalog: List[PlateConfiguration],
    inputs: ThermalInputs,
    save_path: str = '.'
):
    """
    Generate parametric analysis plots for optimal geometry
    
    Creates 6 plots showing how performance varies with Phi, Beta, N_plates:
    1. Heat Duty vs Phi
    2. Heat Duty vs Beta  
    3. Heat Duty vs N_plates
    4. ΔP_total vs Phi
    5. ΔP_total vs Beta
    6. ΔP_total vs N_plates
    
    Args:
        optimal_solution: The optimal design found
        catalog: Full catalog
        inputs: Thermal inputs
        save_path: Directory to save plots
    """
    base_config = optimal_solution.config
    
    print("\n" + "="*80)
    print("PARAMETRIC ANALYSIS FOR OPTIMAL GEOMETRY")
    print("="*80)
    print(f"Base Plate Model: {base_config.ID}")
    print(f"Base Configuration: Beta={base_config.Beta}°, Phi={base_config.Phi}, "
          f"N_plates={base_config.N_plates}, b={base_config.b*1000:.1f}mm")
    print("="*80)
    
    # ===== ANALYZE PHI VARIATIONS =====
    print("\n[1/3] Analyzing Phi variations...")
    phi_variations = filter_variations(catalog, base_config, 'Phi')
    print(f"  Found {len(phi_variations)} Phi variations")
    phi_results = analyze_variations(phi_variations, inputs, 'Phi')
    
    # ===== ANALYZE BETA VARIATIONS =====
    print("[2/3] Analyzing Beta variations...")
    beta_variations = filter_variations(catalog, base_config, 'Beta')
    print(f"  Found {len(beta_variations)} Beta variations")
    beta_results = analyze_variations(beta_variations, inputs, 'Beta')
    
    # ===== ANALYZE N_PLATES VARIATIONS =====
    print("[3/3] Analyzing N_plates variations...")
    nplates_variations = filter_variations(catalog, base_config, 'N_plates')
    print(f"  Found {len(nplates_variations)} N_plates variations")
    nplates_results = analyze_variations(nplates_variations, inputs, 'N_plates')
    
    # ===== GENERATE PLOTS =====
    print("\nGenerating plots...")
    
    # Create summary figure with 2×3 subplots
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    fig.suptitle(f'Parametric Analysis for {base_config.ID}', fontsize=16, fontweight='bold')
    
    # Plot 1: Q_actual vs Phi
    plot_heat_duty_vs_param(phi_results, 'Surface Enlargement', axes[0, 0], inputs.Q_required)
    
    # Plot 2: Q_actual vs Beta
    plot_heat_duty_vs_param(beta_results, 'Chevron Angle', axes[0, 1], inputs.Q_required)
    
    # Plot 3: Q_actual vs N_plates
    plot_heat_duty_vs_param(nplates_results, 'Number of Plates', axes[0, 2], inputs.Q_required)
    
    # Plot 4: ΔP vs Phi
    plot_pressure_drop_vs_param(phi_results, 'Surface Enlargement', axes[1, 0], inputs)
    
    # Plot 5: ΔP vs Beta
    plot_pressure_drop_vs_param(beta_results, 'Chevron Angle', axes[1, 1], inputs)
    
    # Plot 6: ΔP vs N_plates
    plot_pressure_drop_vs_param(nplates_results, 'Number of Plates', axes[1, 2], inputs)
    
    plt.tight_layout()
    
    # Save figure
    filepath = f"{save_path}/parametric_analysis_{base_config.ID}.png"
    plt.savefig(filepath, dpi=300, bbox_inches='tight')
    print(f"\n✓ Saved: {filepath}")
    
    plt.close()
    
    print("\n" + "="*80)
    print("PARAMETRIC ANALYSIS COMPLETE")
    print("="*80)