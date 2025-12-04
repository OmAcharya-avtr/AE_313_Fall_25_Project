# Part II: Earth-Mars Transfer Design

## Overview

Part II of the AE 313 project focuses on designing and analyzing the Earth-Mars transfer trajectory. This includes generating pork-chop plots, computing injection ΔV, determining burn timing, and creating trajectory visualizations.

## Requirements

The script requires the same dependencies as Part I:
- numpy >= 1.21.0
- matplotlib >= 3.5.0
- astropy >= 5.0.0

## Part I Results Used

The script uses the following results from Part I:
- **Epoch**: 2029-03-01 00:00:00 UTC
- **ECI Position**: [6629.084382, -1009.304760, 120.347619] km
- **ECI Velocity**: [1.195801, 7.705302, -0.304701] km/s

## Running Part II

```bash
cd "PART 2 "
python part2_earth_mars_transfer.py
```

## Tasks Completed

### (a) Pork-Chop Plot Generation
- Generates pork-chop plot for Earth-Mars transfers in 2029
- Evaluates launch dates from March to October 2029
- Computes C3 (characteristic energy) and v∞ (hyperbolic excess velocity)
- Identifies optimal transfer window

### (b) Injection ΔV Calculation
- Computes required ΔV from parking orbit
- Uses formulas:
  - `vp = sqrt(μ * (2/r - 1/ap))`
  - `vreq = sqrt(v∞² + 2μ/r)`
  - `ΔV = vreq - vp`
- Accounts for hyperbolic parking orbit

### (c) Burn Location and Timing
- Determines optimal burn location within orbit
- Computes orbital period and phasing
- Aligns burn timing with selected launch epoch

### (d) Heliocentric Frame Patching
- Transforms post-burn state to heliocentric frame
- Verifies transfer arrival conditions
- Computes v∞ at Mars arrival

### (e) Trajectory Visualization
- Creates comprehensive trajectory plot showing:
  - Parking orbit and injection burn (ECI frame)
  - Heliocentric transfer trajectory (top view)
  - Heliocentric transfer trajectory (3D view)
  - Transfer summary with key parameters

## Output Files

1. **porkchop_plot.png**: Pork-chop plot showing C3 and time of flight
2. **trajectory_plot.png**: Combined trajectory visualization
3. **part2_results.txt**: Detailed results and parameters

## Key Features

- **Lambert Transfer Solver**: Implements universal variable method for solving Lambert's problem
  - Improved error handling and validation based on best practices
  - Reference: [interplanetary-porkchop](https://github.com/jeremyengels/interplanetary-porkchop)
- **Planetary Ephemeris**: Uses astropy to get accurate Earth and Mars positions (more accurate than constant orbital elements)
- **Pork-Chop Analysis**: Evaluates multiple launch/arrival combinations to find optimal transfer
- **Comprehensive Visualization**: Multiple views of the transfer trajectory

## Notes

- The parking orbit from Part I is hyperbolic (e = 1.127), which is unusual but handled correctly
- The script uses JPL ephemeris when available, with fallback to built-in ephemeris
- Lambert transfer solver uses iterative Newton's method for accuracy
- Transfer verification includes arrival v∞ calculation

## Next Steps

After completing Part II, proceed to Part III for sensitivity and contingency analysis.

