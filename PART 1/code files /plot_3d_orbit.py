"""
3D Orbit Visualization for Part I
Generates a 3D plot of the spacecraft orbit in ECI coordinates
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from datetime import datetime, timedelta
from astropy.time import Time

# Import functions from main script
exec(open('part1_orbit_determination.py').read().split('if __name__')[0])

# Constants
MU_EARTH = 3.986004418e5
R_EARTH = 6378.137

# Get the ECI state vector (updated with new radar measurements)
STATION_LAT = np.deg2rad(19.4)
STATION_LST = np.deg2rad(155.4)
STATION_ALT = 3397.0
RANGE = 12562.3942
RANGE_RATE = 1.5991
AZIMUTH = np.deg2rad(54.126977)
AZIMUTH_RATE = np.deg2rad(-0.07102)
ELEVATION = np.deg2rad(-73.2846)
ELEVATION_RATE = np.deg2rad(-0.02535)
EPOCH = datetime.strptime("2029-03-01 00:00:00", "%Y-%m-%d %H:%M:%S")

# Compute state vector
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
r_eci, v_eci = ecef_to_eci(r_ecef, v_ecef, EPOCH)

# Propagate orbit for visualization
print("Propagating orbit for 3D visualization...")
r_mag = np.linalg.norm(r_eci)
v_mag = np.linalg.norm(v_eci)
energy = 0.5 * v_mag**2 - MU_EARTH / r_mag
a = -MU_EARTH / (2 * energy)

# Determine propagation time (for hyperbolic orbit, use reasonable time span)
if a > 0 and energy < 0:
    T = 2 * np.pi * np.sqrt(a**3 / MU_EARTH)
    total_time = 2 * T  # 2 orbits
else:
    # For hyperbolic, propagate for ~6 hours
    total_time = 6 * 3600

dt = 60  # 1 minute steps
num_steps = int(total_time / dt) + 1
times = np.linspace(0, total_time, num_steps)

# Propagate orbit
positions = []
for i, t in enumerate(times):
    r, _ = propagate_orbit(r_eci, v_eci, t, MU_EARTH)
    positions.append(r)
    if (i + 1) % 50 == 0:
        print(f"  Progress: {i+1}/{num_steps} points...", end='\r')

positions = np.array(positions)
print(f"\nGenerated {len(positions)} position points")

# Create Earth sphere for visualization
def create_earth_sphere(radius=R_EARTH, n_points=50):
    """Create a sphere representing Earth"""
    u = np.linspace(0, 2 * np.pi, n_points)
    v = np.linspace(0, np.pi, n_points)
    x = radius * np.outer(np.cos(u), np.sin(v))
    y = radius * np.outer(np.sin(u), np.sin(v))
    z = radius * np.outer(np.ones(np.size(u)), np.cos(v))
    return x, y, z

# Create 3D plot
fig = plt.figure(figsize=(14, 12))
ax = fig.add_subplot(111, projection='3d')

# Plot Earth
x_earth, y_earth, z_earth = create_earth_sphere()
ax.plot_surface(x_earth, y_earth, z_earth, alpha=0.3, color='blue', 
                label='Earth', linewidth=0, antialiased=True)

# Plot orbit trajectory
ax.plot(positions[:, 0], positions[:, 1], positions[:, 2], 
        'r-', linewidth=2, alpha=0.8, label='Orbit Trajectory')

# Mark start and end points
ax.scatter(positions[0, 0], positions[0, 1], positions[0, 2], 
           c='green', s=200, marker='o', label='Start (Epoch)', 
           edgecolors='darkgreen', linewidths=2)
ax.scatter(positions[-1, 0], positions[-1, 1], positions[-1, 2], 
           c='red', s=200, marker='o', label='End', 
           edgecolors='darkred', linewidths=2)

# Mark current position (epoch)
ax.scatter(r_eci[0], r_eci[1], r_eci[2], 
           c='yellow', s=300, marker='*', label='Observation Epoch',
           edgecolors='orange', linewidths=2)

# Draw coordinate axes
axis_length = 10000
ax.quiver(0, 0, 0, axis_length, 0, 0, color='r', arrow_length_ratio=0.1, 
          linewidth=2, label='X-axis')
ax.quiver(0, 0, 0, 0, axis_length, 0, color='g', arrow_length_ratio=0.1, 
          linewidth=2, label='Y-axis')
ax.quiver(0, 0, 0, 0, 0, axis_length, color='b', arrow_length_ratio=0.1, 
          linewidth=2, label='Z-axis')

# Add velocity vector at epoch
v_scale = 1000  # Scale factor for visibility
ax.quiver(r_eci[0], r_eci[1], r_eci[2], 
          v_eci[0] * v_scale, v_eci[1] * v_scale, v_eci[2] * v_scale,
          color='orange', arrow_length_ratio=0.2, linewidth=2, 
          label='Velocity Vector (scaled)')

# Set labels and title
ax.set_xlabel('X (km)', fontsize=12, fontweight='bold')
ax.set_ylabel('Y (km)', fontsize=12, fontweight='bold')
ax.set_zlabel('Z (km)', fontsize=12, fontweight='bold')
ax.set_title('3D Orbit Visualization - Low Earth Orbit (LEO)\n' +
             'ECI Coordinate System', fontsize=14, fontweight='bold', pad=20)

# Set equal aspect ratio
max_range = np.array([positions[:, 0].max() - positions[:, 0].min(),
                      positions[:, 1].max() - positions[:, 1].min(),
                      positions[:, 2].max() - positions[:, 2].min()]).max() / 2.0
mid_x = (positions[:, 0].max() + positions[:, 0].min()) * 0.5
mid_y = (positions[:, 1].max() + positions[:, 1].min()) * 0.5
mid_z = (positions[:, 2].max() + positions[:, 2].min()) * 0.5
ax.set_xlim(mid_x - max_range, mid_x + max_range)
ax.set_ylim(mid_y - max_range, mid_y + max_range)
ax.set_zlim(mid_z - max_range, mid_z + max_range)

# Add legend
ax.legend(loc='upper left', fontsize=10, bbox_to_anchor=(0, 1))

# Add text annotation with orbit info
elements = rv_to_orbital_elements(r_eci, v_eci)
orbit_type = "LEO" if elements["e"] < 1.0 else "Hyperbolic"
info_text = f'Orbit Type: {orbit_type} (e = {elements["e"]:.3f})\n'
info_text += f'Inclination: {elements["i"]:.1f}°\n'
info_text += f'Altitude: {r_mag - R_EARTH:.0f} km\n'
info_text += f'Velocity: {v_mag:.2f} km/s'

ax.text2D(0.02, 0.98, info_text, transform=ax.transAxes, 
          fontsize=10, verticalalignment='top',
          bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

plt.tight_layout()
plt.savefig('orbit_3d.png', dpi=300, bbox_inches='tight')
print("3D orbit plot saved as 'orbit_3d.png'")

# Create a second view from different angle
fig2 = plt.figure(figsize=(14, 12))
ax2 = fig2.add_subplot(111, projection='3d')

# Plot Earth
ax2.plot_surface(x_earth, y_earth, z_earth, alpha=0.3, color='blue', 
                 linewidth=0, antialiased=True)

# Plot orbit trajectory
ax2.plot(positions[:, 0], positions[:, 1], positions[:, 2], 
         'r-', linewidth=2.5, alpha=0.9, label='Orbit Trajectory')

# Mark key points
ax2.scatter(positions[0, 0], positions[0, 1], positions[0, 2], 
            c='green', s=250, marker='o', label='Start', 
            edgecolors='darkgreen', linewidths=2.5)
ax2.scatter(r_eci[0], r_eci[1], r_eci[2], 
            c='yellow', s=350, marker='*', label='Epoch',
            edgecolors='orange', linewidths=2.5)

# Set view angle (looking down from above)
ax2.view_init(elev=30, azim=45)

ax2.set_xlabel('X (km)', fontsize=12, fontweight='bold')
ax2.set_ylabel('Y (km)', fontsize=12, fontweight='bold')
ax2.set_zlabel('Z (km)', fontsize=12, fontweight='bold')
ax2.set_title('3D Orbit Visualization - Top View\n' +
              'Low Earth Orbit (LEO)', fontsize=14, fontweight='bold', pad=20)

# Set equal aspect
ax2.set_xlim(mid_x - max_range, mid_x + max_range)
ax2.set_ylim(mid_y - max_range, mid_y + max_range)
ax2.set_zlim(mid_z - max_range, mid_z + max_range)

ax2.legend(loc='upper right', fontsize=11)

plt.tight_layout()
plt.savefig('orbit_3d_topview.png', dpi=300, bbox_inches='tight')
print("3D orbit plot (top view) saved as 'orbit_3d_topview.png'")

plt.close('all')
print("\n3D visualization complete!")

