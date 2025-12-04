import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from astropy.time import Time

# Import functions from my code
exec(open('part1_orbit_determination.py').read().split('if __name__')[0])

# -------------------------
# YOUR CODE - Compute state vector
# -------------------------
phi_deg = 19.8
lst_deg = 155.4
h_m = 3397.0
beta_deg = 36.0
sigma_deg = 36.6
beta_dot_deg_s = 0.590
sigma_dot_deg_s = -0.263
rho_km = 988.0
rho_dot_km_s = 4.86

Re_km = 6378.137
mu_earth = 398600.4418
omega_earth = 7.2921150e-5

deg2rad = np.pi / 180.0
phi = phi_deg * deg2rad
lam = lst_deg * deg2rad
beta = beta_deg * deg2rad
sigma = sigma_deg * deg2rad
beta_dot = beta_dot_deg_s * deg2rad
sigma_dot = sigma_dot_deg_s * deg2rad

r_site_mag = Re_km + h_m / 1000.0
r_site_eci = r_site_mag * np.array([
    np.cos(phi) * np.cos(lam),
    np.cos(phi) * np.sin(lam),
    np.sin(phi)
])

e_hat = np.array([-np.sin(lam), np.cos(lam), 0.0])
n_hat = np.array([-np.sin(phi)*np.cos(lam), -np.sin(phi)*np.sin(lam), np.cos(phi)])
u_hat = np.array([np.cos(phi)*np.cos(lam), np.cos(phi)*np.sin(lam), np.sin(phi)])

C_eci_enu = np.column_stack((e_hat, n_hat, u_hat))

c_sigma = np.cos(sigma)
s_sigma = np.sin(sigma)
c_beta = np.cos(beta)
s_beta = np.sin(beta)

los_enu = np.array([
    c_sigma * s_beta,
    c_sigma * c_beta,
    s_sigma
])

r_rel_enu = rho_km * los_enu
r_rel_eci = C_eci_enu @ r_rel_enu
r_sc_eci_your = r_site_eci + r_rel_eci

los_dot_enu = np.array([
    -sigma_dot * s_sigma * s_beta + beta_dot * c_sigma * c_beta,
    -sigma_dot * s_sigma * c_beta - beta_dot * c_sigma * s_beta,
    sigma_dot * c_sigma
])

v_rel_enu = rho_dot_km_s * los_enu + rho_km * los_dot_enu
v_rel_eci = C_eci_enu @ v_rel_enu
omega_vec = np.array([0.0, 0.0, omega_earth])
v_site_eci = np.cross(omega_vec, r_site_eci)
v_sc_eci_your = v_site_eci + v_rel_eci

# -------------------------
# MY CODE - Get state vector
# -------------------------
STATION_LAT = np.deg2rad(19.8)
STATION_LST = np.deg2rad(155.4)
STATION_ALT = 3397.0
RANGE = 988.0
RANGE_RATE = 4.86
AZIMUTH = np.deg2rad(36.0)
AZIMUTH_RATE = np.deg2rad(0.590)
ELEVATION = np.deg2rad(36.6)
ELEVATION_RATE = np.deg2rad(-0.263)
EPOCH = datetime.strptime("2029-03-01 00:00:00", "%Y-%m-%d %H:%M:%S")

r_sez, v_sez = radar_to_sez(RANGE, RANGE_RATE, AZIMUTH, AZIMUTH_RATE, ELEVATION, ELEVATION_RATE)
t = Time(EPOCH)
gst = t.sidereal_time('mean', 'greenwich').rad
station_lon = STATION_LST - gst
station_lon = np.arctan2(np.sin(station_lon), np.cos(station_lon))

station_radius = R_EARTH + STATION_ALT/1000
station_r_ecef = station_radius * np.array([
    np.cos(STATION_LAT) * np.cos(station_lon),
    np.cos(STATION_LAT) * np.sin(station_lon),
    np.sin(STATION_LAT)
])

