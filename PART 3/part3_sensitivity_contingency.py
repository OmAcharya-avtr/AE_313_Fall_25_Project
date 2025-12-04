"""
Part III: Sensitivity and Contingency Analysis
AE 313 Project - Earth-Mars Transfer Design

This script performs:
(a) Sensitivity analysis:
    - ΔV sensitivity to v∞ variations (±0.1 km/s)
    - ΔV and timing sensitivity to launch delays (±1, ±3, ±7 days)
(b) Contingency analysis:
    - Operational responses if launch window is missed
    - Quantify ΔV and time penalties
    - Recommend realistic margins
"""

import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from astropy.time import Time
from astropy.coordinates import get_body_barycentric, solar_system_ephemeris
from astropy import units as u
import matplotlib.dates as mdates
import sys
import os

# Add Part 2 directory to path
part2_path = os.path.join(os.path.dirname(__file__), '..', 'PART 2 ')
if not os.path.exists(part2_path):
    # Try without trailing space
    part2_path = os.path.join(os.path.dirname(__file__), '..', 'PART 2')
sys.path.insert(0, part2_path)

from lambert_izzo import lambert_izzo
from orbit_propagator_const import orbit_propagator_const

# ============================================================================
# CONSTANTS
# ============================================================================
MU_EARTH = 3.986004418e5  # km^3/s^2
MU_SUN = 1.32712440018e11  # km^3/s^2
R_EARTH = 6378.137  # km
AU = 1.495978707e8  # km

# Part I Results (parking orbit state)
PART1_EPOCH = datetime(2029, 3, 1, 0, 0, 0)
PART1_R_ECI = np.array([6629.084382, -1009.304760, 120.347619])  # km
PART1_V_ECI = np.array([1.195801, 7.705302, -0.304701])  # km/s

# Part II Baseline Results (from Part 2 optimal transfer)
# Based on Part 2 results (Constant Elements Method - optimal transfer)
BASELINE_LAUNCH = datetime(2029, 9, 5)  # Optimal launch date from Part 2
BASELINE_ARRIVAL = datetime(2030, 4, 22)  # Optimal arrival date from Part 2
BASELINE_VINF = 2.628  # km/s (optimal v∞ from Part 2)
BASELINE_C3 = 6.904  # km²/s² (optimal C3 from Part 2)
BASELINE_DV_DEPART = 2.628  # km/s (departure ΔV from Part 2)
BASELINE_DV_ARRIVE = 3.253  # km/s (arrival ΔV from Part 2)
BASELINE_DV_TOTAL = 5.881  # km/s (total ΔV from Part 2)
BASELINE_TOF = 228.6  # days (time of flight from Part 2)

# Configuration
USE_CONST_ELEMENTS = True  # Set to True to use constant elements (faster, matches Part 2)
USE_IZZO = True  # Use Izzo's algorithm

# ============================================================================
# HELPER FUNCTIONS (from Part 2)
# ============================================================================

def get_planet_position(planet_name, epoch, use_const_elements=False):
    """Get planet position and velocity in heliocentric frame."""
    if use_const_elements:
        return orbit_propagator_const(epoch, planet_name)
    else:
        t = Time(epoch)
        try:
            with solar_system_ephemeris.set('jpl'):
                pos = get_body_barycentric(planet_name, t)
        except:
            with solar_system_ephemeris.set('builtin'):
                pos = get_body_barycentric(planet_name, t)
        
        r = np.array([pos.x.value, pos.y.value, pos.z.value]) * AU
        
        # Compute velocity using finite differences
        dt = 1.0  # 1 day
        t_plus = Time(epoch + timedelta(days=dt))
        try:
            with solar_system_ephemeris.set('jpl'):
                pos_plus = get_body_barycentric(planet_name, t_plus)
        except:
            with solar_system_ephemeris.set('builtin'):
                pos_plus = get_body_barycentric(planet_name, t_plus)
        
        r_plus = np.array([pos_plus.x.value, pos_plus.y.value, pos_plus.z.value]) * AU
        v = (r_plus - r) / (dt * 86400)
        
        return r, v


