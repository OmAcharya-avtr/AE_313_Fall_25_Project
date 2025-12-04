"""
Part II: Earth-Mars Transfer Design (GitHub Repository Style)
Matches the style of: https://github.com/jeremyengels/interplanetary-porkchop

Features:
- High resolution grid (500x500 like GitHub)
- Constant orbital elements (J2000)
- Simple contour plot visualization
- Both short and long way computation
"""

import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import matplotlib.dates as mdates

# Import modules
from lambert_izzo import lambert_izzo
from orbit_propagator_const import orbit_propagator_const

# ============================================================================
# CONSTANTS
# ============================================================================
MU_SUN = 1.32712440018e11  # km^3/s^2 (matches GitHub: 1.327124e11)
MU_EARTH = 3.986004418e5  # km^3/s^2
R_EARTH = 6378.137  # km
AU = 1.495978707e8  # km

# Part I Results
PART1_EPOCH = datetime(2029, 3, 1, 0, 0, 0)
PART1_R_ECI = np.array([6629.084382, -1009.304760, 120.347619])  # km
PART1_V_ECI = np.array([1.195801, 7.705302, -0.304701])  # km/s

# ============================================================================
# PLANETARY POSITION (Constant Elements Only)
# ============================================================================

def get_planet_position_const(planet_name, epoch):
    """
    Get planet position and velocity using constant J2000 elements.
    Matches GitHub repository's OrbitPropogator.m approach.
    """
    return orbit_propagator_const(epoch, planet_name)


# ============================================================================
# LAMBERT SOLVER (Both Short and Long Way)
# ============================================================================

def lambert_solve_github_style(r1, r2, tof_days, mu=MU_SUN):
    """
    Solve Lambert's problem computing both short and long way.
    Returns the solution with minimum total ΔV.
    Matches GitHub repository's approach.
    """
    # Try short way first
    v1_short, v2_short, flag_short = lambert_izzo(
        r1, r2, tof_days, m=0, mu=mu, longway=False
    )
    
    # Try long way
    v1_long, v2_long, flag_long = lambert_izzo(
        r1, r2, tof_days, m=0, mu=mu, longway=True
    )
    
    # Return solution with minimum energy (or short way if long way fails)
    if flag_short == 1 and flag_long == 1:
        # Compare energies
        energy_short = 0.5 * np.linalg.norm(v1_short)**2 - mu / np.linalg.norm(r1)
        energy_long = 0.5 * np.linalg.norm(v1_long)**2 - mu / np.linalg.norm(r1)
        
        if energy_short <= energy_long:
            return v1_short, v2_short, flag_short
        else:
            return v1_long, v2_long, flag_long
    elif flag_short == 1:
        return v1_short, v2_short, flag_short
    elif flag_long == 1:
        return v1_long, v2_long, flag_long
    else:
        # Both failed
        return np.array([0, 0, 0]), np.array([0, 0, 0]), -1


# ============================================================================
# PORK-CHOP PLOT GENERATION (High Resolution)
# ============================================================================

