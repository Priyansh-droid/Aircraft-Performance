import math

# --- Aircraft Data ---
F22 = {
    'name': 'F-22 Raptor',
    'mass': 23000.0,
    'S': 78.04,
    'AR': 9.0,
    'CD0': 0.02,
    'K': 0.045,
    'CL_max': 1.8,
    'T0': 310000.0,
    'tsfc': 1.6e-4
}

Su57 = {
    'name': 'Sukhoi Su-57',
    'mass': 28000.0,
    'S': 78.0,
    'AR': 8.5,
    'CD0': 0.025,
    'K': 0.042,
    'CL_max': 1.9,
    'T0': 300000.0,
    'tsfc': 1.7e-4
}

# --- Standard atmosphere ---
def air_density(h):
    """ISA air density model (kg/m³)"""
    rho0 = 1.225
    temp_lapse = 0.0065
    T0 = 288.15
    g = 9.80665
    R = 287.05
    if h < 11000:
        T = T0 - temp_lapse * h
        p = 101325 * (T / T0) ** (g / (R * temp_lapse))
    else:
        T = 216.65
        p = 22632 * math.exp(-g * (h - 11000) / (R * T))
    rho = p / (R * T)
    return rho

# --- Performance calculations ---
def compute_performance(aircraft, CD0=None, K=None, WS=None, TW=None, h=0):
    g = 9.81
    rho = air_density(h)
    m = aircraft['mass']
    S = aircraft['S']
    T0 = aircraft['T0']
    CD0 = CD0 or aircraft['CD0']
    K = K or aircraft['K']

    W = m * g
    q = 0.5 * rho

    # --- Velocity limits ---
    CLmax = aircraft['CL_max']
    V_stall = math.sqrt(2 * W / (rho * S * CLmax))
    V_max = math.sqrt((T0 / (q * S * CD0)))

    # --- Climb performance ---
    V_climb = math.sqrt(W / (rho * S) * math.sqrt(CD0 / (3 * K)))
    ROC_max = (T0 - q * S * CD0 * V_climb ** 2 - (K * W ** 2) / (q * S * V_climb ** 2)) / W * V_climb
    gamma_max = math.degrees(math.asin(ROC_max / V_climb)) if ROC_max < V_climb else 0

    # --- Glide performance ---
    LD_max = 1 / (2 * math.sqrt(CD0 * K))
    glide_angle_min = math.degrees(math.atan(1 / LD_max))
    V_glide = math.sqrt((2 * W / (rho * S)) * math.sqrt(K / CD0))

    # --- Range and Endurance (simplified Breguet) ---
    tsfc = aircraft['tsfc']
    range_max = (1 / tsfc) * LD_max * math.log(1.1)  # normalized
    endurance_max = (1 / tsfc) * math.sqrt(LD_max) * math.log(1.1)

    # --- Turn performance ---
    n_max = 9  # assume max load factor
    V_turn = math.sqrt(W / (0.5 * rho * S * aircraft['CL_max']))
    R_min = V_turn ** 2 / (g * math.sqrt(n_max ** 2 - 1))
    turn_rate_max = g * math.sqrt(n_max ** 2 - 1) / V_turn * (180 / math.pi)

    # --- Takeoff and landing (approximate) ---
    s_to = (1.44 * W ** 2) / (g * rho * S * CLmax * T0)
    s_land = (1.3 * W ** 2) / (g * rho * S * CLmax * T0)

    return {
        "V_stall": V_stall,
        "V_max": V_max,
        "ROC_max": ROC_max,
        "gamma_max": gamma_max,
        "glide_angle_min": glide_angle_min,
        "V_glide": V_glide,
        "range_max": range_max,
        "endurance_max": endurance_max,
        "R_min": R_min,
        "turn_rate_max": turn_rate_max,
        "s_to": s_to,
        "s_land": s_land,
    }
