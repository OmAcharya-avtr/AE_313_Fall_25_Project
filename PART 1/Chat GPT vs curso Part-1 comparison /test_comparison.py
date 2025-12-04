import numpy as np

# -------------------------
# Given site and radar data
# -------------------------
phi_deg = 19.8          # latitude [deg]
lst_deg = 155.4         # local sidereal time [deg] -> used as site longitude in ECI at epoch
h_m = 3397.0            # altitude [m]

beta_deg = 36.0         # azimuth [deg] (from north, eastward)
sigma_deg = 36.6        # elevation [deg]
beta_dot_deg_s = 0.590  # azimuth rate [deg/s]
sigma_dot_deg_s = -0.263# elevation rate [deg/s]
rho_km = 988.0          # range [km]
rho_dot_km_s = 4.86     # range rate [km/s]

# -------------------------
# Physical constants (WGS-84 / IERS)
# -------------------------
Re_m = 6378137.0        # equatorial radius [m]
Re_km = Re_m / 1000.0   # [km]
mu_earth = 398600.4418  # [km^3/s^2]
omega_earth = 7.2921150e-5  # [rad/s]

# -------------------------
# Helper conversions
# -------------------------
deg2rad = np.pi / 180.0
rad2deg = 180.0 / np.pi

phi = phi_deg * deg2rad
lam = lst_deg * deg2rad
beta = beta_deg * deg2rad
sigma = sigma_deg * deg2rad
beta_dot = beta_dot_deg_s * deg2rad
sigma_dot = sigma_dot_deg_s * deg2rad

# -------------------------
# Station position in ECI (spherical Earth)
# -------------------------
r_site_mag = Re_km + h_m / 1000.0
r_site_eci = r_site_mag * np.array([
    np.cos(phi) * np.cos(lam),
    np.cos(phi) * np.sin(lam),
    np.sin(phi)
])

# -------------------------
# Local ENU basis vectors in ECI
# -------------------------
e_hat = np.array([-np.sin(lam), np.cos(lam), 0.0])
n_hat = np.array([-np.sin(phi)*np.cos(lam), -np.sin(phi)*np.sin(lam), np.cos(phi)])
u_hat = np.array([np.cos(phi)*np.cos(lam), np.cos(phi)*np.sin(lam), np.sin(phi)])

C_eci_enu = np.column_stack((e_hat, n_hat, u_hat))  # ENU -> ECI

# -------------------------
# Line-of-sight vector and relative position
# -------------------------
c_sigma = np.cos(sigma)
s_sigma = np.sin(sigma)
c_beta = np.cos(beta)
s_beta = np.sin(beta)

los_enu = np.array([
    c_sigma * s_beta,  # east
    c_sigma * c_beta,  # north
    s_sigma            # up
])

r_rel_enu = rho_km * los_enu
r_rel_eci = C_eci_enu @ r_rel_enu

r_sc_eci = r_site_eci + r_rel_eci

# -------------------------
# LOS time derivative and relative velocity
# -------------------------
los_dot_enu = np.array([
    -sigma_dot * s_sigma * s_beta + beta_dot * c_sigma * c_beta,
    -sigma_dot * s_sigma * c_beta - beta_dot * c_sigma * s_beta,
    sigma_dot * c_sigma
])

v_rel_enu = rho_dot_km_s * los_enu + rho_km * los_dot_enu
v_rel_eci = C_eci_enu @ v_rel_enu

# Station inertial velocity (Earth rotation)
omega_vec = np.array([0.0, 0.0, omega_earth])
v_site_eci = np.cross(omega_vec, r_site_eci)

# Spacecraft inertial velocity
v_sc_eci = v_site_eci + v_rel_eci

# -------------------------
# Classical orbital elements
# -------------------------
r = r_sc_eci
v = v_sc_eci
r_mag = np.linalg.norm(r)
v_mag = np.linalg.norm(v)

h_vec = np.cross(r, v)
h_mag = np.linalg.norm(h_vec)

k_hat = np.array([0.0, 0.0, 1.0])
n_vec = np.cross(k_hat, h_vec)
n_mag = np.linalg.norm(n_vec)

e_vec = (1/mu_earth) * (((v_mag**2 - mu_earth/r_mag)*r) - (np.dot(r, v)*v))
e_mag = np.linalg.norm(e_vec)

energy = v_mag**2/2 - mu_earth/r_mag
a = -mu_earth / (2 * energy)

# angles
i = np.arccos(h_vec[2]/h_mag)

if n_mag != 0:
    raan = np.arccos(n_vec[0]/n_mag)
    if n_vec[1] < 0:
        raan = 2*np.pi - raan
else:
    raan = 0.0

if n_mag != 0 and e_mag > 1e-8:
    argp = np.arccos(np.dot(n_vec, e_vec)/(n_mag*e_mag))
    if e_vec[2] < 0:
        argp = 2*np.pi - argp
else:
    argp = 0.0

if e_mag > 1e-8:
    nu = np.arccos(np.dot(e_vec, r)/(e_mag*r_mag))
    if np.dot(r, v) < 0:
        nu = 2*np.pi - nu
else:
    nu = 0.0

rp = a * (1 - e_mag)
ra = a * (1 + e_mag)

print("=" * 70)
print("YOUR CODE RESULTS:")
print("=" * 70)
print("r_ECI [km] =", r_sc_eci)
print("v_ECI [km/s] =", v_sc_eci)
print("a [km] =", a)
print("e =", e_mag)
print("i [deg] =", i * rad2deg)
print("RAAN [deg] =", raan * rad2deg)
print("arg_perigee [deg] =", argp * rad2deg)
print("true anomaly [deg] =", nu * rad2deg)
print("rp [km] =", rp, "   altitude_p [km] =", rp - Re_km)
print("ra [km] =", ra)
print("specific energy [km^2/s^2] =", energy)
print()
print("Diagnostics:")
print(f"  Position magnitude: {r_mag:.6f} km")
print(f"  Velocity magnitude: {v_mag:.6f} km/s")
print(f"  Escape velocity: {np.sqrt(2 * mu_earth / r_mag):.6f} km/s")
print(f"  Orbit type: {'Hyperbolic' if energy > 0 else 'Elliptical'}")

