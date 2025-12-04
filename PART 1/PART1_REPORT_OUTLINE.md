# PART I: ORBIT DETERMINATION - REPORT OUTLINE

## EXACT CONTENT TO INCLUDE IN YOUR REPORT

### 1. INTRODUCTION / BACKGROUND (1-2 paragraphs)
- Brief description of the problem: spacecraft detected in Earth orbit
- Objective: Determine orbit from radar measurements
- Mention the ground station location and observation epoch

### 2. GIVEN DATA (Table or Bullet List)
**Ground Station Parameters:**
- Latitude: φ = 19.4°
- Local Sidereal Time: LST = 155.4°
- Altitude: h = 3397 m

**Observation Epoch:**
- Date/Time: 2029-03-01 00:00:00 UTC

**Radar Measurements:**
- Range: ρ = 12562.3942 km
- Range rate: ρ̇ = 1.5991 km/s
- Azimuth: β = 54.126977° (from North, eastward)
- Azimuth rate: β̇ = -0.07102°/s
- Elevation: σ = -73.2846°
- Elevation rate: σ̇ = -0.02535°/s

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
- r = [6629.084, -1009.305, 120.348]

**Velocity Vector (km/s):**
- v = [1.196, 7.705, -0.305]

**Magnitudes:**
- Position magnitude: |r| = 6706.559 km
- Velocity magnitude: |v| = 7.803 km/s
- Altitude: h = 328.4 km

#### 4.2 Classical Orbital Elements
Present in a clear table:

| Element | Symbol | Value | Units |
|---------|--------|-------|-------|
| Semi-major axis | a | 6875.459 | km |
| Eccentricity | e | 0.024661 | - |
| Inclination | i | 2.465 | deg |
| RAAN | Ω | 195.983 | deg |
| Argument of periapsis | ω | 150.175 | deg |
| True anomaly | ν | 5.165 | deg |

**Note:** Positive semi-major axis and eccentricity < 1.0 indicate elliptical orbit.

#### 4.3 Energy Analysis
- Specific energy: ε = -28.987 km²/s² (negative = bound elliptical)
- Escape velocity at altitude: v_esc = 10.903 km/s
- Actual velocity: v = 7.803 km/s
- Orbit is bound (velocity < escape velocity)
- Perigee altitude: 327.767 km
- Apogee altitude: 666.878 km

#### 4.4 Ground Track Plot
- Include the ground track plot (Figure 1)
- Caption: "Ground track over multiple orbits showing Low Earth Orbit (LEO)"
- Describe key features:
  - Latitude range: -2.46° to 2.46°
  - Longitude coverage: Full globe (-179.28° to 179.82°)
  - Closed loops (elliptical orbit)
  - Nearly equatorial orbit (low inclination)
  - Orbital period: ~1.62 hours

### 5. ORBIT TYPE IDENTIFICATION (1 paragraph)

**Classification:**
- Orbit type: **Low Earth Orbit (LEO)**
- Eccentricity: e = 0.024661 < 1.0 (elliptical, nearly circular)
- Energy: ε = -28.987 km²/s² < 0 (negative, bound)
- Perigee altitude: 327.767 km
- Apogee altitude: 666.878 km
- Inclination: 2.465° (nearly equatorial)

**Discussion:**
- The computed orbit is elliptical and bound to Earth, indicating a stable Low Earth Orbit
- This is typical for a parking orbit, suitable for spacecraft operations
- The velocity (7.803 km/s) is below escape velocity (10.903 km/s), confirming the bound nature
- The low eccentricity (0.024661) indicates a nearly circular orbit
- The low inclination (2.465°) makes it nearly equatorial, optimal for interplanetary transfers

### 6. SUITABILITY ASSESSMENT FOR MARS DEPARTURE (1 paragraph)

**Assessment:**
- **Perigee altitude:** 327.767 km (above atmosphere, suitable)
- **Apogee altitude:** 666.878 km (moderate variation)
- **Inclination:** 2.465° (excellent - nearly equatorial, minimal plane change)
- **Eccentricity:** 0.024661 (low - nearly circular, stable)
- **Energy:** Negative (bound orbit, requires injection burn)

**Considerations:**
- The Low Earth Orbit is well-suited as a parking orbit for Mars departure
- Low inclination minimizes plane change requirements, reducing ΔV
- Nearly circular orbit provides predictable dynamics for injection timing
- Perigee altitude is well above atmosphere, ensuring minimal drag
- Stable, bound orbit allows for precise mission planning
- Traditional parking orbit configuration, optimal for interplanetary missions

**Advantages:**
- Low inclination reduces departure ΔV requirements
- Stable orbit enables precise timing of injection burns
- Well above atmosphere ensures long-term stability
- Suitable for mission preparation and checkout

### 7. SUMMARY / CONCLUSION (1 paragraph)
- State that orbit determination was completed successfully
- Key result: Low Earth Orbit (LEO) identified with nearly circular, low-inclination characteristics
- ECI state vector and orbital elements computed and recorded
- Ground track generated showing stable elliptical orbit
- Orbit is well-suited as a parking orbit for Mars departure
- Ready for use as initial conditions in Part II for Earth-Mars transfer design
- Low inclination (2.465°) and nearly circular orbit (e = 0.024661) provide optimal characteristics for interplanetary mission planning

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

