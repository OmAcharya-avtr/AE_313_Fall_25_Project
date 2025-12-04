# AE 313 Project: Earth-Mars Transfer Design

## Project Overview

This project involves planning an Earth-Mars transfer mission for a spacecraft detected in Earth orbit. The project is divided into three main parts:

1. **Part I**: Orbit Determination (OD) - Convert radar measurements to orbital elements
2. **Part II**: Earth-Mars Transfer Design - Design the transfer trajectory and injection burn
3. **Part III**: Sensitivity and Contingency Analysis - Evaluate robustness of the mission

## Part I: Orbit Determination

### Objective
Convert radar measurements from a ground station into Earth-Centered Inertial (ECI) state vectors and compute classical orbital elements.

### Given Data
- **Ground Station**: Latitude 19.4°, LST 155.4°, Altitude 3397 m
- **Epoch**: 2029-03-01 00:00:00 UTC
- **Radar Measurements**:
  - Range: 12562.3942 km
  - Range rate: 1.5991 km/s
  - Azimuth: 54.126977°
  - Azimuth rate: -0.07102°/s
  - Elevation: -73.2846°
  - Elevation rate: -0.02535°/s

### Deliverables
1. ECI state vector (position and velocity)
2. Classical orbital elements (a, e, i, Ω, ω, ν)
3. Ground track plot over several orbits
4. Orbit type identification and suitability assessment

## Setup

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run Part I
```bash
python part1_orbit_determination.py
```

## Files

- `part1_orbit_determination.py`: Main implementation script for Part I
- `part1_guide.md`: Detailed step-by-step guide
- `requirements.txt`: Python package dependencies

## Notes

- The code provides a framework for Part I but may need refinement for:
  - Accurate station longitude calculation from LST
  - Complete orbit propagation with proper coordinate transformations
  - Ground track plotting with map projection
  - Full perifocal to ECI transformation

## Next Steps

After completing Part I:
1. Verify orbital elements are reasonable
2. Generate ground track plot
3. Assess orbit suitability for Mars departure
4. Proceed to Part II (Earth-Mars transfer design)


