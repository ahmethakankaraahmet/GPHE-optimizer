"""Main entry point for GPHE optimizer - UPDATED FOR REAL DATASET FORMAT"""

from data.catalog_generator import generate_synthetic_catalog, load_catalog_csv, save_catalog_csv
from core.data_structures import ThermalInputs
from core.energy_balance import calculate_energy_balance
from utils.validators import validate_thermal_inputs
from optimization.multi_mode import (
    optimize_mode_1_min_cost,
    optimize_mode_2_lexicographic,
    optimize_mode_3_weighted
)
from analysis.sensitivity import perform_sensitivity_analysis
from analysis.parametric_plots import plot_parametric_analysis  # NEW!
from output.report_generator import generate_console_report, export_to_csv

def main():
    """Main optimization workflow - UPDATED"""
    
    print("=" * 80)
    print("GPHE OPTIMIZER - PHASE 1 (UPDATED FORMAT)")
    print("=" * 80)
    
    # ===== LOAD CATALOG =====
    print("\n" + "=" * 80)
    print("CATALOG SELECTION")
    print("=" * 80)
    print("1. Generate synthetic catalog (~5,000+ configs)")
    print("2. Load real manufacturer catalog from CSV")
    print("3. Load previously saved catalog")
    
    catalog_choice = input("\nSelect catalog source [1/2/3]: ").strip() or "1"
    
    if catalog_choice == "1":
        print("\nGenerating synthetic catalog...")
        catalog = generate_synthetic_catalog()
        
        # Option to save
        save_choice = input("\nSave synthetic catalog to CSV? [Y/n]: ").lower()
        if save_choice != 'n':
            save_catalog_csv(catalog, 'synthetic_catalog.csv')
    
    elif catalog_choice == "2":
        # Load real manufacturer data
        filename = input("\nEnter CSV filename [MANUFACTURER_CATALOG.csv]: ").strip()
        if not filename:
            filename = "MANUFACTURER_CATALOG.csv"
        
        print(f"\nLoading real catalog from {filename}...")
        catalog = load_catalog_csv(filename)
    
    elif catalog_choice == "3":
        filename = input("\nEnter CSV filename [synthetic_catalog.csv]: ").strip() or "synthetic_catalog.csv"
        print(f"\nLoading catalog from {filename}...")
        catalog = load_catalog_csv(filename)
    
    else:
        print("Invalid choice, using synthetic catalog")
        catalog = generate_synthetic_catalog()
    
    print(f"\n✓ Loaded {len(catalog)} configurations")
    
    # ===== GET USER INPUTS =====
    print("\n" + "=" * 80)
    print("THERMAL SPECIFICATIONS")
    print("=" * 80)
    
    inputs = ThermalInputs(
        T_hot_in=float(input("Hot inlet temperature (°C) [60]: ") or 60),
        T_hot_out=float(input("Hot outlet temperature (°C) [45]: ") or 45),
        T_cold_in=float(input("Cold inlet temperature (°C) [40]: ") or 40),
        T_cold_out=float(input("Cold outlet temperature (°C) [55]: ") or 55),
        m_dot_cold=float(input("Cold mass flow rate (kg/s) [0.6312]: ") or 0.6312),
        delta_p_max_hot=float(input("Max hot side pressure drop (Pa) [50000]: ") or 50000),
        delta_p_max_cold=float(input("Max cold side pressure drop (Pa) [50000]: ") or 50000),
    )
    
    # Validate inputs
    try:
        validate_thermal_inputs(inputs)
    except ValueError as e:
        print(f"\n❌ INPUT ERROR: {e}")
        return
    
    # Calculate energy balance
    inputs = calculate_energy_balance(inputs)
    print(f"\n✓ Energy balance calculated:")
    print(f"  Hot mass flow rate: {inputs.m_dot_hot:.3f} kg/s")
    print(f"  Required heat duty: {inputs.Q_required/1000:.1f} kW")
    
    # ===== SELECT MODE =====
    print("\n" + "=" * 80)
    print("OPTIMIZATION MODE")
    print("=" * 80)
    print("1. Minimum cost (recommended)")
    print("2. Cost-first, then compactness (lexicographic)")
    print("3. Custom cost-area trade-off (weighted)")
    
    mode = int(input("\nSelect mode [1/2/3]: ") or 1)
    
    # ===== OPTIMIZE =====
    if mode == 1:
        best, all_feasible = optimize_mode_1_min_cost(catalog, inputs)
    
    elif mode == 2:
        tolerance = float(input("Cost tolerance above minimum (%) [10]: ") or 10) / 100
        best, all_feasible = optimize_mode_2_lexicographic(catalog, inputs, tolerance)
    
    elif mode == 3:
        # Get baseline for default lambda
        baseline, all_feasible = optimize_mode_1_min_cost(catalog, inputs)
        lambda_default = baseline.cost_total / baseline.area_total
        
        lambda_area = float(input(f"Area weight ($/m²) [{lambda_default:.0f}]: ") or lambda_default)
        best, all_feasible = optimize_mode_3_weighted(catalog, inputs, lambda_area)
    
    else:
        print("Invalid mode")
        return
    
    # ===== RESULTS =====
    print("\n" + "=" * 80)
    print("OPTIMIZATION RESULTS")
    print("=" * 80)
    
    generate_console_report(best, inputs)

    # ===== PARAMETRIC PLOTS =====
    run_parametric = input("\nGenerate parametric plots? [Y/n]: ").lower() != 'n'

    if run_parametric:
        try:
            plot_parametric_analysis(best, catalog, inputs, save_path='.')
        except Exception as e:
            print(f"\n✗ Error: {e}")
        
    # ===== SENSITIVITY ANALYSIS =====
    run_sensitivity = input("\nRun sensitivity analysis? [Y/n]: ").lower() != 'n'
    
    if run_sensitivity:
        sensitivity_results = perform_sensitivity_analysis(best, inputs)
    
    # ===== EXPORT =====
    export = input("\nExport results to CSV? [Y/n]: ").lower() != 'n'
    
    if export:
        filename = input("Filename [results.csv]: ") or "results.csv"
        export_to_csv(best, inputs, filename)
    
    print("\n" + "=" * 80)
    print("OPTIMIZATION COMPLETE")
    print("=" * 80)
    print(f"\nBest configuration: {best.config.ID} ({best.config.Size})")
    print(f"Total cost: ${best.cost_total:,.0f}")
    print(f"Heat transfer area: {best.area_total:.2f} m²")
    print(f"Feasible: {'✓ YES' if best.feasible else '✗ NO'}")

if __name__ == "__main__":
    main()