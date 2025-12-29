"""Input validation functions"""

from core.data_structures import ThermalInputs

def validate_thermal_inputs(inputs: ThermalInputs) -> None:
    """
    Validate thermal inputs for physical consistency
    
    Raises:
        ValueError: If inputs are invalid
    """
    # Check positive values
    if inputs.m_dot_cold <= 0:
        raise ValueError(f"Cold mass flow rate must be positive: {inputs.m_dot_cold}")
    
    if inputs.delta_p_max_hot <= 0 or inputs.delta_p_max_cold <= 0:
        raise ValueError("Pressure drop limits must be positive")
    
    # Temperature checks
    if inputs.T_hot_in <= inputs.T_hot_out:
        raise ValueError(
            f"Hot side must cool down: T_hot_in ({inputs.T_hot_in}°C) "
            f"must be > T_hot_out ({inputs.T_hot_out}°C)"
        )
    
    if inputs.T_cold_out <= inputs.T_cold_in:
        raise ValueError(
            f"Cold side must heat up: T_cold_out ({inputs.T_cold_out}°C) "
            f"must be > T_cold_in ({inputs.T_cold_in}°C)"
        )
    
    # Temperature cross check
    if inputs.T_hot_in <= inputs.T_cold_out:
        raise ValueError(
            f"Temperature cross: T_hot_in ({inputs.T_hot_in}°C) "
            f"must be > T_cold_out ({inputs.T_cold_out}°C)"
        )
    
    if inputs.T_hot_out <= inputs.T_cold_in:
        raise ValueError(
            f"Temperature cross: T_hot_out ({inputs.T_hot_out}°C) "
            f"must be > T_cold_in ({inputs.T_cold_in}°C)"
        )
    
    # Temperature approach
    delta_T1 = inputs.T_hot_in - inputs.T_cold_out
    delta_T2 = inputs.T_hot_out - inputs.T_cold_in
    min_approach = min(delta_T1, delta_T2)
    
    if min_approach < 2.0:
        raise ValueError(
            f"Temperature approach too small: {min_approach:.1f}°C < 2°C minimum"
        )
