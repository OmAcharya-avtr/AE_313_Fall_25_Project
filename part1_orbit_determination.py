"""
Part I: Orbit Determination from Radar Measurements
AE 313 Project - Earth-Mars Transfer Design

This script converts radar measurements to ECI state vectors,
computes orbital elements, and generates ground track plots.
"""

import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from astropy.time import Time
from astropy.coordinates import EarthLocation
import astropy.units as u

# ============================================================================
# CONSTANTS
# ============================================================================
MU_EARTH = 3.986004418e5  # km^3/s^2 (Earth gravitational parameter)
R_EARTH = 6378.137  # km (Earth equatorial radius)
OMEGA_EARTH = 7.292115e-5  # rad/s (Earth rotation rate)

# ============================================================================
# GIVEN DATA
# ============================================================================
# Ground radar station parameters
STATION_LAT = np.deg2rad(19.4)  # degrees to radians
STATION_LST = np.deg2rad(155.4)  # Local Sidereal Time in degrees
STATION_ALT = 3397.0  # meters

# Observation epoch
EPOCH_STR = "2029-03-01 00:00:00"
EPOCH = datetime.strptime(EPOCH_STR, "%Y-%m-%d %H:%M:%S")

# Radar measurements
RANGE = 12562.3942  # km
RANGE_RATE = 1.5991  # km/s
AZIMUTH = np.deg2rad(54.126977)  # degrees to radians
AZIMUTH_RATE = np.deg2rad(-0.07102)  # degrees/s to rad/s
ELEVATION = np.deg2rad(-73.2846)  # degrees to radians (negative elevation)
ELEVATION_RATE = np.deg2rad(-0.02535)  # degrees/s to rad/s


# ============================================================================
# STEP 1: Convert Radar Data to Topocentric-Horizon (SEZ) Coordinates
# ============================================================================
def radar_to_sez(rho, rho_dot, az, az_dot, el, el_dot):
    """
    Convert radar measurements to SEZ (South-East-Zenith) frame.
    
    Parameters:
    -----------
    rho : float
        Range (km)
    rho_dot : float
        Range rate (km/s)
    az : float
        Azimuth angle (rad) - measured from North toward East
    az_dot : float
        Azimuth rate (rad/s)
    el : float
        Elevation angle (rad)
    el_dot : float
        Elevation rate (rad/s)
    
    Returns:
    --------
    r_sez : np.array
        Position vector in SEZ frame [S, E, Z]
    v_sez : np.array
        Velocity vector in SEZ frame [S, E, Z]
    """
    # Position in SEZ frame
    r_sez = np.array([
        -rho * np.cos(el) * np.cos(az),  # South component
        rho * np.cos(el) * np.sin(az),   # East component
        rho * np.sin(el)                 # Zenith component
    ])
    
    # Velocity in SEZ frame (spherical to Cartesian transformation)
    v_sez = np.array([
        -rho_dot * np.cos(el) * np.cos(az) + rho * np.sin(el) * np.cos(az) * el_dot + rho * np.cos(el) * np.sin(az) * az_dot,
        rho_dot * np.cos(el) * np.sin(az) - rho * np.sin(el) * np.sin(az) * el_dot + rho * np.cos(el) * np.cos(az) * az_dot,
        rho_dot * np.sin(el) + rho * np.cos(el) * el_dot
    ])
    
    return r_sez, v_sez


# ============================================================================
# STEP 2: Transform SEZ to ECEF (Earth-Centered, Earth-Fixed)
# ============================================================================
def sez_to_ecef(r_sez, v_sez, lat, lon):
    """
    Transform from SEZ to ECEF coordinates.
    
    Parameters:
    -----------
    r_sez : np.array
        Position in SEZ frame
    v_sez : np.array
        Velocity in SEZ frame
    lat : float
        Station latitude (rad)
    lon : float
        Station longitude (rad) - East positive
    
    Returns:
    --------
    r_ecef : np.array
        Position in ECEF frame
    v_ecef : np.array
        Velocity in ECEF frame
    """
    # Rotation matrix from SEZ to ECEF
    R_sez_to_ecef = np.array([
        [np.sin(lat) * np.cos(lon), -np.sin(lon), np.cos(lat) * np.cos(lon)],
        [np.sin(lat) * np.sin(lon), np.cos(lon), np.cos(lat) * np.sin(lon)],
        [-np.cos(lat), 0, np.sin(lat)]
    ])
    
    # Transform position
    r_ecef = R_sez_to_ecef @ r_sez
    
    # Transform velocity
    v_ecef = R_sez_to_ecef @ v_sez
    
    return r_ecef, v_ecef


