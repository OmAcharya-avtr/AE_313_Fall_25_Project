# Part III: Sensitivity and Contingency Analysis

## Overview

This part analyzes the robustness of the Earth-Mars transfer design by:
- **Sensitivity Analysis**: How variations in key parameters affect mission performance
- **Contingency Analysis**: Backup plans if the launch window is missed

## Requirements

### Task (a): Sensitivity Analysis
1. Recompute total ΔV for ±0.1 km/s variations in v∞
2. Evaluate ΔV and timing changes for ±1, ±3, and ±7 day launch delays
3. Present results in tables and plots

### Task (b): Contingency Analysis
1. Propose at least two operational responses if launch window is missed:
   - Wait one orbit
   - Raise apoapsis
   - Use higher-energy burn
2. Quantify associated ΔV and time penalties
3. Recommend realistic ΔV and schedule margins

## Files

- `part3_sensitivity_contingency.py` - Main analysis script
- `PART3_PLAN.md` - Detailed implementation plan

## How to Run

1. **Update baseline values** in `part3_sensitivity_contingency.py` (lines 30-37) with your Part 2 optimal transfer parameters

2. **Run the script:**
   ```bash
   python part3_sensitivity_contingency.py
   ```

3. **Review outputs:**
   - Console output with detailed results
   - `part3_sensitivity_analysis.png` - Sensitivity plots
   - `part3_contingency_analysis.png` - Contingency plots

## Dependencies

- numpy
- matplotlib
- astropy
- Part 2 modules: `lambert_izzo.py`, `orbit_propagator_const.py`

## Expected Outputs

1. **Sensitivity Analysis:**
   - v∞ variation analysis (table + plot)
   - Launch delay analysis (table + plot)
   - 4 sensitivity plots total

2. **Contingency Analysis:**
   - 3 contingency options analyzed
   - ΔV and time penalties quantified
   - Comparison plots

3. **Recommendations:**
   - Recommended ΔV margin
   - Recommended schedule margin
   - Rationale

## Notes

- Set `USE_CONST_ELEMENTS = True` for faster computation (less accurate)
- Set `USE_CONST_ELEMENTS = False` for more accurate results (slower, uses astropy ephemeris)


