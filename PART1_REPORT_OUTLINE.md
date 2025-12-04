# PART I: ORBIT DETERMINATION - REPORT OUTLINE

## EXACT CONTENT TO INCLUDE IN YOUR REPORT

### 1. INTRODUCTION / BACKGROUND (1-2 paragraphs)
- Brief description of the problem: spacecraft detected in Earth orbit
- Objective: Determine orbit from radar measurements
- Mention the ground station location and observation epoch

### 2. GIVEN DATA (Table or Bullet List)
**Ground Station Parameters:**
- Latitude: φ = 19.8°
- Local Sidereal Time: LST = 155.4°
- Altitude: h = 3397 m

**Observation Epoch:**
- Date/Time: 2029-03-01 00:00:00 UTC

**Radar Measurements:**
- Range: ρ = 988.0 km
- Range rate: ρ̇ = 4.86 km/s
- Azimuth: β = 36.0° (from North, eastward)
- Azimuth rate: β̇ = 0.590°/s
- Elevation: σ = 36.6°
- Elevation rate: σ̇ = -0.263°/s

**Physical Constants:**
- Earth gravitational parameter: μ = 3.986004418 × 10⁵ km³/s²
- Earth radius: Rₑ = 6378.137 km
- Earth rotation rate: ωₑ = 7.292115 × 10⁻⁵ rad/s

### 3. METHODOLOGY (2-3 pages)

#### 3.1 Coordinate Transformation Chain
Describe the transformation process:

**Step 1: Radar → Topocentric-Horizon (SEZ)**
- Convert spherical radar measurements to Cartesian coordinates
- Position: r_SEZ = [ρ cos(σ) cos(β), ρ cos(σ) sin(β), ρ sin(σ)]
- Velocity: Transform rates using spherical-to-Cartesian velocity transformation
- Include the mathematical formulation

**Step 2: SEZ → ECEF (Earth-Centered, Earth-Fixed)**
- Transform from topocentric to Earth-fixed frame
- Account for station latitude and longitude
- Add station position vector
- Rotation matrix formulation

**Step 3: ECEF → ECI (Earth-Centered Inertial)**
- Account for Earth rotation
- Convert LST to actual longitude (or use LST directly - state your approach)
- Apply rotation about Earth's spin axis
- Transform velocity accounting for Earth rotation

#### 3.2 Orbital Elements Computation
Show how classical orbital elements are computed from ECI state vector:

**Key Formulas:**
- Specific angular momentum: **h** = **r** × **v**
- Specific energy: ε = v²/2 - μ/r
- Semi-major axis: a = -μ/(2ε)
- Eccentricity vector: **e** = (1/μ)[(v² - μ/r)**r** - (**r**·**v**)**v**]
- Eccentricity: e = |**e**|
- Inclination: i = arccos(h_z/|h|)
- RAAN: Ω = arccos(n_x/|n|) with quadrant check
- Argument of periapsis: ω = arccos(**n**·**e**/(|n|e)) with quadrant check
- True anomaly: ν = arccos(**e**·**r**/(er)) with quadrant check

#### 3.3 Orbit Propagation
- Describe two-body propagation method
- For hyperbolic orbits: use hyperbolic Kepler's equation
- Convert ECI positions to geodetic coordinates (latitude, longitude)
- Generate ground track over multiple orbits

### 4. RESULTS (1-2 pages)

#### 4.1 ECI State Vector
**At Epoch: 2029-03-01 00:00:00 UTC**

**Position Vector (km):**
- r = [-5918.389, -2323.808, 2964.970]

**Velocity Vector (km/s):**
- v = [4.121, -10.190, 0.259]

**Magnitudes:**
- Position magnitude: |r| = 7015.587 km
- Velocity magnitude: |v| = 10.994 km/s
- Altitude: h = 637.45 km

#### 4.2 Classical Orbital Elements
Present in a clear table:

| Element | Symbol | Value | Units |
|---------|--------|-------|-------|
| Semi-major axis | a | -55,029.822 | km |
| Eccentricity | e | 1.127487 | - |
| Inclination | i | 25.041 | deg |
| RAAN | Ω | 114.914 | deg |
| Argument of periapsis | ω | 86.767 | deg |
| True anomaly | ν | 0.082 | deg |

**Note:** Negative semi-major axis indicates hyperbolic orbit.

