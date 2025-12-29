"""Energy balance calculations"""

import math
from core.data_structures import ThermalInputs
from data.fluid_properties import HOT_FLUID_PROPERTIES, COLD_FLUID_PROPERTIES

def calculate_energy_balance(inputs: ThermalInputs) -> ThermalInputs:
    """
    Calculate hot side mass flow rate from energy balance
    
    Args:
        inputs: ThermalInputs with all temperatures and m_dot_cold
    
    Returns:
        ThermalInputs with m_dot_hot and Q_required calculated
    """
    # Cold side heat duty (known)
    cp_cold = COLD_FLUID_PROPERTIES['cp']
    Q_required = inputs.m_dot_cold * cp_cold * (inputs.T_cold_out - inputs.T_cold_in)
    
    # Hot side mass flow rate (calculated)
    cp_hot = HOT_FLUID_PROPERTIES['cp']
    m_dot_hot = Q_required / (cp_hot * (inputs.T_hot_in - inputs.T_hot_out))
    
    # Update inputs
    inputs.m_dot_hot = m_dot_hot
    inputs.Q_required = Q_required
    
    return inputs

def calculate_LMTD(T_h_in, T_h_out, T_c_in, T_c_out):
    """
    Calculate log mean temperature difference for counterflow
    
    Args:
        T_h_in, T_h_out: Hot side inlet/outlet temps (°C)
        T_c_in, T_c_out: Cold side inlet/outlet temps (°C)
    
    Returns:
        float: LMTD (K)
    """
    delta_T1 = T_h_in - T_c_out
    delta_T2 = T_h_out - T_c_in
    
    if delta_T1 <= 0 or delta_T2 <= 0:
        raise ValueError(f"Invalid temperature differences: ΔT1={delta_T1}, ΔT2={delta_T2}")
    
    if abs(delta_T1 - delta_T2) < 1e-6:
        return delta_T1  # Avoid division by zero
    
    LMTD = (delta_T1 - delta_T2) / math.log(delta_T1 / delta_T2)
    
    return LMTD