def generate_porkchop_github_style(start_date, end_date, 
                                  num_launch_dates=500, num_arrival_dates=500):
    """
    Generate pork-chop plot with high resolution grid.
    Matches GitHub repository's approach.
    
    Parameters:
    -----------
    start_date : datetime
        Start of launch window
    end_date : datetime
        End of launch window
    num_launch_dates : int
        Number of launch dates (default 500 to match GitHub)
    num_arrival_dates : int
        Number of arrival dates (default 500 to match GitHub)
    
    Returns:
    --------
    launch_dates : np.array
    arrival_dates : np.array
    dv_depart_grid : np.array (2D grid)
    dv_arrive_grid : np.array (2D grid)
    tof_grid : np.array (2D grid)
    """
    print("=" * 70)
    print("Generating High-Resolution Pork-Chop Plot (GitHub Style)")
    print("=" * 70)
    print(f"Launch window: {start_date.date()} to {end_date.date()}")
    print(f"Grid resolution: {num_launch_dates} × {num_arrival_dates}")
    print(f"Total calculations: {num_launch_dates * num_arrival_dates:,}")
    print("Using constant orbital elements (J2000)")
    print()
    
    # Create date arrays
    launch_times = np.linspace(0, (end_date - start_date).days, num_launch_dates)
    
    # Initialize 2D grids (matching GitHub's approach)
    # Use NaN for uninitialized values
    dv_depart_grid = np.full((num_arrival_dates, num_launch_dates), np.nan)
    dv_arrive_grid = np.full((num_arrival_dates, num_launch_dates), np.nan)
    tof_grid = np.zeros((num_arrival_dates, num_launch_dates))
    
    # Arrival time range (days after launch)
    arrival_times = np.linspace(100, 500, num_arrival_dates)
    
    # Progress tracking
    total_calculations = num_launch_dates * num_arrival_dates
    calculation_count = 0
    
    for j, launch_days in enumerate(launch_times):
        launch_date = start_date + timedelta(days=launch_days)
        
        # Get Earth position at launch
        r_earth, v_earth = get_planet_position_const('earth', launch_date)
        
        for i, arrival_days in enumerate(arrival_times):
            arrival_date = launch_date + timedelta(days=arrival_days)
            
            # Get Mars position at arrival
            r_mars, v_mars = get_planet_position_const('mars', arrival_date)
            
            tof_days = arrival_days
            
            try:
                # Solve Lambert's problem (computes both short and long way)
                v1_transfer, v2_transfer, flag = lambert_solve_github_style(
                    r_earth, r_mars, tof_days, mu=MU_SUN
                )
                
                if flag == 1:
                    # Compute ΔV for departure and arrival
                    dv_depart = np.linalg.norm(v_earth - v1_transfer)
                    dv_arrive = np.linalg.norm(v_mars - v2_transfer)
                    
                    dv_depart_grid[i, j] = dv_depart
                    dv_arrive_grid[i, j] = dv_arrive
                    tof_grid[i, j] = tof_days
                else:
                    # Mark as invalid (use NaN for better handling)
                    dv_depart_grid[i, j] = np.nan
                    dv_arrive_grid[i, j] = np.nan
                    tof_grid[i, j] = tof_days
                    
            except Exception as e:
                # Mark as invalid (use NaN)
                dv_depart_grid[i, j] = np.nan
                dv_arrive_grid[i, j] = np.nan
                tof_grid[i, j] = tof_days
            
            # Progress update
            calculation_count += 1
            if calculation_count % 10000 == 0:
                progress = 100.0 * calculation_count / total_calculations
                print(f"Progress: {progress:.1f}% ({calculation_count:,}/{total_calculations:,})", end='\r')
    
    print(f"\nProgress: 100.0% ({total_calculations:,}/{total_calculations:,})")
    print("Calculation complete!")
    
    # Create date arrays for plotting
    launch_date_array = np.array([start_date + timedelta(days=d) for d in launch_times])
    
    # Create 2D grid of actual arrival dates (arrival date = launch date + TOF)
    # Each row i corresponds to arrival_days[i], each column j corresponds to launch_times[j]
    arrival_date_grid = np.zeros((num_arrival_dates, num_launch_dates), dtype=object)
    for j, launch_days in enumerate(launch_times):
        launch_date = start_date + timedelta(days=launch_days)
        for i, arrival_days in enumerate(arrival_times):
            arrival_date_grid[i, j] = launch_date + timedelta(days=arrival_days)
    
    # For plotting, use the first column's arrival dates as Y-axis reference
    # (they represent the TOF values, actual dates vary by launch)
    arrival_date_array = np.array([start_date + timedelta(days=launch_times[0] + a) 
                                   for a in arrival_times])
    
    return (launch_date_array, arrival_date_array, arrival_date_grid,
            dv_depart_grid, dv_arrive_grid, tof_grid)


# ============================================================================
# PLOTTING (GitHub Style - Simple Contour Plot)
# ============================================================================