# ============================================================================
# STEP 3: Transform ECEF to ECI (Earth-Centered Inertial)
# ============================================================================
def ecef_to_eci(r_ecef, v_ecef, epoch):
    """
    Transform from ECEF to ECI coordinates.
    
    Parameters:
    -----------
    r_ecef : np.array
        Position in ECEF frame
    v_ecef : np.array
        Velocity in ECEF frame
    epoch : datetime
        Observation epoch
    
    Returns:
    --------
    r_eci : np.array
        Position in ECI frame
    v_eci : np.array
        Velocity in ECI frame
    """
    # Convert epoch to astropy Time for GST calculation
    t = Time(epoch)
    gst = t.sidereal_time('mean', 'greenwich').rad  # Greenwich Sidereal Time
    
    # Rotation matrix about Z-axis (Earth rotation)
    R_ecef_to_eci = np.array([
        [np.cos(gst), np.sin(gst), 0],
        [-np.sin(gst), np.cos(gst), 0],
        [0, 0, 1]
    ])
    
    # Transform position
    r_eci = R_ecef_to_eci @ r_ecef
    
    # Transform velocity (account for Earth rotation)
    # Velocity in ECEF is relative to rotating Earth, so we subtract Earth rotation
    # ω × r gives the velocity of a point on Earth's surface in ECI
    omega_vec = np.array([0, 0, OMEGA_EARTH])
    v_earth_rotation = np.cross(omega_vec, r_eci)
    v_eci = R_ecef_to_eci @ v_ecef + v_earth_rotation
    
    return r_eci, v_eci


# ============================================================================
# STEP 4: Compute Classical Orbital Elements
# ============================================================================
def rv_to_orbital_elements(r, v, mu=MU_EARTH):
    """
    Compute classical orbital elements from position and velocity vectors.
    
    Parameters:
    -----------
    r : np.array
        Position vector in ECI (km)
    v : np.array
        Velocity vector in ECI (km/s)
    mu : float
        Gravitational parameter (km^3/s^2)
    
    Returns:
    --------
    elements : dict
        Dictionary containing orbital elements:
        - a: semi-major axis (km)
        - e: eccentricity
        - i: inclination (rad)
        - raan: right ascension of ascending node (rad)
        - arg_peri: argument of periapsis (rad)
        - nu: true anomaly (rad)
    """
    # Magnitudes
    r_mag = np.linalg.norm(r)
    v_mag = np.linalg.norm(v)
    
    # Specific angular momentum
    h_vec = np.cross(r, v)
    h_mag = np.linalg.norm(h_vec)
    
    # Specific energy
    energy = 0.5 * v_mag**2 - mu / r_mag
    
    # Semi-major axis
    a = -mu / (2 * energy)
    
    # Eccentricity vector
    e_vec = (1 / mu) * ((v_mag**2 - mu / r_mag) * r - np.dot(r, v) * v)
    e = np.linalg.norm(e_vec)
    
    # Inclination
    i = np.arccos(h_vec[2] / h_mag)
    
    # Node vector
    n_vec = np.cross([0, 0, 1], h_vec)
    n_mag = np.linalg.norm(n_vec)
    
    # Right ascension of ascending node
    if n_mag > 1e-10:
        raan = np.arccos(n_vec[0] / n_mag)
        if n_vec[1] < 0:
            raan = 2 * np.pi - raan
    else:
        raan = 0  # Equatorial orbit
    
    # Argument of periapsis
    if n_mag > 1e-10 and e > 1e-10:
        arg_peri = np.arccos(np.dot(n_vec, e_vec) / (n_mag * e))
        if e_vec[2] < 0:
            arg_peri = 2 * np.pi - arg_peri
    else:
        arg_peri = 0
    
    # True anomaly
    if e > 1e-10:
        nu = np.arccos(np.dot(e_vec, r) / (e * r_mag))
        if np.dot(r, v) < 0:
            nu = 2 * np.pi - nu
    else:
        # Circular orbit - use argument of latitude
        if n_mag > 1e-10:
            nu = np.arccos(np.dot(n_vec, r) / (n_mag * r_mag))
            if r[2] < 0:
                nu = 2 * np.pi - nu
        else:
            nu = np.arccos(r[0] / r_mag)
            if r[1] < 0:
                nu = 2 * np.pi - nu
    
    return {
        'a': a,
        'e': e,
        'i': np.rad2deg(i),
        'raan': np.rad2deg(raan),
        'arg_peri': np.rad2deg(arg_peri),
        'nu': np.rad2deg(nu)
    }