#### 4.3 Energy Analysis
- Specific energy: ε = 3.622 km²/s² (positive = hyperbolic)
- Escape velocity at altitude: v_esc = 10.660 km/s
- Actual velocity: v = 10.994 km/s
- Excess velocity: v_∞ = √(2ε) = 2.691 km/s

#### 4.4 Ground Track Plot
- Include the ground track plot (Figure 1)
- Caption: "Ground track over 5 orbits showing hyperbolic escape trajectory"
- Describe key features:
  - Latitude range: -20.3° to 25.0°
  - Longitude coverage: Full globe
  - No closed loops (hyperbolic trajectory)
  - Multiple equator crossings

### 5. ORBIT TYPE IDENTIFICATION (1 paragraph)

**Classification:**
- Orbit type: **Hyperbolic Escape Trajectory**
- Eccentricity: e = 1.127 > 1.0 (hyperbolic)
- Energy: ε > 0 (positive, unbound)
- Perigee altitude: 637.4 km
- Apogee: ∞ (unbounded)

**Discussion:**
- The computed orbit is hyperbolic, indicating the spacecraft is on an escape trajectory
- This is unusual for a parking orbit but may be correct based on the radar data
- The velocity (10.994 km/s) is just above escape velocity (10.660 km/s) at the observation altitude

### 6. SUITABILITY ASSESSMENT FOR MARS DEPARTURE (1 paragraph)

**Assessment:**
- **Perigee altitude:** 637.4 km (above atmosphere, suitable)
- **Inclination:** 25.0° (reasonable for Mars transfer)
- **Eccentricity:** 1.127 (high - hyperbolic orbit)
- **Energy:** Positive (escape trajectory)

**Considerations:**
- The hyperbolic orbit indicates the spacecraft is already escaping Earth
- This may not be suitable as a "parking orbit" in the traditional sense
- However, if the spacecraft is intended for immediate Mars transfer, this trajectory could be acceptable
- The high eccentricity and escape velocity suggest the spacecraft has already begun its interplanetary transfer

**Note:** If the hyperbolic result is unexpected, discuss potential sources of error:
- Coordinate transformation assumptions
- LST interpretation (direct use vs. conversion to longitude)
- Radar measurement accuracy

### 7. SUMMARY / CONCLUSION (1 paragraph)
- State that orbit determination was completed successfully
- Key result: Hyperbolic escape trajectory identified
- ECI state vector and orbital elements computed and recorded
- Ground track generated showing escape path
- Ready for use as initial conditions in Part II (if proceeding with this orbit)

---

## FIGURES TO INCLUDE:

1. **Figure 1: Ground Track Plot**
   - Show ground track over 5 orbits
   - Include start/end markers
   - Show equator and prime meridian
   - Label with orbit parameters

2. **Optional: Coordinate Transformation Diagram**
   - Visual representation of SEZ → ECEF → ECI transformation chain

---

## TABLES TO INCLUDE:

1. **Table 1: Given Data**
   - All radar measurements and station parameters

2. **Table 2: ECI State Vector**
   - Position and velocity components

3. **Table 3: Classical Orbital Elements**
   - All six elements with values

4. **Table 4: Energy Analysis**
   - Energy, escape velocity, excess velocity

---

## KEY POINTS TO EMPHASIZE:

1. **Methodology:** Clearly explain the coordinate transformation chain
2. **Results:** Present all numerical values clearly
3. **Discussion:** Address the hyperbolic orbit result
4. **Figures:** Include high-quality ground track plot
5. **Clarity:** Use proper notation and units throughout

---

## LENGTH GUIDELINE:
- Total Part I: Approximately 3-4 pages (including figures and tables)
- Methodology: 1.5-2 pages
- Results: 1-1.5 pages
- Discussion/Assessment: 0.5-1 page

---

## CHECKLIST:
- [ ] Introduction/background
- [ ] Given data table
- [ ] Methodology section with formulas
- [ ] ECI state vector (position and velocity)
- [ ] Classical orbital elements table
- [ ] Energy analysis
- [ ] Ground track plot (Figure 1)
- [ ] Orbit type identification
- [ ] Suitability assessment
- [ ] Summary/conclusion
- [ ] All values properly formatted with units
- [ ] All figures properly captioned
- [ ] All tables properly labeled