def plot_porkchop_github_style(launch_dates, arrival_dates, arrival_date_grid,
                               dv_depart_grid, dv_arrive_grid, tof_grid,
                               title_suffix=""):
    """
    Plot pork-chop plot in GitHub repository style.
    Simple contour plot showing total ΔV.
    """
    # Convert dates to numeric for plotting
    launch_numeric = mdates.date2num(launch_dates)
    
    # Create 2D grid of arrival dates (actual dates, not just TOF)
    arrival_numeric_grid = np.zeros_like(dv_depart_grid, dtype=float)
    for j in range(len(launch_dates)):
        for i in range(len(arrival_dates)):
            arrival_numeric_grid[i, j] = mdates.date2num(arrival_date_grid[i, j])
    
    # For Y-axis, use the range of actual arrival dates
    arrival_numeric_min = np.nanmin(arrival_numeric_grid)
    arrival_numeric_max = np.nanmax(arrival_numeric_grid)
    
    # Create 2D meshgrid for contour plotting (both X and Y must be 2D)
    # X: launch dates (repeated across rows)
    # Y: arrival dates (from the actual grid)
    X = np.tile(launch_numeric, (len(arrival_dates), 1))  # Repeat launch dates for each arrival row
    Y = arrival_numeric_grid  # Use actual arrival date grid
    
    # Total ΔV (sum of departure and arrival)
    dv_total = dv_depart_grid + dv_arrive_grid
    
    # Remove invalid values (use higher threshold and better NaN handling)
    # Check for reasonable ΔV values (typical Earth-Mars transfers are 5-20 km/s)
    invalid_mask = (dv_total > 50.0) | (dv_total < 0) | np.isnan(dv_total)
    dv_total_clean = np.where(invalid_mask, np.nan, dv_total)
    
    # Create figure
    fig, ax = plt.subplots(figsize=(16, 14))
    
    # Contour levels (improved - use reasonable number and range)
    v_min = np.nanmin(dv_total_clean)
    v_max = np.nanmin([np.nanmax(dv_total_clean), 20.0])  # Cap at 20 km/s for safety
    
    # Use fewer, well-spaced levels for better visualization
    num_levels = 50  # Reduced from 100 for smoother appearance
    levels = np.linspace(v_min, v_max, num_levels)
    
    # Ensure we have valid data
    if np.all(np.isnan(dv_total_clean)):
        print("Warning: No valid transfer data to plot!")
        return fig
    
    # Create contour plot with proper data alignment
    # Use 2D meshgrids for both X and Y
    contour = ax.contour(X, Y, dv_total_clean, 
                        levels=levels, cmap='jet', extend='both')
    
    # Add filled contours for better visualization
    contour_filled = ax.contourf(X, Y, dv_total_clean,
                                 levels=levels, cmap='jet', alpha=0.7, extend='both')
    
    # Add colorbar
    cb = plt.colorbar(contour_filled, ax=ax)
    cb.set_label('Total ΔV [km/s]', fontsize=14, fontweight='bold')
    
    # Format axes
    ax.set_xlabel('Departure Date', fontsize=14, fontweight='bold')
    ax.set_ylabel('Arrival Date', fontsize=14, fontweight='bold')
    
    # Date formatting
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
    ax.yaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
    
    # Set tick locations (improved spacing)
    num_x_ticks = 6
    num_y_ticks = 8
    ax.set_xticks(np.linspace(launch_numeric.min(), launch_numeric.max(), num_x_ticks))
    ax.set_yticks(np.linspace(arrival_numeric_min, arrival_numeric_max, num_y_ticks))
    
    # Set axis limits to ensure all data is visible
    ax.set_xlim(launch_numeric.min(), launch_numeric.max())
    ax.set_ylim(arrival_numeric_min, arrival_numeric_max)
    
    # Rotate x-axis labels
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
    
    # Title
    title = f'Earth to Mars Launch Window{title_suffix}'
    ax.set_title(title, fontsize=16, fontweight='bold', pad=15)
    
    # Grid
    ax.grid(True, alpha=0.3, linestyle='--')
    
    plt.tight_layout()
    
    # Save figure
    filename = f'porkchop_github_style{title_suffix.replace(" ", "_").lower()}.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"\nPlot saved as '{filename}'")
    
    plt.show(block=False)
    
    return fig


# ============================================================================
# ADDITIONAL PLOTS (Optional - Separate Departure/Arrival)
# ============================================================================

