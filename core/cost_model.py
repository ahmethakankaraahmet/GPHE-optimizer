# ============================================================================
# FILE: core/cost_model.py
# ============================================================================
"""Cost calculation functions"""

from data.cost_parameters import (
    COST_PER_PLATE,
    BASE_FRAME_COST,
    FRAME_COST_PER_PLATE,
    GASKET_COST_PER_PLATE,
    NOZZLE_COST_PER_INCH,
    DISCOUNT_RATE,
    ELECTRICITY_COST,
    OPERATING_HOURS_PER_YEAR,
    LIFETIME_YEARS,
    PUMP_EFFICIENCY
)

def calculate_material_cost(N_plates, plate_size, D_p_inches):
    """
    Calculate material cost
    
    Args:
        N_plates: Number of plates
        plate_size: 'small', 'medium', or 'large'
        D_p_inches: Port diameter in inches
    
    Returns:
        float: Material cost ($)
    """
    cost_plates = N_plates * COST_PER_PLATE[plate_size]
    cost_gaskets = N_plates * GASKET_COST_PER_PLATE
    cost_nozzles = 4 * NOZZLE_COST_PER_INCH * D_p_inches
    
    material_cost = cost_plates + BASE_FRAME_COST + FRAME_COST_PER_PLATE * N_plates +cost_gaskets + cost_nozzles
    
    return material_cost

def calculate_operating_cost_npv(delta_p_hot, delta_p_cold, m_dot_hot, m_dot_cold,
                                  rho_hot, rho_cold):
    """
    Calculate NPV of operating cost over lifetime
    
    Args:
        delta_p_hot, delta_p_cold: Pressure drops (Pa)
        m_dot_hot, m_dot_cold: Mass flow rates (kg/s)
        rho_hot, rho_cold: Densities (kg/m³)
    
    Returns:
        float: NPV of operating cost ($)
    """
    # Pumping power (W)
    P_pump_hot = (m_dot_hot * delta_p_hot) / (rho_hot * PUMP_EFFICIENCY)
    P_pump_cold = (m_dot_cold * delta_p_cold) / (rho_cold * PUMP_EFFICIENCY)
    P_pump_total = P_pump_hot + P_pump_cold
    
    # Annual operating cost ($)
    annual_cost = (P_pump_total / 1000) * OPERATING_HOURS_PER_YEAR * ELECTRICITY_COST
    
    # NPV factor
    r = DISCOUNT_RATE
    n = LIFETIME_YEARS
    npv_factor = (1 - (1 + r) ** (-n)) / r
    
    # NPV of operating cost
    npv_operating = annual_cost * npv_factor
    
    return npv_operating

def calculate_total_cost(material_cost, npv_operating):
    """
    Calculate total cost
    
    Returns:
        float: Total cost ($)
    """
    return material_cost + npv_operating