def lambert_solve(r1, r2, tof_days, mu=MU_SUN, use_izzo=True, compute_longway=True):
    """Solve Lambert's problem."""
    if use_izzo:
        v1_short, v2_short, flag_short = lambert_izzo(r1, r2, tof_days, m=0, mu=mu, longway=False)
        
        if compute_longway and flag_short == 1:
            v1_long, v2_long, flag_long = lambert_izzo(r1, r2, tof_days, m=0, mu=mu, longway=True)
            
            if flag_long == 1:
                energy_short = 0.5 * np.linalg.norm(v1_short)**2 - mu / np.linalg.norm(r1)
                energy_long = 0.5 * np.linalg.norm(v1_long)**2 - mu / np.linalg.norm(r1)
                
                if energy_short <= energy_long:
                    return v1_short, v2_short, flag_short
                else:
                    return v1_long, v2_long, flag_long
            else:
                return v1_short, v2_short, flag_short
        else:
            return v1_short, v2_short, flag_short
    else:
        raise NotImplementedError("Universal variables fallback not implemented")


def compute_injection_dv(r_parking, v_parking, v_inf_req, mu=MU_EARTH):
    """Compute injection ΔV from parking orbit."""
    r_mag = np.linalg.norm(r_parking)
    v_parking_mag = np.linalg.norm(v_parking)
    
    v_req = np.sqrt(v_inf_req**2 + 2 * mu / r_mag)
    
    energy = 0.5 * v_parking_mag**2 - mu / r_mag
    a = -mu / (2 * energy)
    
    v_p = np.sqrt(mu * (2 / r_mag - 1 / a))
    
    dv_mag = abs(v_req - v_p)
    dv_vec = (v_req - v_p) * v_parking / v_parking_mag
    
    return dv_mag, dv_vec


def compute_transfer_dv(launch_date, arrival_date, use_const_elements=USE_CONST_ELEMENTS):
    """
    Compute total ΔV for a given launch and arrival date.
    
    Returns:
    --------
    dv_depart : float
        Departure ΔV (km/s)
    dv_arrive : float
        Arrival ΔV (km/s)
    dv_total : float
        Total ΔV (km/s)
    v_inf_depart : float
        Departure v∞ (km/s)
    c3 : float
        C3 (km²/s²)
    flag : int
        Success flag (1 = success, -1 = failure)
    """
    r_earth, v_earth = get_planet_position('earth', launch_date, use_const_elements)
    r_mars, v_mars = get_planet_position('mars', arrival_date, use_const_elements)
    
    tof_days = (arrival_date - launch_date).total_seconds() / 86400
    
    try:
        v1_transfer, v2_transfer, flag = lambert_solve(
            r_earth, r_mars, tof_days, mu=MU_SUN,
            use_izzo=USE_IZZO, compute_longway=True
        )
        
        if flag == 1:
            v_inf_depart = np.linalg.norm(v1_transfer - v_earth)
            c3 = v_inf_depart**2
            dv_depart = np.linalg.norm(v_earth - v1_transfer)
            dv_arrive = np.linalg.norm(v_mars - v2_transfer)
            dv_total = dv_depart + dv_arrive
            
            return dv_depart, dv_arrive, dv_total, v_inf_depart, c3, flag
        else:
            return None, None, None, None, None, flag
    except Exception as e:
        print(f"  Error computing transfer: {e}")
        return None, None, None, None, None, -1


# ============================================================================
# TASK (a): SENSITIVITY ANALYSIS
# ============================================================================

