# data/kumar_coefficients.py
"""Kumar correlation coefficients from Table 11.6"""

KUMAR_COEFFICIENTS = {
    # Beta = 30 degrees
    30: {
        'heat_transfer': {
            (0, 10): {'Ch': 0.718, 'n': 0.349},
            (10, float('inf')): {'Ch': 0.348, 'n': 0.663},
        },
        'pressure_loss': {
            (0, 10): {'Kp': 50.000, 'm': 1.000},
            (10, 100): {'Kp': 19.400, 'm': 0.589},
            (100, float('inf')): {'Kp': 2.990, 'm': 0.183},
        }
    },
    # Beta = 45 degrees
    45: {
        'heat_transfer': {
            (0, 10): {'Ch': 0.718, 'n': 0.349},
            (10, 100): {'Ch': 0.400, 'n': 0.598},
            (100, float('inf')): {'Ch': 0.300, 'n': 0.663},
        },
        'pressure_loss': {
            (0, 10): {'Kp': 47.000, 'm': 1.000},
            (10, 300): {'Kp': 18.290, 'm': 0.652},
            (300, float('inf')): {'Kp': 1.441, 'm': 0.206},
        }
    },
    # Beta = 50 degrees
    50: {
        'heat_transfer': {
            (0, 20): {'Ch': 0.630, 'n': 0.333},
            (20, 300): {'Ch': 0.291, 'n': 0.591},
            (300, float('inf')): {'Ch': 0.130, 'n': 0.732},
        },
        'pressure_loss': {
            (0, 20): {'Kp': 34.000, 'm': 1.000},
            (20, 300): {'Kp': 11.250, 'm': 0.631},
            (300, float('inf')): {'Kp': 0.772, 'm': 0.161},
        }
    },
    # Beta = 60 degrees
    60: {
        'heat_transfer': {
            (0, 20): {'Ch': 0.562, 'n': 0.326},
            (20, 400): {'Ch': 0.306, 'n': 0.529},
            (400, float('inf')): {'Ch': 0.108, 'n': 0.703},
        },
        'pressure_loss': {
            (0, 40): {'Kp': 24.000, 'm': 1.000},
            (40, 400): {'Kp': 3.240, 'm': 0.457},
            (400, float('inf')): {'Kp': 0.760, 'm': 0.215},
        }
    },
    # Beta = 65 degrees
    65: {
        'heat_transfer': {
            (0, 20): {'Ch': 0.562, 'n': 0.326},
            (20, 500): {'Ch': 0.331, 'n': 0.503},
            (500, float('inf')): {'Ch': 0.087, 'n': 0.718},
        },
        'pressure_loss': {
            (0, 50): {'Kp': 24.000, 'm': 1.000},
            (50, 500): {'Kp': 2.800, 'm': 0.451},
            (500, float('inf')): {'Kp': 0.639, 'm': 0.213},
        }
    },
}

def get_kumar_coeffs(beta, Re, coeff_type='heat_transfer'):
    """
    Get Kumar coefficients for given beta and Reynolds number
    
    Args:
        beta: Chevron angle in degrees (30, 45, 50, 60, 65)
        Re: Reynolds number
        coeff_type: 'heat_transfer' or 'pressure_loss'
    
    Returns:
        dict: Coefficients (Ch, n) or (Kp, m)
    """
    if beta not in KUMAR_COEFFICIENTS:
        raise ValueError(f"Beta {beta} not in database. Available: {list(KUMAR_COEFFICIENTS.keys())}")
    
    ranges = KUMAR_COEFFICIENTS[beta][coeff_type]
    
    for (Re_min, Re_max), coeffs in ranges.items():
        if Re_min <= Re < Re_max:
            return coeffs
    
    raise ValueError(f"Reynolds number {Re} out of range for beta={beta}")