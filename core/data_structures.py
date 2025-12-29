"""Core data structures for GPHE optimizer - UPDATED FOR REAL DATASET FORMAT"""

from dataclasses import dataclass, field
from typing import Optional

@dataclass
class ThermalInputs:
    """User-provided thermal specifications"""
    T_hot_in: float        # °C
    T_hot_out: float       # °C
    T_cold_in: float       # °C
    T_cold_out: float      # °C
    m_dot_cold: float      # kg/s
    
    # Constraints
    delta_p_max_hot: float    # Pa
    delta_p_max_cold: float   # Pa
    
    # Calculated (not user input)
    m_dot_hot: Optional[float] = None  # Calculated from energy balance
    Q_required: Optional[float] = None  # Heat duty

@dataclass
class PlateConfiguration:
    """Single plate configuration from catalog - MATCHES REAL DATASET FORMAT"""
    # Identification (UPDATED)
    ID: str               # Plate model ID (e.g., 'T2B', 'T20', 'TL35B')
    Size: str             # 'small', 'medium', 'large'
    
    # Geometry (UPDATED NAMES TO MATCH CSV)
    L_v: float            # Plate vertical distance (m) - was L_v
    L_w: float            # Plate width (m) - was L_w
    Beta: float           # Chevron angle (degrees) - was beta
    b: float              # Plate spacing (m)
    Phi: float            # Enlargement factor - was phi
    Dp: float             # Port diameter (m) - was D_p, NOW IN METERS
    N_plates: int         # Number of plates (odd number)
    t: float              # Plate thickness (m)
    
    # Area (optional - can be pre-calculated or computed)
    Area: Optional[float] = None  # Single plate area (m²) - pre-calculated in real data
    
    # Derived geometry (calculated in __post_init__)
    D_h: Optional[float] = None      # Hydraulic diameter (m)
    D_e: Optional[float] = None      # Equivalent diameter (m)
    A_per_plate: Optional[float] = None  # Area per plate (m²) - calculated if not provided
    A_total: Optional[float] = None      # Total effective area (m²)
    
    def __post_init__(self):
        """Calculate derived geometry"""
        self.D_h = 2 * self.b / self.Phi
        self.D_e = 2 * self.b
        self.L_ef = self.L_v + self.D_h 
        
        # Use pre-calculated Area if available, otherwise calculate
        if self.Area is not None:
            self.A_per_plate = self.Area
        else:
            self.A_per_plate = self.L_w * self.L_v * self.Phi
        
        # Calculate total effective area
        if self.N_plates is not None:
            N_effective = self.N_plates - 2  # Exclude end plates
            self.A_total = N_effective * self.A_per_plate

@dataclass
class DesignSolution:
    """Complete design solution with all calculated parameters"""
    # Configuration
    config: PlateConfiguration
    N_plates: int          # Total number of plates (from config, odd)
    
    # Performance
    cost_total: float      # Total cost ($)
    cost_material: float   # Material cost ($)
    cost_operating_npv: float  # NPV of operating cost ($)
    area_total: float      # Total heat transfer area (m²)
    
    # Thermal-hydraulic
    Q_actual: float        # Actual heat duty (W)
    Q_required: float      # Required heat duty (W)
    heat_duty_ratio: float # Q_actual / Q_required (should be >= 0.95)
    U_f: float            # Overall heat transfer coefficient (W/m²K)
    h_hot: float          # Hot side heat transfer coeff (W/m²K)
    h_cold: float         # Cold side heat transfer coeff (W/m²K)
    LMTD: float           # Log mean temperature difference (K)
    NTU: float            # Number of transfer units
    
    # NEW: Fouling-related parameters
    U_c: float            # Clean overall heat transfer coefficient (W/m²K)
    R_ft: float           # Total fouling resistance (m²K/W)
    CF: float             # Cleanliness Factor (U_f / U_c)
    OS: float             # Over-Surface factor (percent, %)
    A_required: float     # Minimum required area (m²)

    # Pressure drops
    delta_p_hot: float     # Hot side total pressure drop (Pa)
    delta_p_cold: float    # Cold side total pressure drop (Pa)
    delta_p_hot_channel: float   # Hot side channel ΔP (Pa)
    delta_p_hot_port: float      # Hot side port ΔP (Pa)
    delta_p_cold_channel: float  # Cold side channel ΔP (Pa)
    delta_p_cold_port: float     # Cold side port ΔP (Pa)
    
    # Flow parameters
    q_hot: float          # Hot side VFR (m^3/s)
    q_cold: float         # Cold side VFR (m^3/s)
    v_hot: float          # Hot side velocity (m/s)
    v_cold: float         # Cold side velocity (m/s)
    Re_hot: float         # Hot side Reynolds number
    Re_cold: float        # Cold side Reynolds number
    
    # Feasibility
    feasible: bool        # All constraints satisfied?
    
    # Constraint violations (if any)
    violations: list = field(default_factory=list)

@dataclass
class SensitivityResult:
    """Result of sensitivity analysis"""
    parameter: str
    variation: str        # e.g., "-10%", "+5°C"
    cost_change_pct: float
    area_change_pct: float
    still_feasible: bool
    violation_reason: Optional[str] = None