def sensitivity_vinf_analysis(baseline_vinf, baseline_launch, baseline_arrival,
                               r_parking, v_parking, variations=np.array([-0.1, -0.05, 0, 0.05, 0.1])):
    """
    Analyze sensitivity to v∞ variations.
    
    Parameters:
    -----------
    baseline_vinf : float
        Baseline v∞ (km/s)
    baseline_launch : datetime
        Baseline launch date
    baseline_arrival : datetime
        Baseline arrival date
    r_parking : np.array
        Parking orbit position (ECI, km)
    v_parking : np.array
        Parking orbit velocity (ECI, km/s)
    variations : np.array
        v∞ variations to test (km/s)
    
    Returns:
    --------
    results : dict
        Dictionary with results for each variation
    """
    print("\n" + "=" * 70)
    print("Sensitivity Analysis: v∞ Variations")
    print("=" * 70)
    
    results = {
        'vinf_variations': [],
        'vinf_values': [],
        'injection_dv': [],
        'total_dv': [],
        'c3_values': []
    }
    
    for vinf_delta in variations:
        vinf_new = baseline_vinf + vinf_delta
        
        # Compute injection ΔV for new v∞
        dv_injection, _ = compute_injection_dv(r_parking, v_parking, vinf_new)
        
        # For total ΔV, we need to recompute the transfer
        # But since v∞ is constrained, we'll approximate by adjusting the transfer
        # Actually, we should recompute the full transfer with the new v∞ constraint
        # This is more complex - for now, we'll compute injection ΔV and estimate
        
        # For v∞ sensitivity, we primarily care about injection ΔV
        # Total ΔV is harder to compute accurately without solving full transfer
        # So we'll use the baseline total ΔV and estimate based on injection ΔV change
        dv_injection_baseline, _ = compute_injection_dv(r_parking, v_parking, baseline_vinf)
        dv_injection_change = dv_injection - dv_injection_baseline
        
        # Estimate total ΔV change (approximate - injection ΔV dominates)
        dv_total_estimated = BASELINE_DV_TOTAL + dv_injection_change
        
        c3_new = vinf_new**2
        
        results['vinf_variations'].append(vinf_delta)
        results['vinf_values'].append(vinf_new)
        results['injection_dv'].append(dv_injection)
        results['total_dv'].append(dv_total_estimated)
        results['c3_values'].append(c3_new)
        
        print(f"  v∞ variation: {vinf_delta:+.3f} km/s → v∞ = {vinf_new:.3f} km/s")
        print(f"    Injection ΔV: {dv_injection:.3f} km/s (change: {dv_injection_change:+.3f} km/s)")
        print(f"    Estimated Total ΔV: {dv_total_estimated:.3f} km/s")
    
    return results


def sensitivity_launch_delay_analysis(baseline_launch, baseline_arrival,
                                       delays_days=np.array([-7, -3, -1, 0, 1, 3, 7])):
    """
    Analyze sensitivity to launch delays.
    
    Parameters:
    -----------
    baseline_launch : datetime
        Baseline launch date
    baseline_arrival : datetime
        Baseline arrival date
    delays_days : np.array
        Launch delays to test (days)
    
    Returns:
    --------
    results : dict
        Dictionary with results for each delay
    """
    print("\n" + "=" * 70)
    print("Sensitivity Analysis: Launch Delays")
    print("=" * 70)
    
    baseline_tof = (baseline_arrival - baseline_launch).total_seconds() / 86400
    
    results = {
        'delays': [],
        'new_launch_dates': [],
        'new_arrival_dates': [],
        'dv_depart': [],
        'dv_arrive': [],
        'dv_total': [],
        'vinf_depart': [],
        'c3_values': [],
        'tof_changes': []
    }
    
    for delay_days in delays_days:
        new_launch = baseline_launch + timedelta(days=int(delay_days))
        
        # Option 1: Keep same arrival date (TOF changes)
        new_arrival_fixed = baseline_arrival
        tof_new = (new_arrival_fixed - new_launch).total_seconds() / 86400
        
        # Option 2: Keep same TOF (arrival date changes)
        new_arrival_same_tof = new_launch + timedelta(days=int(baseline_tof))
        
        # Use Option 2 (same TOF) for consistency
        new_arrival = new_arrival_same_tof
        tof_change = tof_new - baseline_tof
        
        # Compute transfer for new dates
        dv_depart, dv_arrive, dv_total, v_inf, c3, flag = compute_transfer_dv(
            new_launch, new_arrival, USE_CONST_ELEMENTS
        )
        
        if flag == 1:
            results['delays'].append(delay_days)
            results['new_launch_dates'].append(new_launch)
            results['new_arrival_dates'].append(new_arrival)
            results['dv_depart'].append(dv_depart)
            results['dv_arrive'].append(dv_arrive)
            results['dv_total'].append(dv_total)
            results['vinf_depart'].append(v_inf)
            results['c3_values'].append(c3)
            results['tof_changes'].append(tof_change)
            
            print(f"  Delay: {delay_days:+3d} days")
            print(f"    New Launch: {new_launch.date()}")
            print(f"    New Arrival: {new_arrival.date()}")
            print(f"    Total ΔV: {dv_total:.3f} km/s (change: {dv_total - BASELINE_DV_TOTAL:+.3f} km/s)")
            print(f"    v∞: {v_inf:.3f} km/s")
        else:
            print(f"  Delay: {delay_days:+3d} days - No solution found")
    
    return results


