# Part I: Orbit Determination - Step-by-Step Process

## Overview
Convert radar measurements to ECI state vectors, compute orbital elements, and characterize the orbit.

## Step-by-Step Process

### Step 1: Convert Radar Data to Topocentric-Horizon Coordinates
Convert the radar measurements (range, azimuth, elevation) to position and velocity in the topocentric-horizon (SEZ) frame:

**Position in SEZ frame:**
- S (South): ρ × cos(σ) × cos(β)
- E (East): ρ × cos(σ) × sin(β)
- Z (Zenith): ρ × sin(σ)

**Velocity in SEZ frame:**
- Convert rates to Cartesian components using spherical coordinate transformations

### Step 2: Transform SEZ to ECEF (Earth-Centered, Earth-Fixed)
Transform from topocentric-horizon to ECEF coordinates:
- Account for station latitude and longitude
- Apply rotation matrices for SEZ → ECEF transformation
- Add station position vector in ECEF

### Step 3: Transform ECEF to ECI (Earth-Centered Inertial)
Convert from ECEF to ECI:
- Account for Earth rotation
- Use Greenwich Sidereal Time (GST) or convert LST to GST
- Apply rotation about Earth's spin axis
- Account for precession/nutation if needed (may be negligible for this project)

### Step 4: Compute Classical Orbital Elements
From ECI position (r) and velocity (v) vectors, compute:
- **a** (semi-major axis)
- **e** (eccentricity)
- **i** (inclination)
- **Ω** (right ascension of ascending node)
- **ω** (argument of periapsis)
- **ν** (true anomaly)

**Key formulas:**
- Specific angular momentum: **h** = **r** × **v**
- Specific energy: ε = v²/2 - μ/r
- Semi-major axis: a = -μ/(2ε) (for elliptical orbits)
- Eccentricity vector: **e** = (1/μ)[(v² - μ/r)**r** - (**r**·**v**)**v**]
- Eccentricity: e = |**e**|

### Step 5: Propagate Orbit and Plot Ground Track
- Use orbital mechanics equations (Kepler's equation, two-body propagation)
- Convert ECI positions to geodetic coordinates (latitude, longitude)
- Plot ground track over several orbits (typically 3-5 orbits)
- Show Earth map with orbit path

### Step 6: Identify Orbit Type and Assess Suitability
- Determine if orbit is LEO, MEO, GEO, etc.
- Check if orbit can serve as parking orbit for Mars departure:
  - Consider energy requirements
  - Check inclination constraints
  - Assess altitude/eccentricity

### Step 7: Record Orbit Parameters at Epoch
- Save the ECI state vector (r, v) at epoch
- Record all six orbital elements
- This will be used as initial condition for Part II

## Key Constants Needed
- Earth gravitational parameter: μ = 3.986004418 × 10⁵ km³/s²
- Earth radius: Rₑ = 6378.137 km
- Earth rotation rate: ωₑ = 7.292115 × 10⁻⁵ rad/s

## Deliverables for Part I
1. ECI state vector (position and velocity)
2. Classical orbital elements (a, e, i, Ω, ω, ν)
3. Ground track plot
4. Orbit type identification and suitability assessment


