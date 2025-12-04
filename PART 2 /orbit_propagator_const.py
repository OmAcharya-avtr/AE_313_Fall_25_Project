"""
Constant Orbital Elements Propagator
Based on J2000 mean orbital elements with first-order secular rates
Similar to OrbitPropogator.m from interplanetary-porkchop

Reference: NASA Planetary Fact Sheets
"""

import numpy as np
from datetime import datetime

# Constants
MU_SUN = 1.32712440018e11  # km^3/s^2
AU2KM = 149597870.691  # km
DEG2RAD = np.pi / 180
ASEC2DEG = 0.000277778
ASEC2RAD = ASEC2DEG * DEG2RAD
J2000_JD = 2451545.0  # Julian date of J2000 epoch


def euler_rotation(axis, angle):
    """
    Create Euler rotation matrix.
    
    Parameters:
    -----------
    axis : str
        'x', 'y', or 'z'
    angle : float
        Rotation angle (radians)
    
    Returns:
    --------
    R : np.array
        3x3 rotation matrix
    """
    c = np.cos(angle)
    s = np.sin(angle)
    
    if axis.lower() == 'x':
        R = np.array([
            [1, 0, 0],
            [0, c, s],
            [0, -s, c]
        ])
    elif axis.lower() == 'y':
        R = np.array([
            [c, 0, -s],
            [0, 1, 0],
            [s, 0, c]
        ])
    elif axis.lower() == 'z':
        R = np.array([
            [c, s, 0],
            [-s, c, 0],
            [0, 0, 1]
        ])
    else:
        raise ValueError("Axis must be 'x', 'y', or 'z'")
    
    return R


def kepler_equation(e, M, tol=1e-10):
    """
    Solve Kepler's equation E - e*sin(E) = M using Newton's method.
    
    Parameters:
    -----------
    e : float
        Eccentricity
    M : float or np.array
        Mean anomaly (radians)
    tol : float
        Tolerance for convergence
    
    Returns:
    --------
    E : float or np.array
        Eccentric anomaly (radians)
    """
    M = np.atleast_1d(M)
    E = np.zeros_like(M)
    
    for i in range(len(M)):
        E_old = 0
        E_new = M[i]
        iterations = 0
        
        while abs(E_new - E_old) > tol and iterations < 100:
            E_old = E_new
            f = E_old - e * np.sin(E_old) - M[i]
            df = 1 - e * np.cos(E_old)
            
            if abs(df) > 1e-12:
                E_new = E_old - f / df
            else:
                break
            iterations += 1
        
        E[i] = E_new
    
    return E[0] if len(E) == 1 else E


def orbit_propagator_const(time_input, planet):
    """
    Propagate planet orbit using constant J2000 orbital elements.
    
    Parameters:
    -----------
    time_input : datetime or float
        Time (datetime) or Julian date (float)
    planet : str
        'Earth' or 'Mars'
    
    Returns:
    --------
    pos : np.array
        Position vector in heliocentric frame (km)
    vel : np.array
        Velocity vector in heliocentric frame (km/s)
    """
    # Convert time to Julian date
    if isinstance(time_input, datetime):
        from astropy.time import Time
        t = Time(time_input)
        jd = t.jd
    else:
        jd = time_input
    
    # J2000 orbital elements
    if planet.lower() == 'earth':
        # J2000 mean orbital elements (from NASA)
        a = 1.00000011 * AU2KM  # km
        e = 0.01671022
        i = 0.00005 * DEG2RAD  # rad
        Omega = -11.26064 * DEG2RAD  # rad
        omega = 102.94719 * DEG2RAD  # rad
        L = 100.46435 * DEG2RAD  # rad (mean longitude at J2000)
        
        # First-order secular rates (per Julian century)
        da = -0.00000005 * AU2KM  # km/JC
        de = -0.00003804  # 1/JC
        di = -46.94 * ASEC2RAD  # rad/JC
        dOmega = -18228.25 * ASEC2RAD  # rad/JC
        domega = 1198.28 * ASEC2RAD  # rad/JC
        dL = 129597740.63 * ASEC2RAD  # rad/JC
        
    elif planet.lower() == 'mars':
        a = 1.52366231 * AU2KM
        e = 0.09341233
        i = 1.85061 * DEG2RAD
        Omega = 49.57854 * DEG2RAD
        omega = 336.04084 * DEG2RAD
        L = 355.45332 * DEG2RAD
        
        # Mars secular rates (simplified - using smaller values)
        da = 0.0
        de = 0.0
        di = 0.0
        dOmega = 0.0
        domega = 0.0
        dL = 0.0
    else:
        raise ValueError(f"Unknown planet: {planet}")
    
    # Time since J2000 in Julian centuries
    time_J2000 = jd - J2000_JD
    time_sec = time_J2000 * 86400  # seconds
    
    # Apply secular rates
    centuries = time_J2000 / 36525.0
    a += da * centuries
    e += de * centuries
    i += di * centuries
    Omega += dOmega * centuries
    omega += domega * centuries
    L += dL * centuries
    
    # Orbital period
    T = 2 * np.pi * np.sqrt(a**3 / MU_SUN)  # seconds
    
    # Mean anomaly at J2000
    M_J2000 = L - Omega - omega
    
    # Mean anomaly at current time
    Me = M_J2000 + (2 * np.pi / T) * time_sec
    
    # Normalize mean anomaly to [0, 2π]
    Me = Me % (2 * np.pi)
    
    # Solve Kepler's equation
    E = kepler_equation(e, Me)
    
    # True anomaly
    theta = 2 * np.arctan2(
        np.sqrt(1 + e) * np.tan(E / 2),
        np.sqrt(1 - e)
    )
    
    # Specific angular momentum
    h = np.sqrt(a * MU_SUN * (1 - e**2))
    
    # Position and velocity in perifocal frame
    r_mag = h**2 / (MU_SUN * (1 + e * np.cos(theta)))
    r_PF = r_mag * np.array([np.cos(theta), np.sin(theta), 0])
    v_PF = (MU_SUN / h) * np.array([-np.sin(theta), e + np.cos(theta), 0])
    
    # Transform perifocal to heliocentric equatorial
    R1 = euler_rotation('z', -omega)
    R2 = euler_rotation('x', -i)
    R3 = euler_rotation('z', -Omega)
    
    R_total = R3 @ R2 @ R1
    
    r_HEC = R_total @ r_PF
    v_HEC = R_total @ v_PF
    
    return r_HEC, v_HEC


