"""Generate output reports - UPDATED FOR REAL DATASET FORMAT"""

import csv
from core.data_structures import DesignSolution, ThermalInputs

def generate_console_report(solution: DesignSolution, inputs: ThermalInputs):
    """Generate console summary report - UPDATED field names"""
    
    config = solution.config
    
    print("\n=== CONFIGURATION ===")
    print(f"Plate Model ID: {config.ID}")
    print(f"Size: {config.Size.capitalize()}")
    print(f"Dimensions: {config.L_w}m (W) × {config.L_v}m (V)")
    print(f"Chevron angle (Beta): {config.Beta}°")
    print(f"Plate spacing (b): {config.b*1000:.1f} mm")
    print(f"Enlargement factor (Phi): {config.Phi:.2f}")
    print(f"Port diameter (Dp): {config.Dp*1000:.1f} mm")
    print(f"Plate thickness (t): {config.t*1000:.2f} mm")
    print(f"Number of plates: {solution.N_plates} (odd)")
    print(f"Single plate area: {config.A_per_plate:.4f} m²")
    
    # === PERFORMANCE ===
    print("\n=== PERFORMANCE ===")
    print(f"Heat Duty:")
    print(f"  Required: {inputs.Q_required/1000:.1f} kW")
    print(f"  Actual:   {solution.Q_actual/1000:.1f} kW")
    print(f"  Ratio:    {solution.heat_duty_ratio:.3f} ({solution.heat_duty_ratio*100:.1f}%)")
    
    print(f"\nTotal Cost: ${solution.cost_total:,.2f}")
    print(f"  Material Cost:     ${solution.cost_material:,.2f} ({solution.cost_material/solution.cost_total*100:.1f}%)")
    print(f"  Operating NPV:     ${solution.cost_operating_npv:,.2f} ({solution.cost_operating_npv/solution.cost_total*100:.1f}%)")
    
    print(f"\nHeat Transfer Area:")
    print(f"  Required (A_req):  {solution.A_required:.3f} m²")
    print(f"  Actual (A_total):  {solution.area_total:.3f} m²")
    print(f"  Over-Surface (OS): {solution.OS:.1f}%")
    
    print(f"\nHeat Transfer Coefficients:")
    print(f"  Clean U (U_c):     {solution.U_c:.0f} W/m²K")
    print(f"  Fouled U (U_f):    {solution.U_f:.0f} W/m²K")
    print(f"  h_hot:             {solution.h_hot:.0f} W/m²K")
    print(f"  h_cold:            {solution.h_cold:.0f} W/m²K")
    
    print(f"\nFouling Parameters:")
    print(f"  Total Fouling Resistance (R_ft): {solution.R_ft:.6f} m²K/W")
    print(f"  Cleanliness Factor (CF):         {solution.CF:.3f} ({solution.CF*100:.1f}%)")
    
    print(f"\nThermal Performance:")
    print(f"  LMTD: {solution.LMTD:.2f} K")
    print(f"  NTU:  {solution.NTU:.2f}")
    

    
    print("\n=== PRESSURE DROPS ===")
    print(f"Hot side:")
    print(f"  Total: {solution.delta_p_hot/1000:.1f} kPa {'✓' if solution.delta_p_hot <= inputs.delta_p_max_hot else '✗'} (limit: {inputs.delta_p_max_hot/1000:.0f} kPa)")
    print(f"  Channel: {solution.delta_p_hot_channel/1000:.1f} kPa ({solution.delta_p_hot_channel/solution.delta_p_hot*100:.0f}%)")
    print(f"  Port: {solution.delta_p_hot_port/1000:.1f} kPa ({solution.delta_p_hot_port/solution.delta_p_hot*100:.0f}%)")
    
    print(f"Cold side:")
    print(f"  Total: {solution.delta_p_cold/1000:.1f} kPa {'✓' if solution.delta_p_cold <= inputs.delta_p_max_cold else '✗'} (limit: {inputs.delta_p_max_cold/1000:.0f} kPa)")
    print(f"  Channel: {solution.delta_p_cold_channel/1000:.1f} kPa ({solution.delta_p_cold_channel/solution.delta_p_cold*100:.0f}%)")
    print(f"  Port: {solution.delta_p_cold_port/1000:.1f} kPa ({solution.delta_p_cold_port/solution.delta_p_cold*100:.0f}%)")
    
    print("\n=== FLOW PARAMETERS ===")
    print(f"Volumetric Flow Rate:")
    print(f"  Hot: {solution.q_hot:.8f} m^3/s {'✓' if 0.05/3600 <= solution.q_hot <= 12.5/3600 else '✗'} (range: 0.05-12.5 m^3/h)")
    print(f"  Cold: {solution.q_cold:.8f} m^3/s {'✓' if 0.05/3600 <= solution.q_cold <=  12.5/3600 else '✗'} (range: 0.05-12.5 m^3/h)")

    print(f"Velocity:")
    print(f"  Hot: {solution.v_hot:.8f} m/s")
    print(f"  Cold: {solution.v_cold:.8f} m/s")
    
    
    print(f"Reynolds numbers:")
    print(f"  Hot: {solution.Re_hot:.0f}")
    print(f"  Cold: {solution.Re_cold:.0f}")
    
    print("\n=== FEASIBILITY ===")
    print(f"Status: {'✓ FEASIBLE' if solution.feasible else '✗ INFEASIBLE'}")
    
    if solution.violations:
        print("\nConstraint violations:")
        for violation in solution.violations:
            print(f"  • {violation}")

