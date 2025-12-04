# MATLAB Code Analysis - interplanetary-porkchop

## Overview

This document analyzes the MATLAB implementation from the [interplanetary-porkchop repository](https://github.com/jeremyengels/interplanetary-porkchop) and how it compares to our Python implementation.

## Key Components

### 1. Lambert Solver (`lambert.m`)

**Two-Stage Approach:**
1. **Izzo's Algorithm** (primary, fast)
   - Uses transformed variable: `X = log(1 + cos(α/2))` for single revolution
   - Uses `X = tan(cos(α/2)*π/2)` for multi-revolution
   - Newton-Raphson iteration
   - Very fast but can fail for complex cases

2. **Lancaster & Blanchard** (fallback, robust)
   - Uses Halley's method (3rd order convergence)
   - More robust but slower
   - Handles edge cases better

**Key Features:**
- Non-dimensional units (normalizes by r1)
- Handles both short way and long way (via sign of time of flight)
- Handles multiple revolutions (m parameter)
- Returns exit flags for error handling

### 2. Universal Variables (`lambert_universal_variables.m`)

**Simpler Implementation:**
- Uses Stumpff functions (C2, C3)
- Binary search on ψ (universal variable)
- Less robust than Izzo's method
- Used as alternative/backup

### 3. Orbit Propagator (`OrbitPropogator.m`)

**Constant Orbital Elements Approach:**
- Uses J2000 mean orbital elements
- Applies first-order secular rates (centennial rates)
- Computes mean anomaly: `M = M_J2000 + (2π/T) * t`
- Solves Kepler's equation
- Transforms from perifocal to heliocentric equatorial

**Advantages:**
- Simple and fast
- No external dependencies
- Good for educational purposes

**Disadvantages:**
- Less accurate for long-term predictions
- Doesn't account for perturbations

### 4. Interplanetary Transfer (`interplanetary_transfer.m`)

**Main Function:**
```matlab
function [DV_1, DV_2] = interplanetary_transfer(date1, date2, planet1, planet2, tm)
```

**Process:**
1. Get planet positions at departure and arrival
2. Solve Lambert's problem
3. Compute ΔV for departure: `DV_1 = ||v_planet1 - v1||`
4. Compute ΔV for arrival: `DV_2 = ||v_planet2 - v2||`
5. Returns both short way (tm=1) and long way (tm=-1)

### 5. Pork-Chop Generator (`porkchop_generator.m`)

**Key Features:**
- Loops through departure and arrival date grids
- Computes both short and long way solutions
- Stores minimum ΔV for each date pair
- Uses contour plots (not scatter plots)
- Removes invalid transfers (negative time)

## Comparison with Our Python Implementation

| Feature | MATLAB (Reference) | Our Python Implementation |
|---------|-------------------|-------------------------|
| **Lambert Solver** | Izzo's + Lancaster-Blanchard | Universal Variables (improved) |
| **Planetary Ephemeris** | Constant elements (J2000) | Astropy (JPL/built-in) |
| **Accuracy** | Good for short-term | Better for specific dates |
| **Short/Long Way** | Both computed | Only prograde (short way) |
| **Visualization** | Contour plots | Scatter plots |
| **Error Handling** | Exit flags | Try/except with validation |

## Key Insights for Improvement

### 1. Lambert Solver Robustness
- **Their approach**: Two-stage solver (fast + robust fallback)
- **Our improvement**: Added multiple initial guesses and better validation
- **Future**: Could implement Izzo's algorithm in Python

### 2. Short vs Long Way
- **Their approach**: Computes both, takes minimum
- **Our approach**: Only computes prograde (short way)
- **Improvement needed**: Add long way computation

### 3. Visualization
- **Their approach**: Contour plots show energy levels clearly
- **Our approach**: Scatter plots with color mapping
- **Improvement**: Could add contour plots for better visualization

### 4. Planetary Propagation
- **Their approach**: Simple, fast, educational
- **Our approach**: More accurate but requires astropy
- **Trade-off**: Accuracy vs simplicity

## Recommendations

1. **Add Long Way Computation**: Compute both short and long way, take minimum
2. **Improve Visualization**: Add contour plots alongside scatter plots
3. **Better Error Handling**: Use exit flags like MATLAB version
4. **Optional Orbital Elements**: Add option to use constant elements for comparison

## Code Translation Notes

### Key MATLAB → Python Conversions

**Non-dimensional units:**
```matlab
r1 = sqrt(r1vec*r1vec.');
V = sqrt(muC/r1);
r1vec = r1vec/r1;
r2vec = r2vec/r1;
```

**Python equivalent:**
```python
r1 = np.linalg.norm(r1vec)
V = np.sqrt(mu / r1)
r1vec = r1vec / r1
r2vec = r2vec / r1
```

**Cross product:**
```matlab
crossprd = [r1vec(2)*r2vec(3) - r1vec(3)*r2vec(2), ...]
```

**Python equivalent:**
```python
crossprd = np.cross(r1vec, r2vec)
```

## References

1. Izzo, D. "Revisiting Lambert's Problem" - ESA Advanced Concepts Team
2. Lancaster, E.R. and Blanchard, R.C. "A unified form of Lambert's theorem" - NASA TN D-5368, 1969
3. Gooding, R.H. "A procedure for the solution of Lambert's orbital boundary-value problem" - Celestial Mechanics, 1990