# ============================================================================
# STEP 5: Propagate Orbit and Compute Ground Track
# ============================================================================
def compute_perifocal_to_eci_matrix(i, raan, arg_peri):
    """
    Compute rotation matrix from perifocal to ECI frame.
    
    Parameters:
    -----------
    i : float
        Inclination (rad)
    raan : float
        Right ascension of ascending node (rad)
    arg_peri : float
        Argument of periapsis (rad)
    
    Returns:
    --------
    R : np.array
        3x3 rotation matrix from perifocal to ECI
    """
    # Rotation matrices
    R3_raan = np.array([
        [np.cos(raan), np.sin(raan), 0],
        [-np.sin(raan), np.cos(raan), 0],
        [0, 0, 1]
    ])
    
    R1_i = np.array([
        [1, 0, 0],
        [0, np.cos(i), np.sin(i)],
        [0, -np.sin(i), np.cos(i)]
    ])
    
    R3_arg = np.array([
        [np.cos(arg_peri), np.sin(arg_peri), 0],
        [-np.sin(arg_peri), np.cos(arg_peri), 0],
        [0, 0, 1]
    ])
    
    # Combined rotation: R = R3(RAAN) * R1(i) * R3(ω)
    R = R3_raan @ R1_i @ R3_arg
    
    return R


