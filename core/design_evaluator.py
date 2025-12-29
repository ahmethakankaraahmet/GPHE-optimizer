"""Complete design evaluation - UPDATED FOR REAL DATASET FORMAT"""

from core.data_structures import PlateConfiguration, ThermalInputs, DesignSolution
from core.energy_balance import calculate_LMTD
from core.heat_transfer import (
    calculate_channel_mass_velocity,
    calculate_reynolds_number,
    calculate_heat_transfer_coefficient,
    calculate_overall_U
)
from core.pressure_drop import (
    calculate_friction_factor,
    calculate_channel_pressure_drop,
    calculate_port_pressure_drop,
    calculate_channel_volumetric_flow_rate,
    calculate_velocity
)
from core.cost_model import (
    calculate_material_cost,
    calculate_operating_cost_npv,
    calculate_total_cost
)
from data.fluid_properties import HOT_FLUID_PROPERTIES, COLD_FLUID_PROPERTIES
from data.fouling_factors import R_FOUL
from data.cost_parameters import K_PLATE_TITANIUM

# Constraint limits
Q_MIN = 0.05/3600 # m^3/s
Q_MAX = 12.5/3600  # m^3/s
RE_MIN = 400  # Minimum Reynolds to avoid deep laminar
HEAT_DUTY_TOLERANCE = 1.2  # Q_actual must be >= 120% of Q_required

def evaluate_design(config: PlateConfiguration, inputs: ThermalInputs) -> DesignSolution:
    """
    Complete evaluation of a design (DIRECT - NO ITERATION)
    UPDATED: Uses new field names (Beta, Phi, Dp, etc.)
    
    Args:
        config: Plate configuration (includes N_plates)
        inputs: Thermal inputs (with m_dot_hot already calculated)
    
    Returns:
        DesignSolution: Complete solution with all parameters
    """
    violations = []
    
    # Get fluid properties
    cp_hot = HOT_FLUID_PROPERTIES['cp']
    cp_cold = COLD_FLUID_PROPERTIES['cp']
    k_hot = HOT_FLUID_PROPERTIES['k']
    k_cold = COLD_FLUID_PROPERTIES['k']
    mu_hot = HOT_FLUID_PROPERTIES['mu']
    mu_cold = COLD_FLUID_PROPERTIES['mu']
    Pr_hot = HOT_FLUID_PROPERTIES['Pr']
    Pr_cold = COLD_FLUID_PROPERTIES['Pr']
    rho_hot_mean = HOT_FLUID_PROPERTIES['rho_mean']
    rho_cold_mean = COLD_FLUID_PROPERTIES['rho_mean']
    
    # ===== N_PLATES (already known from config) =====
    N_plates = config.N_plates
    
    # ===== FLOW DISTRIBUTION =====
    N_channels = (N_plates - 1) // 2
    N_cp = N_channels  # Single pass
    N_p = 1  # Single pass
    
    # ===== MASS VELOCITIES =====
    G_c_hot = calculate_channel_mass_velocity(
        inputs.m_dot_hot, N_cp, config.b, config.L_w
    )
    G_c_cold = calculate_channel_mass_velocity(
        inputs.m_dot_cold, N_cp, config.b, config.L_w
    )
    
    # ===== REYNOLDS NUMBERS =====
    Re_hot = calculate_reynolds_number(G_c_hot, config.D_h, mu_hot)
    Re_cold = calculate_reynolds_number(G_c_cold, config.D_h, mu_cold)
    
    # Check Reynolds constraint
