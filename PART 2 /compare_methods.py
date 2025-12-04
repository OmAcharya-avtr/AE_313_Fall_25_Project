"""
Comparison Script: Ephemeris vs Constant Elements
Tests both methods and generates comparison visualizations
"""

import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import matplotlib.dates as mdates

# Import our modules
from part2_earth_mars_transfer_enhanced import (
    generate_porkchop_plot_enhanced,
    plot_porkchop_enhanced,
    compute_injection_dv
)

# Part I Results (updated with new radar measurements)
PART1_R_ECI = np.array([6629.084382, -1009.304760, 120.347619])  # km
PART1_V_ECI = np.array([1.195801, 7.705302, -0.304701])  # km/s

print("=" * 70)
print("Comparison: Ephemeris vs Constant Elements")
print("=" * 70)

# Launch window
launch_start = datetime(2029, 3, 1)
launch_end = datetime(2029, 10, 31)

# Test 1: With Ephemeris (accurate)
print("\n" + "=" * 70)
print("Test 1: Using Astropy Ephemeris (Accurate)")
print("=" * 70)

(launch_ephem, arrival_ephem, c3_ephem, tof_ephem, vinf_ephem,
 dv_depart_ephem, dv_arrive_ephem) = generate_porkchop_plot_enhanced(
    launch_start, launch_end,
    num_launch_dates=30, num_arrival_dates=25,
    use_izzo=True, use_const_elements=False
)

if len(c3_ephem) > 0:
    min_idx_ephem = np.argmin(c3_ephem)
    print(f"\nEphemeris Results:")
    print(f"  Solutions found: {len(c3_ephem)}")
    print(f"  Optimal C3: {c3_ephem[min_idx_ephem]:.3f} km²/s²")
    print(f"  Optimal v∞: {vinf_ephem[min_idx_ephem]:.3f} km/s")
    print(f"  Optimal Total ΔV: {dv_depart_ephem[min_idx_ephem] + dv_arrive_ephem[min_idx_ephem]:.3f} km/s")
    print(f"  Launch: {launch_ephem[min_idx_ephem].date()}")
    print(f"  Arrival: {arrival_ephem[min_idx_ephem].date()}")
    print(f"  TOF: {tof_ephem[min_idx_ephem]:.1f} days")

# Test 2: With Constant Elements (fast)
print("\n" + "=" * 70)
print("Test 2: Using Constant Orbital Elements (Fast)")
print("=" * 70)

(launch_const, arrival_const, c3_const, tof_const, vinf_const,
 dv_depart_const, dv_arrive_const) = generate_porkchop_plot_enhanced(
    launch_start, launch_end,
    num_launch_dates=30, num_arrival_dates=25,
    use_izzo=True, use_const_elements=True
)

if len(c3_const) > 0:
    min_idx_const = np.argmin(c3_const)
    print(f"\nConstant Elements Results:")
    print(f"  Solutions found: {len(c3_const)}")
    print(f"  Optimal C3: {c3_const[min_idx_const]:.3f} km²/s²")
    print(f"  Optimal v∞: {vinf_const[min_idx_const]:.3f} km/s")
    print(f"  Optimal Total ΔV: {dv_depart_const[min_idx_const] + dv_arrive_const[min_idx_const]:.3f} km/s")
    print(f"  Launch: {launch_const[min_idx_const].date()}")
    print(f"  Arrival: {arrival_const[min_idx_const].date()}")
    print(f"  TOF: {tof_const[min_idx_const]:.1f} days")

# Generate comparison plots
print("\n" + "=" * 70)
print("Generating Comparison Visualizations")
print("=" * 70)

# Plot 1: Ephemeris results with contours
if len(c3_ephem) > 0:
    print("\nPlotting Ephemeris results (with contour plots)...")
    plot_porkchop_enhanced(launch_ephem, arrival_ephem, c3_ephem, tof_ephem,
                          dv_depart_ephem, dv_arrive_ephem, use_contour=True)
    plt.savefig('porkchop_ephemeris_contour.png', dpi=300, bbox_inches='tight')
    print("  Saved: porkchop_ephemeris_contour.png")

# Plot 2: Constant elements results with contours
if len(c3_const) > 0:
    print("\nPlotting Constant Elements results (with contour plots)...")
    plot_porkchop_enhanced(launch_const, arrival_const, c3_const, tof_const,
                          dv_depart_const, dv_arrive_const, use_contour=True)
    plt.savefig('porkchop_const_elements_contour.png', dpi=300, bbox_inches='tight')
    print("  Saved: porkchop_const_elements_contour.png")