def propagate_orbit(r0, v0, t, mu=MU_EARTH):
    """
    Propagate orbit using two-body dynamics.
    
    Parameters:
    -----------
    r0 : np.array
        Initial position (km)
    v0 : np.array
        Initial velocity (km/s)
    t : float
        Time since epoch (s)
    mu : float
        Gravitational parameter (km^3/s^2)
    
    Returns:
    --------
    r : np.array
        Position at time t in ECI
    v : np.array
        Velocity at time t in ECI
    """
    # Compute orbital elements at epoch
    r_mag = np.linalg.norm(r0)
    v_mag = np.linalg.norm(v0)
    energy = 0.5 * v_mag**2 - mu / r_mag
    a = -mu / (2 * energy)  # Negative for hyperbolic orbits
    
    # Compute orbital elements
    h_vec = np.cross(r0, v0)
    h_mag = np.linalg.norm(h_vec)
    e_vec = (1 / mu) * ((v_mag**2 - mu / r_mag) * r0 - np.dot(r0, v0) * v0)
    e = np.linalg.norm(e_vec)
    
    # Inclination
    i = np.arccos(np.clip(h_vec[2] / h_mag, -1, 1))
    
    # Node vector
    n_vec = np.cross([0, 0, 1], h_vec)
    n_mag = np.linalg.norm(n_vec)
    
    # RAAN
    if n_mag > 1e-10:
        raan = np.arccos(np.clip(n_vec[0] / n_mag, -1, 1))
        if n_vec[1] < 0:
            raan = 2 * np.pi - raan
    else:
        raan = 0
    
    # Argument of periapsis
    if n_mag > 1e-10 and e > 1e-10:
        arg_peri = np.arccos(np.clip(np.dot(n_vec, e_vec) / (n_mag * e), -1, 1))
        if e_vec[2] < 0:
            arg_peri = 2 * np.pi - arg_peri
    else:
        arg_peri = 0
    
    # True anomaly at epoch
    if e > 1e-10:
        nu0 = np.arccos(np.clip(np.dot(e_vec, r0) / (e * r_mag), -1, 1))
        if np.dot(r0, v0) < 0:
            nu0 = 2 * np.pi - nu0
    else:
        nu0 = 0
    
    # Handle elliptical vs hyperbolic orbits
    if e < 1.0:
        # ELLIPTICAL ORBIT
        # Compute mean motion
        n = np.sqrt(mu / abs(a)**3)
        
        # Eccentric anomaly at epoch
        E0 = 2 * np.arctan2(np.sqrt(1 - e) * np.tan(nu0 / 2), np.sqrt(1 + e))
        
        # Mean anomaly at epoch
        M0 = E0 - e * np.sin(E0)
        
        # Mean anomaly at time t
        M = M0 + n * t
        M = M % (2 * np.pi)  # Normalize to [0, 2π)
        
        # Solve Kepler's equation for E (elliptical)
        E = M
        for _ in range(50):  # Newton's method
            f = E - e * np.sin(E) - M
            f_prime = 1 - e * np.cos(E)
            if abs(f_prime) < 1e-12:
                break
            E_new = E - f / f_prime
            if abs(E_new - E) < 1e-12:
                break
            E = E_new
        
        # True anomaly
        nu = 2 * np.arctan2(np.sqrt(1 + e) * np.tan(E / 2), np.sqrt(1 - e))
        
        # Position and velocity in perifocal frame
        p = a * (1 - e**2)
        r_pf = np.array([
            p * np.cos(nu) / (1 + e * np.cos(nu)),
            p * np.sin(nu) / (1 + e * np.cos(nu)),
            0
        ])
        v_pf = np.sqrt(mu / p) * np.array([
            -np.sin(nu),
            e + np.cos(nu),
            0
        ])
        
    elif e > 1.0:
        # HYPERBOLIC ORBIT
        # Semi-major axis magnitude (positive for hyperbolic)
        a_abs = abs(a)
        
        # Mean motion for hyperbolic orbit
        n = np.sqrt(mu / a_abs**3)
        
        # Hyperbolic eccentric anomaly at epoch
        # F = 2 * arctanh(sqrt((e-1)/(e+1)) * tan(nu0/2))
        if nu0 < np.pi:
            F0 = 2 * np.arctanh(np.sqrt((e - 1) / (e + 1)) * np.tan(nu0 / 2))
        else:
            # Handle nu > π case
            F0 = 2 * np.arctanh(np.sqrt((e - 1) / (e + 1)) * np.tan((nu0 - 2*np.pi) / 2))
        
        # Mean anomaly at epoch (hyperbolic)
        M0 = e * np.sinh(F0) - F0
        
        # Mean anomaly at time t
        M = M0 + n * t
        
        # Solve hyperbolic Kepler's equation: M = e*sinh(F) - F
        F = M / (e - 1)  # Initial guess
        for _ in range(50):  # Newton's method
            f = e * np.sinh(F) - F - M
            f_prime = e * np.cosh(F) - 1
            if abs(f_prime) < 1e-12:
                break
            F_new = F - f / f_prime
            if abs(F_new - F) < 1e-12:
                break
            F = F_new
        
        # True anomaly from hyperbolic eccentric anomaly
        nu = 2 * np.arctan2(np.sqrt(e + 1) * np.tanh(F / 2), np.sqrt(e - 1))
        
        # Position and velocity in perifocal frame (hyperbolic)
        p = a_abs * (e**2 - 1)
        r_pf = np.array([
            p * np.cos(nu) / (1 + e * np.cos(nu)),
            p * np.sin(nu) / (1 + e * np.cos(nu)),
            0
        ])
        v_pf = np.sqrt(mu / p) * np.array([
            -np.sin(nu),
            e + np.cos(nu),
            0
        ])
        
    else:
        # PARABOLIC ORBIT (e = 1) - simplified
        p = h_mag**2 / mu
        # Use Barker's equation for parabolic orbits
        # Simplified: assume small time steps
        nu = nu0 + np.sqrt(mu / p**3) * t
        r_pf = np.array([
            p * np.cos(nu) / (1 + np.cos(nu)),
            p * np.sin(nu) / (1 + np.cos(nu)),
            0
        ])
        v_pf = np.sqrt(mu / p) * np.array([
            -np.sin(nu),
            1 + np.cos(nu),
            0
        ])
    
    # Transform from perifocal to ECI
    R_pf_to_eci = compute_perifocal_to_eci_matrix(i, raan, arg_peri)
    r_eci = R_pf_to_eci @ r_pf
    v_eci = R_pf_to_eci @ v_pf
    
    return r_eci, v_eci


