# data/fluid_properties.py
"""Fixed fluid property tables"""

HOT_FLUID_PROPERTIES = {
    'name': 'PG25',
    'cp': 3985,              # J/kgK @ T_mean
    'k': 0.495,              # W/mK @ T_mean
    'mu': 1.08e-3,           # Pa·s @ T_mean
    'Pr': 8.69,              # Calculated
    'rho_mean': 1005.5,      # kg/m³ @ T_mean
    'rho_inlet': 1001.2,     # kg/m³ @ 60°C
    'rho_outlet': 1009.8,    # kg/m³ @ 45°C
}

COLD_FLUID_PROPERTIES = {
    'name': 'Water',
    'cp': 4180,              # J/kgK @ T_mean
    'k': 0.640,              # W/mK @ T_mean
    'mu': 5.77e-4,           # Pa·s @ T_mean
    'Pr': 3.77,              # Calculated
    'rho_mean': 988.8,       # kg/m³ @ T_mean
    'rho_inlet': 992.2,      # kg/m³ @ 40°C
    'rho_outlet': 985.7,     # kg/m³ @ 55°C
}