# Plot 3: Side-by-side comparison
if len(c3_ephem) > 0 and len(c3_const) > 0:
    print("\nGenerating side-by-side comparison...")
    
    fig, axes = plt.subplots(2, 2, figsize=(18, 14))
    
    # Convert dates
    launch_ephem_num = mdates.date2num(launch_ephem)
    arrival_ephem_num = mdates.date2num(arrival_ephem)
    launch_const_num = mdates.date2num(launch_const)
    arrival_const_num = mdates.date2num(arrival_const)
    
    # Create grids for contour
    from scipy.interpolate import griddata
    
    # Ephemeris C3
    grid_launch_e, grid_arrival_e = np.meshgrid(
        np.linspace(launch_ephem_num.min(), launch_ephem_num.max(), 50),
        np.linspace(arrival_ephem_num.min(), arrival_ephem_num.max(), 50)
    )
    c3_ephem_interp = griddata(
        (launch_ephem_num, arrival_ephem_num), c3_ephem,
        (grid_launch_e, grid_arrival_e), method='cubic', fill_value=np.nan
    )
    
    # Constant elements C3
    grid_launch_c, grid_arrival_c = np.meshgrid(
        np.linspace(launch_const_num.min(), launch_const_num.max(), 50),
        np.linspace(arrival_const_num.min(), arrival_const_num.max(), 50)
    )
    c3_const_interp = griddata(
        (launch_const_num, arrival_const_num), c3_const,
        (grid_launch_c, grid_arrival_c), method='cubic', fill_value=np.nan
    )
    
    # Top left: Ephemeris C3
    ax1 = axes[0, 0]
    contour1 = ax1.contour(grid_launch_e, grid_arrival_e, c3_ephem_interp,
                           levels=15, cmap='viridis')
    ax1.clabel(contour1, inline=True, fontsize=7)
    scatter1 = ax1.scatter(launch_ephem_num, arrival_ephem_num, c=c3_ephem,
                          cmap='viridis', s=8, alpha=0.4, edgecolors='none')
    ax1.set_title('Ephemeris: C3 (km²/s²)', fontsize=12, fontweight='bold')
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    ax1.yaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
    ax1.grid(True, alpha=0.3)
    
    # Top right: Constant Elements C3
    ax2 = axes[0, 1]
    contour2 = ax2.contour(grid_launch_c, grid_arrival_c, c3_const_interp,
                           levels=15, cmap='viridis')
    ax2.clabel(contour2, inline=True, fontsize=7)
    scatter2 = ax2.scatter(launch_const_num, arrival_const_num, c=c3_const,
                          cmap='viridis', s=8, alpha=0.4, edgecolors='none')
    ax2.set_title('Constant Elements: C3 (km²/s²)', fontsize=12, fontweight='bold')
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    ax2.yaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
    ax2.grid(True, alpha=0.3)
    
    # Bottom left: Ephemeris Total ΔV
    dv_total_ephem = dv_depart_ephem + dv_arrive_ephem
    dv_total_ephem_interp = griddata(
        (launch_ephem_num, arrival_ephem_num), dv_total_ephem,
        (grid_launch_e, grid_arrival_e), method='cubic', fill_value=np.nan
    )
    ax3 = axes[1, 0]
    contour3 = ax3.contour(grid_launch_e, grid_arrival_e, dv_total_ephem_interp,
                           levels=12, cmap='plasma')
    ax3.clabel(contour3, inline=True, fontsize=7)
    scatter3 = ax3.scatter(launch_ephem_num, arrival_ephem_num, c=dv_total_ephem,
                          cmap='plasma', s=8, alpha=0.4, edgecolors='none')
    ax3.set_title('Ephemeris: Total ΔV (km/s)', fontsize=12, fontweight='bold')
    ax3.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    ax3.yaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45, ha='right')
    ax3.grid(True, alpha=0.3)
    
    # Bottom right: Constant Elements Total ΔV
    dv_total_const = dv_depart_const + dv_arrive_const
    dv_total_const_interp = griddata(
        (launch_const_num, arrival_const_num), dv_total_const,
        (grid_launch_c, grid_arrival_c), method='cubic', fill_value=np.nan
    )
    ax4 = axes[1, 1]
    contour4 = ax4.contour(grid_launch_c, grid_arrival_c, dv_total_const_interp,
                           levels=12, cmap='plasma')
    ax4.clabel(contour4, inline=True, fontsize=7)
    scatter4 = ax4.scatter(launch_const_num, arrival_const_num, c=dv_total_const,
                          cmap='plasma', s=8, alpha=0.4, edgecolors='none')
    ax4.set_title('Constant Elements: Total ΔV (km/s)', fontsize=12, fontweight='bold')
    ax4.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    ax4.yaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
    plt.setp(ax4.xaxis.get_majorticklabels(), rotation=45, ha='right')
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('comparison_ephemeris_vs_const.png', dpi=300, bbox_inches='tight')
    print("  Saved: comparison_ephemeris_vs_const.png")
    plt.show(block=False)

# Summary comparison
print("\n" + "=" * 70)
print("Summary Comparison")
print("=" * 70)

if len(c3_ephem) > 0 and len(c3_const) > 0:
    print(f"\nEphemeris Method:")
    print(f"  Solutions: {len(c3_ephem)}")
    print(f"  Best C3: {c3_ephem[min_idx_ephem]:.3f} km²/s²")
    print(f"  Best Total ΔV: {dv_depart_ephem[min_idx_ephem] + dv_arrive_ephem[min_idx_ephem]:.3f} km/s")
    
    print(f"\nConstant Elements Method:")
    print(f"  Solutions: {len(c3_const)}")
    print(f"  Best C3: {c3_const[min_idx_const]:.3f} km²/s²")
    print(f"  Best Total ΔV: {dv_depart_const[min_idx_const] + dv_arrive_const[min_idx_const]:.3f} km/s")
    
    print(f"\nDifference:")
    print(f"  C3 difference: {abs(c3_ephem[min_idx_ephem] - c3_const[min_idx_const]):.3f} km²/s²")
    print(f"  ΔV difference: {abs((dv_depart_ephem[min_idx_ephem] + dv_arrive_ephem[min_idx_ephem]) - (dv_depart_const[min_idx_const] + dv_arrive_const[min_idx_const])):.3f} km/s")

print("\n" + "=" * 70)
print("Comparison Complete!")
print("=" * 70)
print("\nGenerated files:")
print("  ✓ porkchop_ephemeris_contour.png")
print("  ✓ porkchop_const_elements_contour.png")
print("  ✓ comparison_ephemeris_vs_const.png")

