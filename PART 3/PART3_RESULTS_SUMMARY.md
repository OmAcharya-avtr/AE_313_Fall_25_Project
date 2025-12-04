# Part III: Sensitivity and Contingency Analysis - Results Summary

## Execution Date
November 30, 2025

## Baseline Transfer Parameters (from Part 2)
- **Launch Date**: 2029-09-05
- **Arrival Date**: 2030-04-22
- **Time of Flight**: 228.6 days
- **v∞ (Hyperbolic Excess Velocity)**: 2.628 km/s
- **C3 (Characteristic Energy)**: 6.904 km²/s²
- **Departure ΔV**: 2.628 km/s
- **Arrival ΔV**: 3.253 km/s
- **Total ΔV**: 5.881 km/s

---

## Task (a): Sensitivity Analysis

### 1. v∞ Variations (±0.1 km/s)

| v∞ Variation | v∞ (km/s) | Injection ΔV (km/s) | ΔV Change | Estimated Total ΔV (km/s) |
|--------------|-----------|---------------------|-----------|---------------------------|
| -0.100       | 2.528     | 3.388              | -0.023    | 5.858                     |
| -0.050       | 2.578     | 3.400              | -0.012    | 5.869                     |
| **0.000**    | **2.628** | **3.411**          | **0.000** | **5.881**                 |
| +0.050       | 2.678     | 3.423              | +0.012    | 5.893                     |
| +0.100       | 2.728     | 3.435              | +0.024    | 5.905                     |

**Key Observations:**
- Injection ΔV is sensitive to v∞ variations
- ±0.1 km/s variation causes ~±0.024 km/s change in injection ΔV
- Linear relationship: ~0.24 km/s injection ΔV per 1 km/s v∞ change
- Total ΔV impact is relatively small (~0.05 km/s for ±0.1 km/s v∞)

### 2. Launch Delays (±1, ±3, ±7 days)

| Delay (days) | New Launch Date | New Arrival Date | Total ΔV (km/s) | ΔV Change (km/s) | v∞ (km/s) |
|--------------|-----------------|------------------|-----------------|-------------------|-----------|
| -7           | 2029-08-29      | 2030-04-15       | 16.813          | +10.932           | 9.464     |
| -3           | 2029-09-02      | 2030-04-19       | 6.345           | +0.464            | 3.068     |
| -1           | 2029-09-04      | 2030-04-21       | 5.925           | +0.044            | 2.709     |
| **0**        | **2029-09-05**  | **2030-04-22**   | **5.875**       | **-0.006**        | **2.644** |
| +1           | 2029-09-06      | 2030-04-23       | 5.889           | +0.008            | 2.627     |
| +3           | 2029-09-08      | 2030-04-25       | 6.057           | +0.176            | 2.699     |
| +7           | 2029-09-12      | 2030-04-29       | 6.772           | +0.891            | 3.124     |

**Key Observations:**
- Launch timing is **highly sensitive** - early launches are particularly costly
- -7 day delay: **+10.9 km/s penalty** (nearly 3× baseline ΔV)
- -3 day delay: +0.46 km/s penalty (moderate)
- ±1 day delays: Minimal impact (~0.04-0.01 km/s)
- +3 day delay: +0.18 km/s penalty
- +7 day delay: +0.89 km/s penalty
- **Optimal window is narrow** - must launch within ±1 day of baseline

---

## Task (b): Contingency Analysis

### Option 1: Wait One Orbital Period

**Results:**
- **Orbital Period**: 1.58 hours (0.07 days)
- **New Launch Date**: 2029-09-05 (essentially same, period is very short)
- **New Arrival Date**: 2030-04-22 (same)
- **Total ΔV**: 5.874 km/s
- **ΔV Penalty**: -0.007 km/s (slight improvement)
- **Time Penalty**: 0.07 days (~1.6 hours)

**Assessment:**
- ✅ **Best option** if launch is missed by < 2 hours
- Minimal time penalty (1.6 hours)
- Essentially no ΔV penalty
- **Recommended for short delays**

### Option 2: Raise Apoapsis by 500 km

**Results:**
- **Current Altitude**: 328.4 km
- **New Apoapsis Altitude**: 828.4 km
- **ΔV to Raise Orbit**: 0.043 km/s
- **New Injection ΔV**: 3.368 km/s (reduced from 3.411 km/s)
- **Total ΔV**: 3.411 km/s
- **ΔV Penalty**: -2.470 km/s (savings!)