def export_to_csv(solution: DesignSolution, inputs: ThermalInputs, filename: str):
    """Export solution to CSV file - UPDATED field names, removed P_c"""
    
    data = [
        ['PARAMETER', 'VALUE', 'UNIT'],
        ['', '', ''],
        ['=== INPUT ===', '', ''],
        ['T_hot_in', inputs.T_hot_in, '°C'],
        ['T_hot_out', inputs.T_hot_out, '°C'],
        ['T_cold_in', inputs.T_cold_in, '°C'],
        ['T_cold_out', inputs.T_cold_out, '°C'],
        ['m_dot_cold', inputs.m_dot_cold, 'kg/s'],
        ['m_dot_hot', inputs.m_dot_hot, 'kg/s'],
        ['Q_required', inputs.Q_required/1000, 'kW'],
        ['delta_p_max_hot', inputs.delta_p_max_hot/1000, 'kPa'],
        ['delta_p_max_cold', inputs.delta_p_max_cold/1000, 'kPa'],
        ['', '', ''],
        ['=== CONFIGURATION ===', '', ''],
        ['ID', solution.config.ID, ''],
        ['Size', solution.config.Size, ''],
        ['L_v', solution.config.L_v, 'm'],
        ['L_w', solution.config.L_w, 'm'],
        ['Beta', solution.config.Beta, 'deg'],
        ['b', solution.config.b*1000, 'mm'],
        ['Phi', solution.config.Phi, ''],
        ['Dp', solution.config.Dp*1000, 'mm'],
        ['t', solution.config.t*1000, 'mm'],
        ['D_h', solution.config.D_h*1000, 'mm'],
        ['N_plates', solution.N_plates, ''],
        ['A_per_plate', solution.config.A_per_plate, 'm²'],
        ['', '', ''],

        # === PERFORMANCE ===
        ["PERFORMANCE", ""],
        ["Q_actual", f"{solution.Q_actual:.2f}", "W"],
        ["heat_duty_ratio", f"{solution.heat_duty_ratio:.4f}", ""],
        ["cost_total", f"{solution.cost_total:.2f}", "$"],
        ["cost_material", f"{solution.cost_material:.2f}", "$"],
        ["cost_operating_npv", f"{solution.cost_operating_npv:.2f}", "$"],
        ["A_required", f"{solution.A_required:.4f}", "m²"],
        ["A_total", f"{solution.area_total:.4f}", "m²"],
        ["OS", f"{solution.OS:.4f}", "%"],
        ["U_c", f"{solution.U_c:.2f}", "W/m²K"],
        ["U_f", f"{solution.U_f:.2f}", "W/m²K"],
        ["R_ft", f"{solution.R_ft:.8f}", "m²K/W"],
        ["CF", f"{solution.CF:.4f}", ""],
        ["h_hot", f"{solution.h_hot:.2f}", "W/m²K"],
        ["h_cold", f"{solution.h_cold:.2f}", "W/m²K"],
        ["LMTD", f"{solution.LMTD:.4f}", "K"],
        ["NTU", f"{solution.NTU:.4f}", ""],
        ['', '', ''],

        ['=== PRESSURE DROPS ===', '', ''],
        ['delta_p_hot', solution.delta_p_hot/1000, 'kPa'],
        ['delta_p_hot_channel', solution.delta_p_hot_channel/1000, 'kPa'],
        ['delta_p_hot_port', solution.delta_p_hot_port/1000, 'kPa'],
        ['delta_p_cold', solution.delta_p_cold/1000, 'kPa'],
        ['delta_p_cold_channel', solution.delta_p_cold_channel/1000, 'kPa'],
        ['delta_p_cold_port', solution.delta_p_cold_port/1000, 'kPa'],
        ['', '', ''],
        ['=== FLOW PARAMETERS ===', '', ''],
        ['v_hot', solution.q_hot, 'm/s'],
        ['v_cold', solution.q_cold, 'm/s'],
        ['Re_hot', solution.Re_hot, ''],
        ['Re_cold', solution.Re_cold, ''],
        ['', '', ''],
        ['=== FEASIBILITY ===', '', ''],
        ['feasible', solution.feasible, 'bool'],
    ]
    
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(data)
    
    print(f"\n✓ Results exported to {filename}")