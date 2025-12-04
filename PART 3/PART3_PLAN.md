# Part III: Sensitivity and Contingency Analysis - Implementation Plan

## Overview

Part III analyzes the robustness of the Earth-Mars transfer design from Part II by:
1. **Sensitivity Analysis**: Evaluating how variations in key parameters affect mission performance
2. **Contingency Analysis**: Developing backup plans if the launch window is missed

---

## Step-by-Step Implementation Plan

### **STEP 1: Setup and Baseline Parameters** ✅

**What we need:**
- Load optimal transfer parameters from Part 2:
  - Launch date: `2029-09-02` (or your optimal date)
  - Arrival date: `2030-05-10` (or your optimal date)
  - v∞ (hyperbolic excess velocity): `2.486 km/s`
  - C3 (characteristic energy): `6.181 km²/s²`
  - Total ΔV: `5.881 km/s`
  - Time of Flight: `250 days`

- Load Part 1 parking orbit state:
  - Position: `[6629.084382, -1009.304760, 120.347619] km`
  - Velocity: `[1.195801, 7.705302, -0.304701] km/s`

**How we do it:**
- Define baseline constants at the top of the script
- These values are used as reference for all sensitivity calculations

---

### **STEP 2: Sensitivity Analysis - v∞ Variations** ✅

**Task (a) - Part 1: v∞ Sensitivity**

