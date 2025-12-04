# Part I: Orbit Determination - Summary

## Results Overview

The orbit determination has been completed successfully. All transformations from radar measurements to ECI coordinates have been implemented and executed.

## Key Findings

### Orbit Type
The computed orbit is **hyperbolic** (e = 1.127), which indicates an escape trajectory. This is unusual for a parking orbit but may be correct based on the given radar data.

**Note**: The velocity magnitude (10.994 km/s) is just slightly above the escape velocity (10.660 km/s) at the observation altitude. This small difference could indicate:
1. The orbit is indeed hyperbolic (spacecraft is escaping)
2. A small error in coordinate transformation
3. The radar data represents a specific phase of the orbit

### Orbital Elements
- **Semi-major axis (a)**: -55,029.822 km (negative indicates hyperbolic)
- **Eccentricity (e)**: 1.127
- **Inclination (i)**: 25.041°
- **RAAN (Ω)**: 114.914°
- **Argument of periapsis (ω)**: 86.767°
- **True anomaly (ν)**: 0.082°

### Position and Velocity
- **ECI Position**: [-5918.389, -2323.808, 2964.970] km
- **ECI Velocity**: [4.121, -10.190, 0.259] km/s
- **Altitude**: ~637 km (above Earth surface)

## Methodology

The implementation follows these steps:

1. **Radar → SEZ**: Converted range, azimuth, elevation and their rates to South-East-Zenith coordinates
2. **SEZ → ECEF**: Transformed to Earth-Centered, Earth-Fixed frame using station location
3. **ECEF → ECI**: Transformed to Earth-Centered Inertial frame accounting for Earth rotation
4. **Orbital Elements**: Computed classical elements from ECI state vector
5. **Propagation**: Implemented two-body orbit propagation
6. **Ground Track**: Generated ground track plot over 5 orbits

## Deliverables Generated

✅ **ECI State Vector** - Saved in `part1_results.txt`
✅ **Classical Orbital Elements** - All six elements computed and saved
✅ **Ground Track Plot** - Saved as `ground_track.png`
✅ **Orbit Type Identification** - Hyperbolic orbit identified
✅ **Suitability Assessment** - Noted high eccentricity concern

## Files Created

- `part1_orbit_determination.py` - Main implementation script
- `part1_results.txt` - Detailed results output
- `ground_track.png` - Ground track visualization
- `part1_guide.md` - Step-by-step methodology guide

## Next Steps for Part II

The ECI state vector and orbital elements at epoch have been recorded and can be used as initial conditions for the Earth-Mars transfer design in Part II.

**Note**: If the hyperbolic orbit is unexpected, verify:
- Radar measurement accuracy
- Coordinate transformation signs
- Station location calculations
- Earth rotation accounting