**Assessment:**
- ✅ **Significant ΔV savings** (2.47 km/s)
- Higher orbit reduces injection ΔV requirement
- Cost to raise orbit (0.043 km/s) is small compared to savings
- **Recommended if time permits** orbit-raising maneuver
- **Note**: This assumes we can raise apoapsis before launch window

### Option 3: Higher-Energy Burn (v∞ + 0.5 km/s)

**Results:**
- **New v∞**: 3.128 km/s (baseline: 2.628 km/s)
- **New Injection ΔV**: 3.539 km/s
- **New Total ΔV**: 6.359 km/s
- **ΔV Penalty**: +0.478 km/s
- **New C3**: 9.784 km²/s² (baseline: 6.904 km²/s²)

**Assessment:**
- ⚠️ **Moderate ΔV penalty** (+0.48 km/s)
- Higher energy allows more direct trajectory
- May reduce arrival ΔV (faster transfer)
- **Useful if launch window is missed** and other options unavailable
- **Trade-off**: Higher cost but more flexibility

---

## Recommended Margins

### ΔV Margin
**Recommended: 16.40 km/s** (with 50% safety factor)

**Rationale:**
- Sensitivity analysis shows ΔV variations up to **10.93 km/s** for -7 day delay
- 50% safety factor applied: 10.93 × 1.5 = **16.40 km/s**
- Accounts for:
  - Launch timing uncertainties
  - v∞ variations
  - Contingency options
  - Mission robustness

**Note**: This is conservative. For typical operations, a **1-2 km/s margin** may be sufficient if launch timing is well-controlled.

### Schedule Margin
**Recommended: 7 days**

**Rationale:**
- Launch delays of ±7 days can cause significant ΔV changes
- Provides buffer for:
  - Weather delays
  - Technical issues
  - Range conflicts
  - Last-minute adjustments

**Note**: For optimal performance, aim to launch within **±1 day** of baseline.

---

## Key Findings

1. **Launch Timing is Critical**
   - Optimal window is narrow (±1 day)
   - Early launches are particularly costly (-7 days = +10.9 km/s)
   - Late launches are more forgiving (+7 days = +0.89 km/s)

2. **v∞ Sensitivity is Moderate**
   - ±0.1 km/s v∞ variation causes ~±0.024 km/s injection ΔV change
   - Total ΔV impact is small (~0.05 km/s)

3. **Contingency Options**
   - **Best**: Wait one orbit (minimal penalty, < 2 hours)
   - **Best Savings**: Raise apoapsis (saves 2.47 km/s, but requires time)
   - **Flexible**: Higher-energy burn (+0.48 km/s penalty)

4. **Design Robustness**
   - Baseline design is sensitive to launch timing
   - Early launch delays are particularly problematic
   - Late launch delays are more manageable

---

## Generated Outputs

1. **part3_sensitivity_analysis.png**
   - 4 subplots showing sensitivity to v∞ and launch delays
   - Injection ΔV vs v∞ variation
   - Total ΔV vs v∞ variation
   - Total ΔV vs Launch Delay
   - C3 vs Launch Delay

2. **part3_contingency_analysis.png**
   - 2 subplots comparing contingency options
   - ΔV Penalties (bar chart)
   - Time Penalties (bar chart)

---

## Recommendations for Mission Operations

1. **Launch Window Management**
   - Maintain tight launch window (±1 day)
   - Prioritize on-time launch to avoid large penalties
   - Have backup plans ready for delays

2. **Contingency Planning**
   - **Short delays (< 2 hours)**: Wait one orbit
   - **Medium delays (hours to days)**: Consider raising apoapsis if time permits
   - **Long delays (> 1 day)**: Accept higher ΔV penalty or reschedule

3. **ΔV Budget**
   - Allocate **1-2 km/s margin** for typical operations
   - Allocate **16.4 km/s margin** for worst-case scenarios (conservative)
   - Monitor launch timing closely to minimize penalties

4. **Schedule Management**
   - Maintain **7-day buffer** in mission timeline
   - Prioritize launch readiness to avoid delays
   - Have contingency procedures ready

---

## Conclusion

The sensitivity analysis reveals that the Earth-Mars transfer design is **moderately sensitive** to launch timing, with early launches being particularly costly. The v∞ sensitivity is relatively small. Three viable contingency options have been identified, with "wait one orbit" being the best for short delays and "raise apoapsis" offering significant ΔV savings if time permits.

The recommended margins (16.4 km/s ΔV, 7 days schedule) provide robust mission planning, though tighter margins (1-2 km/s, ±1 day) may be acceptable with good launch window management.


