"""Heat transfer calculations using Kumar correlations"""

from data.kumar_coefficients import get_kumar_coeffs
from data.fluid_properties import HOT_FLUID_PROPERTIES, COLD_FLUID_PROPERTIES

def calculate_reynolds_number(G_c, D_h, mu):
    """
    Calculate Reynolds number
    
    Args:
        G_c: Channel mass velocity (kg/m²s)
        D_h: Hydraulic diameter (m)
        mu: Dynamic viscosity (Pa·s)
    
    Returns:
        float: Reynolds number
    """
    Re = G_c * D_h / mu
    return Re

def calculate_heat_transfer_coefficient(Re, Pr, k, D_h, beta):
    """
    Calculate heat transfer coefficient using Kumar correlation
    
    Args:
        Re: Reynolds number
        Pr: Prandtl number
        k: Thermal conductivity (W/mK)
        D_h: Hydraulic diameter (m)
        beta: Chevron angle (degrees)
    
    Returns:
        float: Heat transfer coefficient h (W/m²K)
    """
    # Get Kumar coefficients
    coeffs = get_kumar_coeffs(beta, Re, coeff_type='heat_transfer')
    Ch = coeffs['Ch']
    n = coeffs['n']
    
    # Calculate Nusselt number
    Nu = Ch * (Re ** n) * (Pr ** (1/3))
    
    # Calculate heat transfer coefficient
    h = Nu * k / D_h
    
    return h

def calculate_overall_U(h_hot, h_cold, R_foul_hot, R_foul_cold, t_plate, k_plate):
    """
    Calculate overall heat transfer coefficient (fouled)
    
    Args:
        h_hot, h_cold: Heat transfer coefficients (W/m²K)
        R_foul_hot, R_foul_cold: Fouling resistances (m²K/W)
        t_plate: Plate thickness (m)
        k_plate: Plate thermal conductivity (W/mK)
    
    Returns:
        float: Overall U (W/m²K)
    """
    # Wall resistance (usually negligible)
    R_wall = t_plate / k_plate
    
    # Total resistance
    R_total = (1/h_hot) + R_foul_hot + R_wall + R_foul_cold + (1/h_cold)
    
    U_f = 1 / R_total
    
    return U_f

def calculate_channel_mass_velocity(m_dot, N_cp, b, L_w):
    """
    Calculate channel mass velocity
    
    Args:
        m_dot: Mass flow rate (kg/s)
        N_cp: Number of channels per pass
        b: Plate spacing (m)
        L_w: Plate width (m)
    
    Returns:
        float: Mass velocity G_c (kg/m²s)
    """
    A_channel = b * L_w
    G_c = m_dot / (N_cp * A_channel)
    
    return G_c