def eci_to_geodetic(r_eci, epoch):
    """
    Convert ECI position to geodetic coordinates (lat, lon).
    
    Parameters:
    -----------
    r_eci : np.array
        Position in ECI frame
    epoch : datetime
        Time
    
    Returns:
    --------
    lat : float
        Latitude (deg)
    lon : float
        Longitude (deg) - East positive
    """
    # Convert to ECEF first
    t = Time(epoch)
    gst = t.sidereal_time('mean', 'greenwich').rad
    R_eci_to_ecef = np.array([
        [np.cos(gst), -np.sin(gst), 0],
        [np.sin(gst), np.cos(gst), 0],
        [0, 0, 1]
    ])
    r_ecef = R_eci_to_ecef @ r_eci
    
    # Convert to geodetic (simplified - assumes spherical Earth)
    r_mag = np.linalg.norm(r_ecef)
    lat = np.arcsin(np.clip(r_ecef[2] / r_mag, -1, 1))
    lon = np.arctan2(r_ecef[1], r_ecef[0])
    
    return np.rad2deg(lat), np.rad2deg(lon)


def plot_ground_track(r0, v0, epoch, num_orbits=5, mu=MU_EARTH):
    """
    Generate ground track plot over multiple orbits.
    
    Parameters:
    -----------
    r0 : np.array
        Initial position in ECI (km)
    v0 : np.array
        Initial velocity in ECI (km/s)
    epoch : datetime
        Initial epoch
    num_orbits : int
        Number of orbits to propagate
    mu : float
        Gravitational parameter
    """
    # Compute orbital period
    r_mag = np.linalg.norm(r0)
    v_mag = np.linalg.norm(v0)
    energy = 0.5 * v_mag**2 - mu / r_mag
    a = -mu / (2 * energy)
    
    # Check if orbit is elliptical
    if a > 0 and energy < 0:
        T = 2 * np.pi * np.sqrt(a**3 / mu)  # Orbital period in seconds
        total_time = num_orbits * T
    else:
        # For hyperbolic or parabolic orbits, use a fixed time span
        # Approximate period based on current altitude
        h = r_mag - R_EARTH
        if h > 0:
            # Approximate circular orbit period at this altitude
            a_approx = r_mag
            T = 2 * np.pi * np.sqrt(a_approx**3 / mu)
            total_time = num_orbits * T
        else:
            # Fallback: 6 hours per "orbit"
            total_time = num_orbits * 6 * 3600
    
    # Time array
    dt = 60  # 1 minute steps
    num_steps = int(total_time / dt) + 1
    times = np.linspace(0, total_time, num_steps)
    
    # Propagate orbit and compute ground track
    lats = []
    lons = []
    
    print(f"  Propagating orbit over {total_time/3600:.2f} hours ({num_steps} time steps)...")
    for i, t in enumerate(times):
        r, _ = propagate_orbit(r0, v0, t, mu)
        current_epoch = epoch + timedelta(seconds=t)
        lat, lon = eci_to_geodetic(r, current_epoch)
        lats.append(lat)
        lons.append(lon)
        if (i + 1) % 100 == 0:
            print(f"    Progress: {i+1}/{num_steps} points computed...", end='\r')
    
    print(f"  Generated {len(lats)} ground track points")
    print(f"  Latitude range: [{min(lats):.2f}°, {max(lats):.2f}°]")
    print(f"  Longitude range: [{min(lons):.2f}°, {max(lons):.2f}°]")
    
    # Plot ground track
    plt.figure(figsize=(16, 8))
    
    # Normalize longitudes to [-180, 180] range for proper wrapping
    lons_normalized = []
    for lon in lons:
        # Handle longitude wrapping
        while lon > 180:
            lon -= 360
        while lon < -180:
            lon += 360
        lons_normalized.append(lon)
    
    # Plot the ground track line
    plt.plot(lons_normalized, lats, 'b-', linewidth=1.5, alpha=0.6, label='Ground Track', zorder=2)
    
    # Plot data points along the track (every Nth point to avoid clutter)
    step = max(1, len(lons_normalized) // 200)  # Show ~200 points max
    plt.plot(lons_normalized[::step], lats[::step], 'b.', markersize=2, alpha=0.5, zorder=3)
    
    # Mark start and end points prominently
    plt.plot(lons_normalized[0], lats[0], 'go', markersize=14, label='Start (Epoch)', 
             markeredgecolor='darkgreen', markeredgewidth=2.5, zorder=5)
    plt.plot(lons_normalized[-1], lats[-1], 'ro', markersize=14, label='End', 
             markeredgecolor='darkred', markeredgewidth=2.5, zorder=5)
    
    plt.xlabel('Longitude (deg E)', fontsize=13, fontweight='bold')
    plt.ylabel('Latitude (deg N)', fontsize=13, fontweight='bold')
    
    # Get orbit type for title
    r_mag = np.linalg.norm(r0)
    v_mag = np.linalg.norm(v0)
    energy = 0.5 * v_mag**2 - mu / r_mag
    if energy > 0:
        orbit_type_str = "Hyperbolic Escape Trajectory"
    else:
        orbit_type_str = "Elliptical Orbit"
    
    plt.title(f'Ground Track - {num_orbits} Orbits\n({orbit_type_str})', 
              fontsize=15, fontweight='bold', pad=15)
    plt.grid(True, alpha=0.4, linestyle='--', linewidth=0.5)
    plt.legend(loc='upper right', fontsize=11, framealpha=0.9)
    plt.xlim(-180, 180)
    plt.ylim(-90, 90)
    
    # Add equator and prime meridian with better visibility
    plt.axhline(0, color='k', linestyle='-', alpha=0.5, linewidth=1)
    plt.axvline(0, color='k', linestyle='-', alpha=0.5, linewidth=1)
    
    # Add latitude/longitude labels
    plt.xticks(range(-180, 181, 30))
    plt.yticks(range(-90, 91, 30))
    
    # Compute orbital elements for annotation
    elements = rv_to_orbital_elements(r0, v0, mu)
    alt = r_mag - R_EARTH
    
    # Add text annotation for orbit information
    info_text = f'Orbit Type: Hyperbolic (e = {elements["e"]:.3f})\n'
    info_text += f'Altitude: ~{alt:.0f} km\n'
    info_text += f'Inclination: {elements["i"]:.1f}°\n'
    info_text += f'RAAN: {elements["raan"]:.1f}°'
    
    plt.text(0.02, 0.98, info_text, 
             transform=plt.gca().transAxes, fontsize=10, verticalalignment='top',
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    plt.tight_layout()
    plt.savefig('ground_track.png', dpi=300, bbox_inches='tight')
    print(f"  Ground track plot saved as 'ground_track.png'")
    
    # Show the plot interactively
    plt.show(block=False)
    plt.pause(0.1)  # Brief pause to ensure plot renders
    # Don't close immediately - let user see it
    # plt.close()  # Commented out so plot stays visible


# ============================================================================
# MAIN EXECUTION
# ============================================================================
if __name__ == "__main__":
    print("=" * 70)
    print("Part I: Orbit Determination from Radar Measurements")
    print("=" * 70)
    
    # Step 1: Convert radar to SEZ
    print("\nStep 1: Converting radar measurements to SEZ frame...")
    r_sez, v_sez = radar_to_sez(RANGE, RANGE_RATE, AZIMUTH, AZIMUTH_RATE, 
                                 ELEVATION, ELEVATION_RATE)
    print(f"Position in SEZ: {r_sez} km")
    print(f"Velocity in SEZ: {v_sez} km/s")
    
    # Step 2: Convert SEZ to ECEF
    print("\nStep 2: Transforming SEZ to ECEF...")
    # Need station longitude - convert LST to longitude
    # LST = GST + longitude (East positive)
    t = Time(EPOCH)
    gst = t.sidereal_time('mean', 'greenwich').rad
    # LST is given, so longitude = LST - GST
    station_lon = STATION_LST - gst
    # Normalize to [-π, π]
    station_lon = np.arctan2(np.sin(station_lon), np.cos(station_lon))
    
    print(f"Station longitude: {np.rad2deg(station_lon):.3f} deg")
    
    # Station position in ECEF (accounting for altitude)
    station_radius = R_EARTH + STATION_ALT/1000  # km
    station_r_ecef = station_radius * np.array([
        np.cos(STATION_LAT) * np.cos(station_lon),
        np.cos(STATION_LAT) * np.sin(station_lon),
        np.sin(STATION_LAT)
    ])
    
    # Transform SEZ to ECEF
    r_ecef, v_ecef = sez_to_ecef(r_sez, v_sez, STATION_LAT, station_lon)
    
    # Add station position to get spacecraft position in ECEF
    r_ecef = r_ecef + station_r_ecef
    
    print(f"Position in ECEF: {r_ecef} km")
    print(f"Velocity in ECEF: {v_ecef} km/s")
    
    # Step 3: Convert ECEF to ECI
    print("\nStep 3: Transforming ECEF to ECI...")
    r_eci, v_eci = ecef_to_eci(r_ecef, v_ecef, EPOCH)
    print(f"Position in ECI: {r_eci} km")
    print(f"Velocity in ECI: {v_eci} km/s")
    
    # Diagnostic: Check velocity magnitude and escape velocity
    r_mag = np.linalg.norm(r_eci)
    v_mag = np.linalg.norm(v_eci)
    v_escape = np.sqrt(2 * MU_EARTH / r_mag)
    print(f"\nDiagnostic:")
    print(f"  Position magnitude: {r_mag:.3f} km")
    print(f"  Velocity magnitude: {v_mag:.3f} km/s")
    print(f"  Escape velocity: {v_escape:.3f} km/s")
    print(f"  Energy: {0.5*v_mag**2 - MU_EARTH/r_mag:.6f} km²/s²")
    
    # Step 4: Compute orbital elements
    print("\nStep 4: Computing classical orbital elements...")
    elements = rv_to_orbital_elements(r_eci, v_eci)
    print("\nOrbital Elements:")
    print(f"  Semi-major axis (a): {elements['a']:.3f} km")
    print(f"  Eccentricity (e): {elements['e']:.6f}")
    print(f"  Inclination (i): {elements['i']:.3f} deg")
    print(f"  RAAN (Ω): {elements['raan']:.3f} deg")
    print(f"  Argument of periapsis (ω): {elements['arg_peri']:.3f} deg")
    print(f"  True anomaly (ν): {elements['nu']:.3f} deg")
    
    # Step 5: Identify orbit type
    print("\nStep 5: Identifying orbit type...")
    
    # Check if orbit is elliptical
    if elements['e'] < 1.0 and elements['a'] > 0:
        perigee_alt = elements['a'] * (1 - elements['e']) - R_EARTH
        apogee_alt = elements['a'] * (1 + elements['e']) - R_EARTH
        
        if perigee_alt < 2000:
            orbit_type = "Low Earth Orbit (LEO)"
        elif perigee_alt < 35786:
            orbit_type = "Medium Earth Orbit (MEO)"
        elif abs(perigee_alt - 35786) < 1000:
            orbit_type = "Geosynchronous Orbit (GEO)"
        else:
            orbit_type = "High Earth Orbit (HEO)"
        
        print(f"  Orbit Type: {orbit_type}")
        print(f"  Perigee Altitude: {perigee_alt:.3f} km")
        print(f"  Apogee Altitude: {apogee_alt:.3f} km")
    elif elements['e'] >= 1.0:
        # Hyperbolic orbit
        orbit_type = "Hyperbolic Orbit (Escape Trajectory)"
        # For hyperbolic, compute periapsis
        r_mag = np.linalg.norm(r_eci)
        v_mag = np.linalg.norm(v_eci)
        h_mag = np.linalg.norm(np.cross(r_eci, v_eci))
        p = h_mag**2 / MU_EARTH
        perigee_alt = p / (1 + elements['e']) - R_EARTH
        print(f"  Orbit Type: {orbit_type}")
        print(f"  ⚠️  WARNING: Hyperbolic orbit detected (e = {elements['e']:.3f})")
        print(f"  Periapsis Altitude: {perigee_alt:.3f} km")
        print(f"  This may indicate an error in the coordinate transformation.")
    else:
        orbit_type = "Invalid Orbit"
        perigee_alt = 0
        print(f"  Orbit Type: {orbit_type}")
        print(f"  ⚠️  Invalid orbital elements computed")
    
    # Step 6: Generate ground track plot
    print("\nStep 6: Generating ground track plot...")
    plot_ground_track(r_eci, v_eci, EPOCH, num_orbits=5)
    
    # Step 7: Assess suitability for Mars departure
    print("\nStep 7: Assessing suitability for Mars departure...")
    if elements['e'] < 1.0 and elements['a'] > 0:
        perigee_alt = elements['a'] * (1 - elements['e']) - R_EARTH
        apogee_alt = elements['a'] * (1 + elements['e']) - R_EARTH
        avg_alt = elements['a'] - R_EARTH
    else:
        # Hyperbolic case
        r_mag = np.linalg.norm(r_eci)
        v_mag = np.linalg.norm(v_eci)
        h_mag = np.linalg.norm(np.cross(r_eci, v_eci))
        p = h_mag**2 / MU_EARTH
        perigee_alt = p / (1 + elements['e']) - R_EARTH
        apogee_alt = float('inf')
        avg_alt = r_mag - R_EARTH
    
    print(f"  Perigee altitude: {perigee_alt:.3f} km")
    print(f"  Apogee altitude: {apogee_alt:.3f} km")
    print(f"  Average altitude: {avg_alt:.3f} km")
    
    # Assess suitability
    suitability_notes = []
    if perigee_alt < 200:
        suitability_notes.append("⚠️  Low perigee - atmospheric drag may be significant")
    if elements['i'] < 20 or elements['i'] > 30:
        suitability_notes.append("⚠️  Inclination may not be optimal for Mars transfer")
    if elements['e'] > 0.3:
        suitability_notes.append("⚠️  High eccentricity may complicate transfer planning")
    
    if len(suitability_notes) == 0:
        print("  ✓ Orbit appears suitable as parking orbit for Mars departure")
    else:
        print("  Considerations:")
        for note in suitability_notes:
            print(f"    {note}")
    
    # Step 8: Save results to file
    print("\nStep 8: Saving results to file...")
    with open('part1_results.txt', 'w') as f:
        f.write("=" * 70 + "\n")
        f.write("Part I: Orbit Determination Results\n")
        f.write("=" * 70 + "\n\n")
        f.write(f"Epoch: {EPOCH_STR} UTC\n\n")
        f.write("ECI State Vector:\n")
        f.write(f"  Position (km): [{r_eci[0]:.6f}, {r_eci[1]:.6f}, {r_eci[2]:.6f}]\n")
        f.write(f"  Velocity (km/s): [{v_eci[0]:.6f}, {v_eci[1]:.6f}, {v_eci[2]:.6f}]\n\n")
        f.write("Classical Orbital Elements:\n")
        f.write(f"  Semi-major axis (a): {elements['a']:.6f} km\n")
        f.write(f"  Eccentricity (e): {elements['e']:.6f}\n")
        f.write(f"  Inclination (i): {elements['i']:.6f} deg\n")
        f.write(f"  RAAN (Ω): {elements['raan']:.6f} deg\n")
        f.write(f"  Argument of periapsis (ω): {elements['arg_peri']:.6f} deg\n")
        f.write(f"  True anomaly (ν): {elements['nu']:.6f} deg\n\n")
        f.write(f"Orbit Type: {orbit_type}\n")
        f.write(f"Perigee Altitude: {perigee_alt:.3f} km\n")
        f.write(f"Apogee Altitude: {apogee_alt:.3f} km\n")
    
    print("  Results saved to 'part1_results.txt'")
    
    print("\n" + "=" * 70)
    print("Part I Complete!")
    print("=" * 70)
    print("\nDeliverables generated:")
    print("  ✓ ECI state vector (saved in part1_results.txt)")
    print("  ✓ Classical orbital elements (saved in part1_results.txt)")
    print("  ✓ Ground track plot (saved as ground_track.png)")
    print("  ✓ Orbit type identification and suitability assessment")