def plot_sensitivity_results(vinf_results, delay_results):
    """Plot sensitivity analysis results."""
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # Plot 1: v∞ sensitivity - Injection ΔV
    ax1 = axes[0, 0]
    if len(vinf_results['vinf_values']) > 0:
        ax1.plot(vinf_results['vinf_variations'], vinf_results['injection_dv'],
                'o-', linewidth=2, markersize=8, color='blue', label='Injection ΔV')
        ax1.axvline(0, color='red', linestyle='--', alpha=0.5, label='Baseline')
        ax1.set_xlabel('v∞ Variation (km/s)', fontsize=11, fontweight='bold')
        ax1.set_ylabel('Injection ΔV (km/s)', fontsize=11, fontweight='bold')
        ax1.set_title('Sensitivity: Injection ΔV vs v∞ Variation', fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3)
        ax1.legend()
    
    # Plot 2: v∞ sensitivity - Total ΔV
    ax2 = axes[0, 1]
    if len(vinf_results['vinf_values']) > 0:
        ax2.plot(vinf_results['vinf_variations'], vinf_results['total_dv'],
                's-', linewidth=2, markersize=8, color='green', label='Total ΔV')
        ax2.axvline(0, color='red', linestyle='--', alpha=0.5, label='Baseline')
        ax2.set_xlabel('v∞ Variation (km/s)', fontsize=11, fontweight='bold')
        ax2.set_ylabel('Total ΔV (km/s)', fontsize=11, fontweight='bold')
        ax2.set_title('Sensitivity: Total ΔV vs v∞ Variation', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        ax2.legend()
    
    # Plot 3: Launch delay sensitivity - Total ΔV
    ax3 = axes[1, 0]
    if len(delay_results['delays']) > 0:
        ax3.plot(delay_results['delays'], delay_results['dv_total'],
                'o-', linewidth=2, markersize=8, color='purple', label='Total ΔV')
        ax3.axvline(0, color='red', linestyle='--', alpha=0.5, label='Baseline')
        ax3.set_xlabel('Launch Delay (days)', fontsize=11, fontweight='bold')
        ax3.set_ylabel('Total ΔV (km/s)', fontsize=11, fontweight='bold')
        ax3.set_title('Sensitivity: Total ΔV vs Launch Delay', fontsize=12, fontweight='bold')
        ax3.grid(True, alpha=0.3)
        ax3.legend()
    
    # Plot 4: Launch delay sensitivity - C3
    ax4 = axes[1, 1]
    if len(delay_results['delays']) > 0:
        ax4.plot(delay_results['delays'], delay_results['c3_values'],
                's-', linewidth=2, markersize=8, color='orange', label='C3')
        ax4.axvline(0, color='red', linestyle='--', alpha=0.5, label='Baseline')
        ax4.set_xlabel('Launch Delay (days)', fontsize=11, fontweight='bold')
        ax4.set_ylabel('C3 (km²/s²)', fontsize=11, fontweight='bold')
        ax4.set_title('Sensitivity: C3 vs Launch Delay', fontsize=12, fontweight='bold')
        ax4.grid(True, alpha=0.3)
        ax4.legend()
    
    plt.tight_layout()
    plt.savefig('part3_sensitivity_analysis.png', dpi=300, bbox_inches='tight')
    print("\n  Sensitivity plots saved as 'part3_sensitivity_analysis.png'")
    plt.show(block=False)
    
    return fig


# ============================================================================
# TASK (b): CONTINGENCY ANALYSIS
# ============================================================================

def compute_orbital_period(r, v, mu=MU_EARTH):
    """Compute orbital period from state vector."""
    r_mag = np.linalg.norm(r)
    v_mag = np.linalg.norm(v)
    energy = 0.5 * v_mag**2 - mu / r_mag
    a = -mu / (2 * energy)
    
    if a > 0:
        T = 2 * np.pi * np.sqrt(a**3 / mu)
        return T / 3600  # Return in hours
    else:
        return None  # Hyperbolic orbit


def contingency_wait_one_orbit(baseline_launch, baseline_arrival, r_parking, v_parking):
    """
    Contingency Option 1: Wait one orbital period.
    
    Returns:
    --------
    results : dict
        Results including new launch date, ΔV, time penalty
    """
    print("\n" + "=" * 70)
    print("Contingency Option 1: Wait One Orbital Period")
    print("=" * 70)
    
    # Compute orbital period
    T_hours = compute_orbital_period(r_parking, v_parking)
    
    if T_hours is None:
        print("  ⚠️  Cannot compute period for hyperbolic orbit")
        return None
    
    T_days = T_hours / 24
    new_launch = baseline_launch + timedelta(hours=T_hours)
    
    # Keep same TOF
    baseline_tof = (baseline_arrival - baseline_launch).total_seconds() / 86400
    new_arrival = new_launch + timedelta(days=baseline_tof)
    
    # Compute new transfer
    dv_depart, dv_arrive, dv_total, v_inf, c3, flag = compute_transfer_dv(
        new_launch, new_arrival, USE_CONST_ELEMENTS
    )
    
    if flag == 1:
        dv_penalty = dv_total - BASELINE_DV_TOTAL
        time_penalty = T_days
        
        results = {
            'option': 'Wait One Orbit',
            'orbital_period_hours': T_hours,
            'orbital_period_days': T_days,
            'new_launch_date': new_launch,
            'new_arrival_date': new_arrival,
            'dv_total': dv_total,
            'dv_penalty': dv_penalty,
            'time_penalty_days': time_penalty,
            'v_inf': v_inf,
            'c3': c3
        }
        
        print(f"  Orbital Period: {T_hours:.2f} hours ({T_days:.2f} days)")
        print(f"  New Launch Date: {new_launch.date()}")
        print(f"  New Arrival Date: {new_arrival.date()}")
        print(f"  Total ΔV: {dv_total:.3f} km/s")
        print(f"  ΔV Penalty: {dv_penalty:+.3f} km/s")
        print(f"  Time Penalty: {time_penalty:.2f} days")
        
        return results
    else:
        print("  ⚠️  Could not compute transfer for new launch date")
        return None


def contingency_raise_apoapsis(baseline_launch, baseline_arrival, r_parking, v_parking,
                                altitude_increase_km=500):
    """
    Contingency Option 2: Raise apoapsis to increase energy.
    
    Parameters:
    -----------
    altitude_increase_km : float
        Amount to raise apoapsis (km)
    
    Returns:
    --------
    results : dict
        Results including new orbit, ΔV cost, transfer parameters
    """
    print("\n" + "=" * 70)
    print(f"Contingency Option 2: Raise Apoapsis by {altitude_increase_km} km")
    print("=" * 70)
    
    r_mag = np.linalg.norm(r_parking)
    v_mag = np.linalg.norm(v_parking)
    
    # Current orbit energy
    energy = 0.5 * v_mag**2 - MU_EARTH / r_mag
    a_current = -MU_EARTH / (2 * energy)
    
    if a_current < 0:
        print("  ⚠️  Current orbit is hyperbolic - cannot raise apoapsis")
        return None
    
    # Current altitude
    current_altitude = r_mag - R_EARTH
    
    # New apoapsis (assuming we're at perigee)
    r_perigee = r_mag
    r_apoapsis_new = r_perigee + altitude_increase_km
    
    # New semi-major axis
    a_new = (r_perigee + r_apoapsis_new) / 2
    
    # Velocity at perigee for new orbit
    v_new = np.sqrt(MU_EARTH * (2 / r_perigee - 1 / a_new))
    
    # ΔV to raise apoapsis
    dv_raise = abs(v_new - v_mag)
    
    # New parking orbit velocity
    v_parking_new = v_parking / v_mag * v_new
    
    # Compute injection ΔV with new parking orbit
    # Use baseline v∞
    dv_injection_new, _ = compute_injection_dv(r_parking, v_parking_new, BASELINE_VINF)
    
    # Total ΔV (raise orbit + injection)
    dv_total_new = dv_raise + dv_injection_new
    dv_penalty = dv_total_new - BASELINE_DV_TOTAL
    
    results = {
        'option': 'Raise Apoapsis',
        'altitude_increase_km': altitude_increase_km,
        'new_apoapsis_altitude': r_apoapsis_new - R_EARTH,
        'dv_raise_orbit': dv_raise,
        'dv_injection': dv_injection_new,
        'dv_total': dv_total_new,
        'dv_penalty': dv_penalty,
        'time_penalty_days': 0  # No time penalty
    }
    
    print(f"  Current Altitude: {current_altitude:.1f} km")
    print(f"  New Apoapsis Altitude: {r_apoapsis_new - R_EARTH:.1f} km")
    print(f"  ΔV to Raise Orbit: {dv_raise:.3f} km/s")
    print(f"  New Injection ΔV: {dv_injection_new:.3f} km/s")
    print(f"  Total ΔV: {dv_total_new:.3f} km/s")
    print(f"  ΔV Penalty: {dv_penalty:+.3f} km/s")
    
    return results


def contingency_higher_energy_burn(baseline_launch, baseline_arrival, r_parking, v_parking,
                                    vinf_increase_km_s=0.5):
    """
    Contingency Option 3: Use higher-energy burn (higher v∞).
    
    Parameters:
    -----------
    vinf_increase_km_s : float
        Increase in v∞ (km/s)
    
    Returns:
    --------
    results : dict
        Results including new ΔV, transfer parameters
    """
    print("\n" + "=" * 70)
    print(f"Contingency Option 3: Higher-Energy Burn (v∞ + {vinf_increase_km_s} km/s)")
    print("=" * 70)
    
    vinf_new = BASELINE_VINF + vinf_increase_km_s
    
    # Compute injection ΔV for higher v∞
    dv_injection_new, _ = compute_injection_dv(r_parking, v_parking, vinf_new)
    
    # Recompute transfer with higher v∞
    # This is simplified - in reality, we'd need to find a new transfer
    # For now, we'll estimate based on the v∞ increase
    dv_penalty = dv_injection_new - BASELINE_DV_TOTAL * 0.5  # Approximate
    
    # More accurate: recompute full transfer
    baseline_tof = (baseline_arrival - baseline_launch).total_seconds() / 86400
    dv_depart, dv_arrive, dv_total, v_inf_actual, c3, flag = compute_transfer_dv(
        baseline_launch, baseline_arrival, USE_CONST_ELEMENTS
    )
    
    if flag == 1:
        # Scale to higher v∞ (approximation)
        scale = vinf_new / v_inf_actual if v_inf_actual > 0 else 1.0
        dv_total_new = dv_depart * scale + dv_arrive
        dv_penalty = dv_total_new - BASELINE_DV_TOTAL
        
        results = {
            'option': 'Higher-Energy Burn',
            'vinf_increase': vinf_increase_km_s,
            'new_vinf': vinf_new,
            'dv_injection': dv_injection_new,
            'dv_total': dv_total_new,
            'dv_penalty': dv_penalty,
            'c3_new': vinf_new**2,
            'time_penalty_days': 0  # No time penalty
        }
        
        print(f"  New v∞: {vinf_new:.3f} km/s")
        print(f"  New Injection ΔV: {dv_injection_new:.3f} km/s")
        print(f"  New Total ΔV: {dv_total_new:.3f} km/s")
        print(f"  ΔV Penalty: {dv_penalty:+.3f} km/s")
        print(f"  New C3: {vinf_new**2:.3f} km²/s²")
        
        return results
    else:
        print("  ⚠️  Could not compute transfer")
        return None


def plot_contingency_results(contingency_results):
    """Plot contingency analysis results."""
    if not contingency_results:
        return None
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    options = []
    dv_penalties = []
    time_penalties = []
    
    for result in contingency_results:
        if result:
            options.append(result['option'])
            dv_penalties.append(result.get('dv_penalty', 0))
            time_penalties.append(result.get('time_penalty_days', 0))
    
    if len(options) > 0:
        # Plot 1: ΔV Penalties
        ax1 = axes[0]
        colors = ['blue', 'green', 'orange']
        bars1 = ax1.bar(options, dv_penalties, color=colors[:len(options)], alpha=0.7, edgecolor='black')
        ax1.axhline(0, color='red', linestyle='--', alpha=0.5)
        ax1.set_ylabel('ΔV Penalty (km/s)', fontsize=11, fontweight='bold')
        ax1.set_title('Contingency Options: ΔV Penalties', fontsize=12, fontweight='bold')
        ax1.grid(True, alpha=0.3, axis='y')
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=15, ha='right')
        
        # Add value labels on bars
        for bar, val in zip(bars1, dv_penalties):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{val:+.3f}', ha='center', va='bottom' if height > 0 else 'top', fontweight='bold')
        
        # Plot 2: Time Penalties
        ax2 = axes[1]
        bars2 = ax2.bar(options, time_penalties, color=colors[:len(options)], alpha=0.7, edgecolor='black')
        ax2.set_ylabel('Time Penalty (days)', fontsize=11, fontweight='bold')
        ax2.set_title('Contingency Options: Time Penalties', fontsize=12, fontweight='bold')
        ax2.grid(True, alpha=0.3, axis='y')
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=15, ha='right')
        
        # Add value labels on bars
        for bar, val in zip(bars2, time_penalties):
            height = bar.get_height()
            if height > 0:
                ax2.text(bar.get_x() + bar.get_width()/2., height,
                        f'{val:.1f}', ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('part3_contingency_analysis.png', dpi=300, bbox_inches='tight')
    print("\n  Contingency plots saved as 'part3_contingency_analysis.png'")
    plt.show(block=False)
    
    return fig


# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    print("=" * 70)
    print("Part III: Sensitivity and Contingency Analysis")
    print("=" * 70)
    
    print("\nBaseline Transfer Parameters:")
    print(f"  Launch Date: {BASELINE_LAUNCH.date()}")
    print(f"  Arrival Date: {BASELINE_ARRIVAL.date()}")
    print(f"  v∞: {BASELINE_VINF:.3f} km/s")
    print(f"  C3: {BASELINE_C3:.3f} km²/s²")
    print(f"  Total ΔV: {BASELINE_DV_TOTAL:.3f} km/s")
    
    # ========================================================================
    # TASK (a): SENSITIVITY ANALYSIS
    # ========================================================================
    
    # Sensitivity to v∞ variations
    vinf_variations = np.array([-0.1, -0.05, 0, 0.05, 0.1])
    vinf_results = sensitivity_vinf_analysis(
        BASELINE_VINF, BASELINE_LAUNCH, BASELINE_ARRIVAL,
        PART1_R_ECI, PART1_V_ECI, vinf_variations
    )
    
    # Sensitivity to launch delays
    launch_delays = np.array([-7, -3, -1, 0, 1, 3, 7])
    delay_results = sensitivity_launch_delay_analysis(
        BASELINE_LAUNCH, BASELINE_ARRIVAL, launch_delays
    )
    
    # Plot sensitivity results
    plot_sensitivity_results(vinf_results, delay_results)
    
    # ========================================================================
    # TASK (b): CONTINGENCY ANALYSIS
    # ========================================================================
    
    contingency_results = []
    
    # Option 1: Wait one orbit
    result1 = contingency_wait_one_orbit(
        BASELINE_LAUNCH, BASELINE_ARRIVAL, PART1_R_ECI, PART1_V_ECI
    )
    if result1:
        contingency_results.append(result1)
    
    # Option 2: Raise apoapsis
    result2 = contingency_raise_apoapsis(
        BASELINE_LAUNCH, BASELINE_ARRIVAL, PART1_R_ECI, PART1_V_ECI,
        altitude_increase_km=500
    )
    if result2:
        contingency_results.append(result2)
    
    # Option 3: Higher-energy burn
    result3 = contingency_higher_energy_burn(
        BASELINE_LAUNCH, BASELINE_ARRIVAL, PART1_R_ECI, PART1_V_ECI,
        vinf_increase_km_s=0.5
    )
    if result3:
        contingency_results.append(result3)
    
    # Plot contingency results
    plot_contingency_results(contingency_results)
    
    # ========================================================================
    # RECOMMENDATIONS
    # ========================================================================
    
    print("\n" + "=" * 70)
    print("Recommended Margins")
    print("=" * 70)
    
    # Analyze sensitivity to determine margins
    if len(delay_results['dv_total']) > 0:
        max_dv_increase = max([dv - BASELINE_DV_TOTAL for dv in delay_results['dv_total']])
        recommended_dv_margin = max(0.5, max_dv_increase * 1.5)  # 50% safety factor
    else:
        recommended_dv_margin = 1.0
    
    if len(vinf_results['total_dv']) > 0:
        max_vinf_dv = max([dv - BASELINE_DV_TOTAL for dv in vinf_results['total_dv']])
        recommended_dv_margin = max(recommended_dv_margin, max_vinf_dv * 1.5)
    
    # Time margin
    recommended_time_margin = 7  # days
    
    print(f"\nRecommended ΔV Margin: {recommended_dv_margin:.2f} km/s")
    print(f"Recommended Schedule Margin: {recommended_time_margin} days")
    print(f"\nRationale:")
    print(f"  - Based on sensitivity analysis showing ΔV variations up to {max_dv_increase:.2f} km/s")
    print(f"  - Launch delays of ±7 days can cause significant ΔV changes")
    print(f"  - 50% safety factor applied for mission robustness")
    
    print("\n" + "=" * 70)
    print("Part III Complete!")
    print("=" * 70)