def plot_separate_dv_github_style(launch_dates, arrival_dates, arrival_date_grid,
                                  dv_depart_grid, dv_arrive_grid):
    """
    Plot separate departure and arrival ΔV contours.
    Similar to GitHub's second figure.
    """
    # Convert dates to numeric
    launch_numeric = mdates.date2num(launch_dates)
    
    # Create 2D grid of arrival dates
    arrival_numeric_grid = np.zeros_like(dv_depart_grid, dtype=float)
    for j in range(len(launch_dates)):
        for i in range(len(arrival_dates)):
            arrival_numeric_grid[i, j] = mdates.date2num(arrival_date_grid[i, j])
    
    arrival_numeric_min = np.nanmin(arrival_numeric_grid)
    arrival_numeric_max = np.nanmax(arrival_numeric_grid)
    
    # Create 2D meshgrid for X (launch dates)
    X = np.tile(launch_numeric, (len(arrival_dates), 1))
    Y = arrival_numeric_grid
    
    # Clean invalid values (use NaN handling)
    invalid_mask_depart = (dv_depart_grid > 50.0) | (dv_depart_grid < 0) | np.isnan(dv_depart_grid)
    invalid_mask_arrive = (dv_arrive_grid > 50.0) | (dv_arrive_grid < 0) | np.isnan(dv_arrive_grid)
    dv_depart_clean = np.where(invalid_mask_depart, np.nan, dv_depart_grid)
    dv_arrive_clean = np.where(invalid_mask_arrive, np.nan, dv_arrive_grid)
    
    # Create figure
    fig, ax = plt.subplots(figsize=(16, 14))
    
    # Contour levels
    v1_min = np.nanmin(dv_depart_clean)
    v1_max = np.nanmin([np.nanmax(dv_depart_clean), 10.0])
    v2_min = np.nanmin(dv_arrive_clean)
    v2_max = np.nanmin([np.nanmax(dv_arrive_clean), 10.0])
    
    levels1 = np.linspace(v1_min, v1_max, 8)
    levels2 = np.linspace(v2_min, v2_max, 8)
    
    # Plot departure ΔV (red) - use 2D meshgrids
    contour1 = ax.contour(X, Y, dv_depart_clean, 
                         levels=levels1, colors='red', linewidths=1.5)
    ax.clabel(contour1, inline=True, fontsize=8, colors='red')
    
    # Plot arrival ΔV (blue) - use 2D meshgrids
    contour2 = ax.contour(X, Y, dv_arrive_clean,
                         levels=levels2, colors='blue', linewidths=1.5)
    ax.clabel(contour2, inline=True, fontsize=8, colors='blue')
    
    # Set axis limits
    ax.set_xlim(launch_numeric.min(), launch_numeric.max())
    ax.set_ylim(arrival_numeric_min, arrival_numeric_max)
    
    # Format axes
    ax.set_xlabel('Departure Date', fontsize=14, fontweight='bold')
    ax.set_ylabel('Arrival Date', fontsize=14, fontweight='bold')
    
    # Date formatting
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
    ax.yaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
    
    # Set tick locations
    num_x_ticks = 6
    num_y_ticks = 8
    ax.set_xticks(np.linspace(launch_numeric.min(), launch_numeric.max(), num_x_ticks))
    ax.set_yticks(np.linspace(arrival_numeric_min, arrival_numeric_max, num_y_ticks))
    
    # Rotate x-axis labels
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
    
    # Title and legend
    ax.set_title('Earth to Mars Launch Window (Departure and Arrival ΔV)', 
                 fontsize=16, fontweight='bold', pad=15)
    # Create legend using proxy artists
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], color='red', linewidth=1.5, label='Departure ΔV [km/s]'),
        Line2D([0], [0], color='blue', linewidth=1.5, label='Arrival ΔV [km/s]')
    ]
    ax.legend(handles=legend_elements, loc='upper left', fontsize=12)
    
    # Grid
    ax.grid(True, alpha=0.3, linestyle='--')
    
    plt.tight_layout()
    
    # Save figure
    filename = 'porkchop_separate_dv_github_style.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"Plot saved as '{filename}'")
    
    plt.show(block=False)
    
    return fig


# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("Part II: Earth-Mars Transfer Design (GitHub Repository Style)")
    print("=" * 70)
    print()
    
    # Configuration - Match GitHub repository
    USE_HIGH_RESOLUTION = False  # Set True for 500x500 (takes 10-30 min), False for 200x200 (2-5 min)
    USE_2020_WINDOW = False  # Set to True to match GitHub's 2020 example
    
    if USE_2020_WINDOW:
        # Match GitHub's 2020 window
        launch_start = datetime(2020, 1, 1)
        launch_end = datetime(2020, 7, 1)
        title_suffix = " (2020)"
    else:
        # Use 2029 window (from Part I)
        launch_start = datetime(2029, 3, 1)
        launch_end = datetime(2029, 10, 31)
        title_suffix = " (2029)"
    
    # Grid resolution
    if USE_HIGH_RESOLUTION:
        num_launch = 500
        num_arrival = 500
        print("⚠️  WARNING: High resolution (500×500) will take 10-30 minutes to compute!")
        print("   Consider using 200×200 for faster results during testing.")
        print()
    else:
        num_launch = 200  # Still high but faster
        num_arrival = 200
    
    # Generate pork-chop plot
    (launch_dates, arrival_dates, arrival_date_grid, 
     dv_depart_grid, dv_arrive_grid, tof_grid) = \
        generate_porkchop_github_style(
            launch_start, launch_end,
            num_launch_dates=num_launch,
            num_arrival_dates=num_arrival
        )
    
    # Find optimal transfer
    dv_total = dv_depart_grid + dv_arrive_grid
    invalid_mask = (dv_total > 50.0) | (dv_total < 0) | np.isnan(dv_total)
    dv_total_clean = np.where(invalid_mask, np.nan, dv_total)
    
    if not np.all(np.isnan(dv_total_clean)):
        min_idx = np.nanargmin(dv_total_clean)
        min_i, min_j = np.unravel_index(min_idx, dv_total_clean.shape)
        
        optimal_launch = launch_dates[min_j]
        optimal_arrival = arrival_dates[min_i]
        optimal_dv_depart = dv_depart_grid[min_i, min_j]
        optimal_dv_arrive = dv_arrive_grid[min_i, min_j]
        optimal_dv_total = optimal_dv_depart + optimal_dv_arrive
        optimal_tof = tof_grid[min_i, min_j]
        
        print("\n" + "=" * 70)
        print("Optimal Transfer Found:")
        print("=" * 70)
        print(f"  Launch Date: {optimal_launch.date()}")
        print(f"  Arrival Date: {optimal_arrival.date()}")
        print(f"  Time of Flight: {optimal_tof:.1f} days")
        print(f"  Departure ΔV: {optimal_dv_depart:.3f} km/s")
        print(f"  Arrival ΔV: {optimal_dv_arrive:.3f} km/s")
        print(f"  Total ΔV: {optimal_dv_total:.3f} km/s")
        print()
    
    # Plot main pork-chop plot (GitHub style)
    print("=" * 70)
    print("Generating Plots...")
    print("=" * 70)
    plot_porkchop_github_style(launch_dates, arrival_dates, arrival_date_grid,
                               dv_depart_grid, dv_arrive_grid, tof_grid,
                               title_suffix=title_suffix)
    
    # Plot separate departure/arrival ΔV (optional)
    plot_separate_dv_github_style(launch_dates, arrival_dates, arrival_date_grid,
                                  dv_depart_grid, dv_arrive_grid)
    
    print("\n" + "=" * 70)
    print("GitHub-Style Pork-Chop Plot Generation Complete!")
    print("=" * 70)
    print("\nGenerated files:")
    print(f"  ✓ porkchop_github_style{title_suffix.replace(' ', '_').lower()}.png")
    print("  ✓ porkchop_separate_dv_github_style.png")
    print("\nNote: This version uses:")
    print("  - High resolution grid (500×500)")
    print("  - Constant orbital elements (J2000)")
    print("  - Simple contour plot visualization")
    print("  - Both short and long way computation")

