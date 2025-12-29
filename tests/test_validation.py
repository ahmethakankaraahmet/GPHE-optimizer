# tests/test_validation.py
"""Validate against Problem 11.2 from lecture notes"""

import pytest
from core.data_structures import ThermalInputs, PlateConfiguration
from core.energy_balance import calculate_energy_balance
from core.design_evaluator import evaluate_design

def test_problem_11_2():
    """
    Validate against Problem 11.2 from ME 421 lecture notes
    
    Given:
        T_hot_in = 90°C
        T_hot_out = 75°C (to be calculated)
        T_cold_in = 15°C
        T_cold_out = 45°C
        m_dot_cold = 6 kg/s
        m_dot_hot = 12 kg/s (to be calculated)
        
        Configuration:
        L_v = 1.6 m
        L_w = 0.5 m
        b = 6 mm = 0.006 m
        phi = 1.17
        beta = 50°
        D_p = 0.15 m
        t = 0.6 mm
        
    Expected (from worked solution):
        N_plates ≈ 7 (approximation in problem)
        h_hot ≈ 19,323 W/m²K
        h_cold ≈ 9,223 W/m²K
        U_f ≈ 2,975 W/m²K
        A_e ≈ 6.75 m² (for 7 plates)
    """
    # Inputs
    inputs = ThermalInputs(
        T_hot_in=90,
        T_hot_out=75,
        T_cold_in=15,
        T_cold_out=45,
        m_dot_cold=6,
        delta_p_max_hot=100e3,  # Generous limits for validation
        delta_p_max_cold=100e3,
    )
    
    inputs = calculate_energy_balance(inputs)
    
    # Check calculated m_dot_hot
    assert abs(inputs.m_dot_hot - 12) < 0.5, f"m_dot_hot should be ~12 kg/s, got {inputs.m_dot_hot}"
    
    # Configuration
    config = PlateConfiguration(
        config_id=999,
        plate_size='custom',
        L_w=0.5,
        L_v=1.6,
        beta=50,
        b=0.006,
        P_c=0.008,  # Assumed
        phi=1.17,
        D_p=0.15,
        t=0.0006,
    )
    
    # Evaluate
    solution = evaluate_design(config, inputs)
    
    # Validate results (within 10% tolerance due to different approaches)
    assert solution.convergence, "Solution should converge"
    
    # Heat transfer coefficients
    assert 17000 < solution.h_hot < 22000, f"h_hot should be ~19,323 W/m²K, got {solution.h_hot}"
    assert 8000 < solution.h_cold < 11000, f"h_cold should be ~9,223 W/m²K, got {solution.h_cold}"
    
    # Overall U
    assert 2500 < solution.U_f < 3500, f"U_f should be ~2,975 W/m²K, got {solution.U_f}"
    
    print("\n✓ Validation against Problem 11.2 PASSED")
    print(f"  h_hot: {solution.h_hot:.0f} W/m²K (expected ~19,323)")
    print(f"  h_cold: {solution.h_cold:.0f} W/m²K (expected ~9,223)")
    print(f"  U_f: {solution.U_f:.0f} W/m²K (expected ~2,975)")
    print(f"  N_plates: {solution.N_plates} (expected ~7)")