r_ecef, v_ecef = sez_to_ecef(r_sez, v_sez, STATION_LAT, station_lon)
r_ecef = r_ecef + station_r_ecef
r_sc_eci_my, v_sc_eci_my = ecef_to_eci(r_ecef, v_ecef, EPOCH)

# -------------------------
# Generate ground tracks
# -------------------------
def generate_ground_track(r0, v0, epoch, num_orbits=5, label=""):
    r_mag = np.linalg.norm(r0)
    v_mag = np.linalg.norm(v0)
    energy = 0.5 * v_mag**2 - MU_EARTH / r_mag
    a = -MU_EARTH / (2 * energy)
    
    if a > 0 and energy < 0:
        T = 2 * np.pi * np.sqrt(a**3 / MU_EARTH)
        total_time = num_orbits * T
    else:
        h = r_mag - R_EARTH
        if h > 0:
            a_approx = r_mag
            T = 2 * np.pi * np.sqrt(a_approx**3 / MU_EARTH)
            total_time = num_orbits * T
        else:
            total_time = num_orbits * 6 * 3600
    
    dt = 60
    num_steps = int(total_time / dt) + 1
    times = np.linspace(0, total_time, num_steps)
    
    lats = []
    lons = []
    
    for t in times:
        r, _ = propagate_orbit(r0, v0, t, MU_EARTH)
        current_epoch = epoch + timedelta(seconds=t)
        lat, lon = eci_to_geodetic(r, current_epoch)
        lats.append(lat)
        lons.append(lon)
    
    # Normalize longitudes
    lons_norm = []
    for lon in lons:
        while lon > 180:
            lon -= 360
        while lon < -180:
            lon += 360
        lons_norm.append(lon)
    
    return lons_norm, lats

print("Generating ground tracks...")
lons_your, lats_your = generate_ground_track(r_sc_eci_your, v_sc_eci_your, EPOCH, num_orbits=5, label="Your Code")
lons_my, lats_my = generate_ground_track(r_sc_eci_my, v_sc_eci_my, EPOCH, num_orbits=5, label="My Code")

# -------------------------
# Create comparison plot
# -------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 8))

