# data/cost_parameters.py
"""Fixed cost parameters"""

# Material costs
COST_PER_PLATE = {
    'small': 100,      # $
    'medium': 160,    # $
    'large': 280,     # $
}

BASE_FRAME_COST = 4500         # $
# Extra cost per plate for tightening bolts, assembly, etc.
FRAME_COST_PER_PLATE = 5   # $ / plate
GASKET_COST_PER_PLATE = 20     # $
NOZZLE_COST_PER_INCH = 120     # $ per inch diameter

# Operating cost parameters (all fixed)
DISCOUNT_RATE = 0.08           # 8% annual
ELECTRICITY_COST = 0.12       # $/kWh
OPERATING_HOURS_PER_YEAR = 8760  # hrs/year
LIFETIME_YEARS = 15            # years
PUMP_EFFICIENCY = 0.70         # 70%

# Plate material
K_PLATE_TITANIUM = 20.0        # W/mK