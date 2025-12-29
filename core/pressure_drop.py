# ============================================================================
# FILE: core/pressure_drop.py
# ============================================================================
"""Pressure drop calculations"""

import math
from data.kumar_coefficients import get_kumar_coeffs

def calculate_friction_factor(Re, beta):
    """
    Calculate friction factor using Kumar correlation
    
    Args:
        Re: Reynolds number
        beta: Chevron angle (degrees)
    
    Returns:
        float: Friction factor f
    """
    # Get Kumar coefficients
    coeffs = get_kumar_coeffs(beta, Re, coeff_type='pressure_loss')
    Kp = coeffs['Kp']
    m = coeffs['m']
    
    # Calculate friction factor
    f = Kp / (Re ** m)
    
    return f

def calculate_channel_pressure_drop(f, L_eff, N_p, D_h, G_c, rho_mean):
    """
    Calculate channel pressure drop
    
    Args:
        f: Friction factor
        L_eff: Effective length (= L_v for vertical plates)
        N_p: Number of passes (=1 for single-pass)
        D_h: Hydraulic diameter (m)
        G_c: Channel mass velocity (kg/m²s)
        rho_mean: Mean density (kg/m³)
    
    Returns:
        float: Channel pressure drop (Pa)
    """
    delta_p_channel = 4 * f * (L_eff * N_p / D_h) * (G_c ** 2) / (2 * rho_mean)
    
    return delta_p_channel

def calculate_port_pressure_drop(m_dot, D_p, N_p, rho_mean):
    """
    Calculate port pressure drop
    
    Args:
        m_dot: Total mass flow rate (kg/s)
        D_p: Port diameter (m)
        N_p: Number of passes (=1 for single-pass)
        rho_mean: Mean density (kg/m³)
    
    Returns:
        float: Port pressure drop (Pa)
    """
    # Port mass velocity
    A_port = math.pi * (D_p ** 2) / 4
    G_p = m_dot / A_port
    
    # Port pressure drop
    delta_p_port = 1.4 * N_p * (G_p ** 2) / (2 * rho_mean)
    
    return delta_p_port

def calculate_channel_volumetric_flow_rate(m_dot, N_channels, b, L_w, rho):
    """
    Calculate flow velocity in channels
    
    Args:
        m_dot: Mass flow rate (kg/s)
        N_channels: Number of channels
        b: Plate spacing (m)
        L_w: Plate width (m)
        rho: Density (kg/m³)
    
    Returns:
        float: Velocity (m/s)
    """
    v = m_dot / (rho * N_channels)
    
    return v

def calculate_velocity(m_dot, N_channels, b, L_w, rho):
    """
    Calculate flow velocity in channels
    
    Args:
        m_dot: Mass flow rate (kg/s)
        N_channels: Number of channels
        b: Plate spacing (m)
        L_w: Plate width (m)
        rho: Density (kg/m³)
    
    Returns:
        float: Velocity (m/s)
    """
    A_flow = b * L_w
    v = m_dot / (rho * N_channels * A_flow)
    
    return v