#    if Re_hot < RE_MIN:
#        violations.append(f"Re_hot ({Re_hot:.0f}) < {RE_MIN}")
#    if Re_cold < RE_MIN:
#        violations.append(f"Re_cold ({Re_cold:.0f}) < {RE_MIN}")
    
    # ===== HEAT TRANSFER COEFFICIENTS =====
    # UPDATED: Use config.Beta instead of config.beta
    h_hot = calculate_heat_transfer_coefficient(
        Re_hot, Pr_hot, k_hot, config.D_h, config.Beta
    )
    h_cold = calculate_heat_transfer_coefficient(
        Re_cold, Pr_cold, k_cold, config.D_h, config.Beta
    )
    
    # ===== OVERALL U =====
    U_f = calculate_overall_U(
        h_hot, h_cold, R_FOUL, R_FOUL, config.t, K_PLATE_TITANIUM
    )
    
    # ===== OVERALL U (CLEAN) - NEW! =====
    # Calculate U_c without fouling resistances (R_foul = 0)
    U_c = calculate_overall_U(
        h_hot, h_cold, 0.0, 0.0, config.t, K_PLATE_TITANIUM
    )

    # ===== HEAT TRANSFER AREA =====
    N_e = N_plates - 2
    A_effective = N_e * config.A_per_plate
    
    # ===== LMTD & NTU =====
    LMTD = calculate_LMTD(
        inputs.T_hot_in, inputs.T_hot_out,
        inputs.T_cold_in, inputs.T_cold_out
    )
    
    # Actual heat duty provided by this configuration
    Q_actual = U_f * A_effective * LMTD
    
    # Heat duty ratio
    heat_duty_ratio = Q_actual / inputs.Q_required
    
    # Check if heat duty is satisfied
    if heat_duty_ratio < HEAT_DUTY_TOLERANCE:
        violations.append(
            f"Heat duty insufficient: {heat_duty_ratio*100:.1f}% of required "
            f"({Q_actual/1000:.1f} kW < {inputs.Q_required/1000:.1f} kW)"
        )


    # ===== FOULING PARAMETERS - NEW! =====
    # A_required: Minimum area needed for clean conditions
    A_required = inputs.Q_required / (U_f * LMTD)
    
    # R_ft: Total fouling resistance
    # R_ft = (1/U_f) - (1/U_c)
    R_ft = (1/U_f) - (1/U_c)
    
    # CF: Cleanliness Factor
    # CF = U_f / U_c
    CF = U_f / U_c
    
    # OS: Over-Surface (percent)
    # OS = 100 × U_c × R_ft
    OS = 100 * U_c * R_ft
    
    # NTU
    C_min = min(
        inputs.m_dot_hot * cp_hot,
        inputs.m_dot_cold * cp_cold
    )
    NTU = (U_f * A_effective) / C_min
    
    # ===== PRESSURE DROPS =====
    # Friction factors - UPDATED: Use config.Beta
    f_hot = calculate_friction_factor(Re_hot, config.Beta)
    f_cold = calculate_friction_factor(Re_cold, config.Beta)
    
    # Channel pressure drops - UPDATED: Use config.L_v
    delta_p_hot_channel = calculate_channel_pressure_drop(
        f_hot, config.L_ef, N_p, config.D_h, G_c_hot, rho_hot_mean
    )
    delta_p_cold_channel = calculate_channel_pressure_drop(
        f_cold, config.L_v, N_p, config.D_h, G_c_cold, rho_cold_mean
    )
    
    # Port pressure drops - UPDATED: Use config.Dp
    delta_p_hot_port = calculate_port_pressure_drop(
        inputs.m_dot_hot, config.Dp, N_p, rho_hot_mean
    )
    delta_p_cold_port = calculate_port_pressure_drop(
        inputs.m_dot_cold, config.Dp, N_p, rho_cold_mean
    )
    
    # Total pressure drops
    delta_p_hot = delta_p_hot_channel + delta_p_hot_port
    delta_p_cold = delta_p_cold_channel + delta_p_cold_port
    
    # Check pressure constraints
    if delta_p_hot > inputs.delta_p_max_hot:
        #print(f"The eliminated plate measure is : L_w =  {config.L_w} and L_v = {config.L_v}, number of plates = {config.N_plates} and ID = {config.ID}")
        violations.append(
            f"ΔP_hot ({delta_p_hot/1000:.1f} kPa) > limit ({inputs.delta_p_max_hot/1000:.1f} kPa)"
        )
    if delta_p_cold > inputs.delta_p_max_cold:
        violations.append(
            f"ΔP_cold ({delta_p_cold/1000:.1f} kPa) > limit ({inputs.delta_p_max_cold/1000:.1f} kPa)"
        )

    
    # ===== VELOCITIES =====
    q_hot = calculate_channel_volumetric_flow_rate(
        inputs.m_dot_hot, N_channels, config.b, config.L_w, rho_hot_mean
    )
    q_cold = calculate_channel_volumetric_flow_rate(
        inputs.m_dot_cold, N_channels, config.b, config.L_w, rho_cold_mean
    )
    
    # Check velocity constraints
    if q_hot < Q_MIN or q_hot > Q_MAX:
        violations.append(f"v_hot ({q_hot:.2f} m/s) outside [{Q_MIN}, {Q_MAX}]")
    if q_cold < Q_MIN or q_cold > Q_MAX:
        violations.append(f"v_cold ({q_cold:.2f} m/s) outside [{Q_MIN}, {Q_MAX}]")
    
    v_hot = calculate_velocity(
        inputs.m_dot_hot, N_channels, config.b, config.L_w, rho_hot_mean
    )

    v_cold = calculate_velocity(
        inputs.m_dot_cold, N_channels, config.b, config.L_w, rho_cold_mean
    )


    # ===== COSTS =====
    # UPDATED: Use config.Dp (already in meters), convert to inches
    D_p_inches = config.Dp * 39.37  # meters to inches
    
    # UPDATED: Use config.Size instead of config.plate_size
    cost_material = calculate_material_cost(N_plates, config.Size, D_p_inches)
    cost_operating_npv = calculate_operating_cost_npv(
        delta_p_hot, delta_p_cold,
        inputs.m_dot_hot, inputs.m_dot_cold,
        rho_hot_mean, rho_cold_mean
    )
    cost_total = calculate_total_cost(cost_material, cost_operating_npv)
    
    # ===== FEASIBILITY =====
    feasible = (len(violations) == 0)
    #print(violations)
    
    # ===== CREATE SOLUTION =====
    solution = DesignSolution(
        config=config,
        N_plates=N_plates,
        cost_total=cost_total,
        cost_material=cost_material,
        cost_operating_npv=cost_operating_npv,
        area_total=A_effective,
        Q_actual=Q_actual,
        Q_required=inputs.Q_required,
        heat_duty_ratio=heat_duty_ratio,
        U_f=U_f,
        h_hot=h_hot,
        h_cold=h_cold,
        LMTD=LMTD,
        NTU=NTU,
        # NEW FIELDS:
        U_c=U_c,
        R_ft=R_ft,
        CF=CF,
        OS=OS,
        A_required=A_required,
        delta_p_hot=delta_p_hot,
        delta_p_cold=delta_p_cold,
        delta_p_hot_channel=delta_p_hot_channel,
        delta_p_hot_port=delta_p_hot_port,
        delta_p_cold_channel=delta_p_cold_channel,
        delta_p_cold_port=delta_p_cold_port,
        q_hot=q_hot,
        q_cold=q_cold,
        v_hot=v_hot,
        v_cold=v_cold,
        Re_hot=Re_hot,
        Re_cold=Re_cold,
        feasible=feasible,
        violations=violations
    )


    
    return solution