# Your code plot
ax1.plot(lons_your, lats_your, 'b-', linewidth=1.5, alpha=0.7, label='Ground Track')
step = max(1, len(lons_your) // 200)
ax1.plot(lons_your[::step], lats_your[::step], 'b.', markersize=2, alpha=0.5)
ax1.plot(lons_your[0], lats_your[0], 'go', markersize=12, label='Start', markeredgecolor='darkgreen', markeredgewidth=2)
ax1.plot(lons_your[-1], lats_your[-1], 'ro', markersize=12, label='End', markeredgecolor='darkred', markeredgewidth=2)
ax1.set_xlabel('Longitude (deg E)', fontsize=12, fontweight='bold')
ax1.set_ylabel('Latitude (deg N)', fontsize=12, fontweight='bold')
ax1.set_title('YOUR CODE: Ground Track\n(Using LST directly as longitude)', fontsize=14, fontweight='bold')
ax1.grid(True, alpha=0.4, linestyle='--')
ax1.legend(loc='upper right', fontsize=10)
ax1.set_xlim(-180, 180)
ax1.set_ylim(-90, 90)
ax1.axhline(0, color='k', linestyle='-', alpha=0.5, linewidth=1)
ax1.axvline(0, color='k', linestyle='-', alpha=0.5, linewidth=1)

# My code plot
ax2.plot(lons_my, lats_my, 'r-', linewidth=1.5, alpha=0.7, label='Ground Track')
step = max(1, len(lons_my) // 200)
ax2.plot(lons_my[::step], lats_my[::step], 'r.', markersize=2, alpha=0.5)
ax2.plot(lons_my[0], lats_my[0], 'go', markersize=12, label='Start', markeredgecolor='darkgreen', markeredgewidth=2)
ax2.plot(lons_my[-1], lats_my[-1], 'ro', markersize=12, label='End', markeredgecolor='darkred', markeredgewidth=2)
ax2.set_xlabel('Longitude (deg E)', fontsize=12, fontweight='bold')
ax2.set_ylabel('Latitude (deg N)', fontsize=12, fontweight='bold')
ax2.set_title('MY CODE: Ground Track\n(Converting LST to longitude)', fontsize=14, fontweight='bold')
ax2.grid(True, alpha=0.4, linestyle='--')
ax2.legend(loc='upper right', fontsize=10)
ax2.set_xlim(-180, 180)
ax2.set_ylim(-90, 90)
ax2.axhline(0, color='k', linestyle='-', alpha=0.5, linewidth=1)
ax2.axvline(0, color='k', linestyle='-', alpha=0.5, linewidth=1)

plt.tight_layout()
plt.savefig('ground_track_comparison.png', dpi=300, bbox_inches='tight')
print("Comparison plot saved as 'ground_track_comparison.png'")

# Create overlay plot
fig2, ax3 = plt.subplots(1, 1, figsize=(16, 8))
ax3.plot(lons_your, lats_your, 'b-', linewidth=2, alpha=0.6, label='Your Code (LST as longitude)')
ax3.plot(lons_my, lats_my, 'r--', linewidth=2, alpha=0.6, label='My Code (LST converted)')
ax3.plot(lons_your[0], lats_your[0], 'go', markersize=14, label='Start (Your)', markeredgecolor='darkgreen', markeredgewidth=2.5)
ax3.plot(lons_my[0], lats_my[0], 'gs', markersize=14, label='Start (Mine)', markeredgecolor='darkgreen', markeredgewidth=2.5)
ax3.plot(lons_your[-1], lats_your[-1], 'ro', markersize=14, label='End (Your)', markeredgecolor='darkred', markeredgewidth=2.5)
ax3.plot(lons_my[-1], lats_my[-1], 'rs', markersize=14, label='End (Mine)', markeredgecolor='darkred', markeredgewidth=2.5)
ax3.set_xlabel('Longitude (deg E)', fontsize=13, fontweight='bold')
ax3.set_ylabel('Latitude (deg N)', fontsize=13, fontweight='bold')
ax3.set_title('Ground Track Comparison - Overlay\nBoth Methods (5 Orbits)', fontsize=15, fontweight='bold', pad=15)
ax3.grid(True, alpha=0.4, linestyle='--')
ax3.legend(loc='upper right', fontsize=11, framealpha=0.9)
ax3.set_xlim(-180, 180)
ax3.set_ylim(-90, 90)
ax3.axhline(0, color='k', linestyle='-', alpha=0.5, linewidth=1)
ax3.axvline(0, color='k', linestyle='-', alpha=0.5, linewidth=1)

plt.tight_layout()
plt.savefig('ground_track_overlay.png', dpi=300, bbox_inches='tight')
print("Overlay plot saved as 'ground_track_overlay.png'")

# Print statistics
print("\n" + "="*70)
print("GROUND TRACK STATISTICS:")
print("="*70)
print(f"Your Code:")
print(f"  Points: {len(lons_your)}")
print(f"  Lat range: [{min(lats_your):.2f}°, {max(lats_your):.2f}°]")
print(f"  Lon range: [{min(lons_your):.2f}°, {max(lons_your):.2f}°]")
print(f"  Start: ({lons_your[0]:.2f}°, {lats_your[0]:.2f}°)")
print(f"  End: ({lons_your[-1]:.2f}°, {lats_your[-1]:.2f}°)")
print(f"\nMy Code:")
print(f"  Points: {len(lons_my)}")
print(f"  Lat range: [{min(lats_my):.2f}°, {max(lats_my):.2f}°]")
print(f"  Lon range: [{min(lons_my):.2f}°, {max(lons_my):.2f}°]")
print(f"  Start: ({lons_my[0]:.2f}°, {lats_my[0]:.2f}°)")
print(f"  End: ({lons_my[-1]:.2f}°, {lats_my[-1]:.2f}°)")
print("="*70)

plt.close('all')