**What we do:**
1. Vary v∞ by ±0.1 km/s around baseline (test: -0.1, -0.05, 0, +0.05, +0.1 km/s)
2. For each variation:
   - Compute new injection ΔV from parking orbit
   - Recompute transfer trajectory (solve Lambert's problem)
   - Compute new arrival ΔV at Mars
   - Calculate new total ΔV

**Mathematical approach:**
- Injection ΔV formula: `v_req = √(v∞² + 2μ/r)`, then `ΔV = v_req - v_parking`
- For transfer, we solve Lambert's problem with the same launch/arrival dates
- Scale transfer velocity to match desired v∞

**Output:**
- Table showing: v∞ variation → Injection ΔV → Total ΔV
- Plot: ΔV vs v∞ variation

**Expected results:**
- Higher v∞ → Higher injection ΔV
- Total ΔV increases with v∞ (but relationship may be non-linear)

---

### **STEP 3: Sensitivity Analysis - Launch Delays** ✅

**Task (a) - Part 2: Launch Delay Sensitivity**

**What we do:**
1. Test launch delays: ±1, ±3, ±7 days
2. For each delay:
   - Shift launch date by delay amount
   - Keep same Time of Flight (TOF) → arrival date shifts
   - Recompute Earth/Mars positions at new dates
   - Solve Lambert's problem for new geometry
   - Compute new ΔV requirements
   - Compute new arrival conditions

**Mathematical approach:**
- New launch date: `launch_new = launch_baseline + delay`
- New arrival date: `arrival_new = launch_new + TOF_baseline`
- Get Earth position at new launch date
- Get Mars position at new arrival date
- Solve Lambert's problem: `Lambert(r_earth_new, r_mars_new, TOF)`
- Compute ΔV: `ΔV = ||v_earth - v_transfer|| + ||v_mars - v_transfer||`

**Output:**
- Table showing: Delay → New Launch → New Arrival → ΔV Change → C3 Change
- Plot: ΔV vs Launch Delay, C3 vs Launch Delay

**Expected results:**
- Launch delays cause geometry changes → ΔV changes
- Some delays may be beneficial (lower ΔV)
- Some delays may be costly (higher ΔV)
- Arrival date shifts proportionally

---

### **STEP 4: Contingency Analysis - Option 1: Wait One Orbit** ✅

**Task (b) - Contingency Option 1**

**What we do:**
1. Compute parking orbit period
2. Calculate new launch date (one period later)
3. Keep same TOF → new arrival date
4. Recompute transfer for new dates
5. Quantify ΔV and time penalties

**Mathematical approach:**
- Orbital period: `T = 2π√(a³/μ)`
- New launch: `launch_new = launch_baseline + T`
- New arrival: `arrival_new = launch_new + TOF_baseline`
- Compute transfer ΔV for new dates
- Penalty: `ΔV_penalty = ΔV_new - ΔV_baseline`
- Time penalty: `T` (orbital period in days)

**Output:**
- Orbital period (hours/days)
- New launch/arrival dates
- ΔV penalty
- Time penalty

**Expected results:**
- Time penalty = orbital period (~1.5-2 hours for LEO)
- ΔV penalty depends on geometry at new launch date
- May be beneficial or costly depending on timing

---

### **STEP 5: Contingency Analysis - Option 2: Raise Apoapsis** ✅

**Task (b) - Contingency Option 2**

**What we do:**
1. Increase parking orbit energy by raising apoapsis
2. Compute ΔV to raise orbit
3. Compute new injection ΔV from higher orbit
4. Quantify total ΔV cost

**Mathematical approach:**
- Current orbit: `a_current = (r_perigee + r_apoapsis) / 2`
- New orbit: `a_new = (r_perigee + r_apoapsis_new) / 2`
- Velocity at perigee: `v_new = √(μ(2/r_p - 1/a_new))`
- ΔV to raise: `ΔV_raise = v_new - v_current`
- New injection ΔV: `ΔV_injection_new = f(v∞, r_new, v_new)`
- Total: `ΔV_total = ΔV_raise + ΔV_injection_new`

**Output:**
- New apoapsis altitude
- ΔV to raise orbit
- New injection ΔV
- Total ΔV penalty

**Expected results:**
- Higher orbit → lower injection ΔV (more energy)
- But cost to raise orbit may offset savings
- Net result depends on specific values

---

### **STEP 6: Contingency Analysis - Option 3: Higher-Energy Burn** ✅

**Task (b) - Contingency Option 3**

**What we do:**
1. Use higher v∞ to reach Mars (more direct trajectory)
2. Compute increased injection ΔV
3. Recompute transfer with higher energy
4. Quantify ΔV cost

**Mathematical approach:**
- Increase v∞: `v∞_new = v∞_baseline + Δv∞`
- New injection ΔV: `ΔV_injection = √(v∞² + 2μ/r) - v_parking`
- Recompute transfer (may need iterative solution)
- Total ΔV: `ΔV_total = ΔV_injection + ΔV_arrival`

**Output:**
- New v∞
- New injection ΔV
- New total ΔV
- ΔV penalty

**Expected results:**
- Higher v∞ → Higher injection ΔV
- May reduce arrival ΔV (faster transfer)
- Net effect depends on balance

---

### **STEP 7: Visualization and Reporting** ✅

**What we create:**
1. **Sensitivity Plots:**
   - Injection ΔV vs v∞ variation
   - Total ΔV vs v∞ variation
   - Total ΔV vs Launch Delay
   - C3 vs Launch Delay

2. **Contingency Plots:**
   - ΔV Penalties for each option (bar chart)
   - Time Penalties for each option (bar chart)

3. **Summary Tables:**
   - Sensitivity results table
   - Contingency comparison table

4. **Recommendations:**
   - Recommended ΔV margin
   - Recommended schedule margin
   - Rationale based on analysis

---

## Key Functions in the Code

### Sensitivity Functions:
- `sensitivity_vinf_analysis()` - Analyzes v∞ variations
- `sensitivity_launch_delay_analysis()` - Analyzes launch delays
- `plot_sensitivity_results()` - Creates sensitivity plots

### Contingency Functions:
- `contingency_wait_one_orbit()` - Option 1: Wait one period
- `contingency_raise_apoapsis()` - Option 2: Raise apoapsis
- `contingency_higher_energy_burn()` - Option 3: Higher-energy burn
- `plot_contingency_results()` - Creates contingency plots

### Helper Functions:
- `compute_transfer_dv()` - Computes ΔV for given launch/arrival dates
- `compute_injection_dv()` - Computes injection ΔV from parking orbit
- `compute_orbital_period()` - Computes orbital period
- `get_planet_position()` - Gets planet ephemeris
- `lambert_solve()` - Solves Lambert's problem

---

## Expected Deliverables

1. ✅ **Sensitivity Analysis Results:**
   - Table: v∞ variations and ΔV changes
   - Table: Launch delays and ΔV/timing changes
   - Plots: 4 sensitivity plots

2. ✅ **Contingency Analysis Results:**
   - Three contingency options analyzed
   - ΔV and time penalties quantified
   - Comparison plots

3. ✅ **Recommendations:**
   - ΔV margin: ~0.5-1.0 km/s (based on analysis)
   - Schedule margin: ~7 days (based on analysis)
   - Rationale provided

---

## How to Run

1. **Update Baseline Values:**
   - Open `part3_sensitivity_contingency.py`
   - Update baseline parameters (lines 30-37) with your Part 2 optimal values

2. **Run the Script:**
   ```bash
   cd "PART 3"
   python part3_sensitivity_contingency.py
   ```

3. **Review Output:**
   - Console output with detailed results
   - `part3_sensitivity_analysis.png` - Sensitivity plots
   - `part3_contingency_analysis.png` - Contingency plots

---

## Notes

- The script uses the same Lambert solver and ephemeris methods as Part 2
- Set `USE_CONST_ELEMENTS = True` for faster computation (less accurate)
- Set `USE_CONST_ELEMENTS = False` for more accurate results (slower)
- All results are saved as PNG files for inclusion in report

---

## Next Steps After Running

1. Review the sensitivity results - understand how robust the design is
2. Compare contingency options - which is best for your mission?
3. Document recommendations - what margins should be used?
4. Include results in final report (Part III section)


