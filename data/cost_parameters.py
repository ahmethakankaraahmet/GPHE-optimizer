# data/cost_parameters.py
"""Fixed cost parameters"""

# Material costs
COST_PER_PLATE = {
    'small': 50,      # $
    'medium': 100,    # $
    'large': 200,     # $
}

BASE_FRAME_COST = 2000         # $
GASKET_COST_PER_PLATE = 30     # $
NOZZLE_COST_PER_INCH = 100     # $ per inch diameter

# Operating cost parameters (all fixed)
DISCOUNT_RATE = 0.08           # 8% annual
ELECTRICITY_COST = 0.10        # $/kWh
OPERATING_HOURS_PER_YEAR = 8000  # hrs/year
LIFETIME_YEARS = 15            # years
PUMP_EFFICIENCY = 0.75         # 75%

# Plate material
K_PLATE_TITANIUM = 20.0        # W/mK