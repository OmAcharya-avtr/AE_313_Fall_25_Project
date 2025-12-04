# PART II: EARTH-MARS TRANSFER DESIGN - REPORT OUTLINE

## EXACT CONTENT TO INCLUDE IN YOUR REPORT

### 1. INTRODUCTION / BACKGROUND (1-2 paragraphs)
- Brief description: Design Earth-Mars transfer trajectory using parking orbit from Part I
- Objective: Generate pork-chop plots, identify optimal launch window, compute injection ΔV
- Mention the use of Lambert's problem solver and planetary ephemeris
- Reference Part I results (ECI state vector at epoch 2029-03-01)

### 2. GIVEN DATA (Table or Bullet List)

**Part I Results (Parking Orbit):**
- Epoch: 2029-03-01 00:00:00 UTC
- ECI Position: r = [6629.084382, -1009.304760, 120.347619] km
- ECI Velocity: v = [1.195801, 7.705302, -0.304701] km/s
- Orbit Type: Low Earth Orbit (LEO)
- Altitude: ~327-667 km
- Eccentricity: e = 0.024661

**Physical Constants:**
- Earth gravitational parameter: μ_E = 3.986004418 × 10⁵ km³/s²
- Sun gravitational parameter: μ_S = 1.32712440018 × 10¹¹ km³/s²
- Earth radius: R_E = 6378.137 km
- Astronomical Unit: AU = 1.495978707 × 10⁸ km

**Launch Window:**
- Start Date: 2029-03-01
- End Date: 2029-10-31
- Time of Flight Range: 100-500 days

### 3. METHODOLOGY (2-3 pages)

#### 3.1 Planetary Ephemeris
Describe two approaches used:

**Method 1: Constant Orbital Elements (J2000)**
- Use J2000 mean orbital elements for Earth and Mars
- Apply first-order secular rates for Earth
- Propagate using Kepler's equation
- Advantages: Fast, simple, good for educational purposes
- Disadvantages: Less accurate, doesn't account for perturbations

**Method 2: Astropy Ephemeris (JPL/Built-in)**
- Use high-fidelity planetary ephemeris
- Accounts for planetary perturbations
- More accurate for specific dates
- Advantages: High accuracy, realistic results
- Disadvantages: Slower computation, requires external library

#### 3.2 Lambert's Problem Solution
**Izzo's Algorithm:**
- Robust Lambert solver using transformed variables
- Handles both elliptical and hyperbolic orbits
- Computes both short way and long way solutions
- Selects minimum energy solution
- Non-dimensional units for numerical stability
- Reference: Izzo, D. "Revisiting Lambert's Problem" - ESA Advanced Concepts Team

**Mathematical Formulation:**
- Given: Initial position r₁, final position r₂, time of flight Δt
- Find: Initial velocity v₁ and final velocity v₂
- Solution method: Newton-Raphson iteration on transformed variables
- Handles single and multi-revolution cases

#### 3.3 Pork-Chop Plot Generation
**Grid Generation:**
- Launch dates: Uniformly spaced across launch window
- Arrival dates: Time of flight range (100-500 days)
- Grid resolution: 200×200 points (40,000 calculations)
- For each (launch, arrival) pair:
  1. Get Earth position at launch date
  2. Get Mars position at arrival date
  3. Compute time of flight
  4. Solve Lambert's problem
  5. Compute departure and arrival ΔV
  6. Store results in grid

**ΔV Calculation:**
- Departure ΔV: ||v_Earth - v_transfer||
- Arrival ΔV: ||v_Mars - v_transfer||
- Total ΔV: ΔV_departure + ΔV_arrival
- C3 (Characteristic Energy): v_∞²
- v_∞ (Hyperbolic Excess Velocity): ||v_transfer - v_planet||

#### 3.4 Injection ΔV from Parking Orbit
**Calculation Method:**
- Required v_∞ from pork-chop analysis
- Parking orbit state: r_parking, v_parking
- Required velocity: v_req = √(v_∞² + 2μ_E/r)
- Parking orbit velocity: v_parking (from Part I)
- Injection ΔV: ΔV = ||v_req - v_parking||
- Account for plane change if necessary

### 4. RESULTS (2-3 pages)

#### 4.1 Pork-Chop Plot Analysis
**Constant Elements Method (J2000):**
- Grid resolution: 200×200 points
- Valid solutions: ~40,000 calculations
- Optimal transfer identified

**Optimal Transfer Parameters:**
- Launch Date: 2029-09-05
- Arrival Date: 2030-04-22
- Time of Flight: 228.6 days
- Departure ΔV: 2.628 km/s
- Arrival ΔV: 3.253 km/s
- Total ΔV: 5.881 km/s
- C3: 6.904 km²/s²
- v_∞ (departure): 2.628 km/s

**Pork-Chop Plot Features:**
- Two distinct launch windows visible
- Primary window: Late August - Early September 2029
- Secondary window: Smaller, higher energy
- Optimal region shows tight contours (steep gradient)
- ΔV ranges from ~5.9 km/s (optimal) to >14 km/s (unfavorable)

#### 4.2 Comparison: Ephemeris vs Constant Elements
Present comparison table:

| Metric | Ephemeris | Constant Elements | Difference |
|--------|-----------|------------------|------------|
| Optimal C3 | 11.900 km²/s² | 6.181 km²/s² | 5.718 km²/s² |
| Optimal Total ΔV | 11.169 km/s | 5.949 km/s | 5.220 km/s |
| Optimal Launch | 2029-03-01 | 2029-09-05 | 6 months |
| Optimal Arrival | 2030-04-05 | 2030-04-22 | 17 days |
| Time of Flight | 400.0 days | 228.6 days | 171.4 days |
| Solutions Found | 542 | ~40,000 | - |

**Analysis:**
- Constant elements method gives optimistic (lower) ΔV values
- Ephemeris method more accurate but shows higher ΔV requirements
- For mission planning, ephemeris results are more realistic
- Constant elements useful for educational/quick analysis

#### 4.3 Injection ΔV Calculation
**From Parking Orbit:**
- Parking orbit altitude: ~327-667 km (LEO)
- Parking orbit velocity: |v| = 7.705 km/s
- Required v_∞: 2.628 km/s (from optimal transfer)
- Required injection velocity: v_req = √(v_∞² + 2μ_E/r)
- Injection ΔV: [Calculate based on optimal transfer]

**Burn Location and Timing:**
- Optimal burn location: At parking orbit perigee (minimum altitude)
- Burn timing: Aligned with optimal launch epoch
- Orbital period: [Calculate from Part I elements]
- Phasing: [Discuss if applicable]

#### 4.4 Heliocentric Frame Patching
**Post-Burn State:**
- Transform post-burn state from ECI to heliocentric frame
- Add Earth's heliocentric position and velocity
- Verify transfer arrival conditions at Mars
- Compute v_∞ at Mars arrival

**Verification:**
- Transfer trajectory connects Earth and Mars positions
- Arrival v_∞ matches pork-chop analysis
- Energy conservation verified

### 5. VISUALIZATION (1 page)

#### 5.1 Pork-Chop Plots
**Figure 1: Total ΔV Contour Plot**
- Shows total ΔV as function of launch and arrival dates
- Color-coded contours (blue = low, red = high)
- Optimal region clearly visible
- Caption: "Pork-chop plot showing total ΔV for Earth-Mars transfers in 2029"

**Figure 2: Separate Departure and Arrival ΔV**
- Red contours: Departure ΔV
- Blue contours: Arrival ΔV
- Shows trade-off between departure and arrival energy
- Caption: "Separate departure and arrival ΔV contours"

#### 5.2 Trajectory Visualization
**Figure 3: Transfer Trajectory (if generated)**
- Parking orbit and injection burn (ECI frame)
- Heliocentric transfer trajectory (top view)
- Heliocentric transfer trajectory (3D view)
- Transfer summary with key parameters

### 6. DISCUSSION (1-2 pages)

#### 6.1 Optimal Transfer Window Analysis
- Primary launch window: Late August - Early September 2029
- Why this window is optimal: Planetary alignment, minimum energy
- Time of flight: ~228 days (Type I transfer, less than 180°)
- Comparison with typical Earth-Mars transfers

#### 6.2 ΔV Requirements
- Total ΔV: 5.881 km/s (constant elements) vs 11.169 km/s (ephemeris)
- Departure ΔV: 2.628 km/s
- Arrival ΔV: 3.253 km/s
- Injection ΔV from parking orbit: [Calculate]
- Comparison with historical missions (e.g., Mars 2020)

#### 6.3 Method Comparison
**Constant Elements:**
- Advantages: Fast, simple, educational
- Disadvantages: Less accurate, optimistic results
- Best for: Initial feasibility studies, understanding concepts

**Ephemeris:**
- Advantages: Accurate, accounts for perturbations
- Disadvantages: Slower, requires external library
- Best for: Real mission planning, specific date analysis

#### 6.4 Limitations and Assumptions
- Two-body problem assumption (no perturbations during transfer)
- Constant orbital elements (if used) don't account for long-term evolution
- No consideration of launch vehicle constraints
- No analysis of arrival conditions (entry, landing, etc.)
- Simplified parking orbit (actual orbit may require plane changes)

### 7. SUMMARY / CONCLUSION (1 paragraph)
- Successfully generated pork-chop plots for 2029 launch window
- Identified optimal transfer: Launch 2029-09-05, Arrival 2030-04-22
- Total ΔV: 5.881 km/s (constant elements) or 11.169 km/s (ephemeris)
- Computed injection ΔV from parking orbit
- Demonstrated both constant elements and ephemeris methods
- Results ready for further mission design analysis

---

## FIGURES TO INCLUDE:

1. **Figure 1: Pork-Chop Plot - Total ΔV**
   - Contour plot showing total ΔV vs launch/arrival dates
   - Color bar indicating ΔV values
   - Optimal region highlighted

2. **Figure 2: Pork-Chop Plot - Separate ΔV**
   - Departure ΔV contours (red)
   - Arrival ΔV contours (blue)
   - Shows energy trade-offs

3. **Figure 3: Transfer Trajectory (Optional)**
   - Parking orbit and burn
   - Heliocentric transfer
   - 3D visualization

---

## TABLES TO INCLUDE:

1. **Table 1: Part I Results (Parking Orbit)**
   - ECI state vector
   - Orbital elements

2. **Table 2: Optimal Transfer Parameters**
   - Launch/arrival dates
   - Time of flight
   - ΔV values
   - C3 and v_∞

3. **Table 3: Comparison - Ephemeris vs Constant Elements**
   - Side-by-side comparison of results

4. **Table 4: Injection ΔV Calculation**
   - Parking orbit parameters
   - Required v_∞
   - Injection ΔV

---

## KEY POINTS TO EMPHASIZE:

1. **Methodology:** Clearly explain Lambert's problem and pork-chop generation
2. **Results:** Present optimal transfer clearly with all parameters
3. **Comparison:** Discuss ephemeris vs constant elements trade-offs
4. **Figures:** Include high-quality pork-chop plots
5. **Analysis:** Discuss why optimal window is optimal
6. **Clarity:** Use proper notation and units throughout

---

## LENGTH GUIDELINE:
- Total Part II: Approximately 4-5 pages (including figures and tables)
- Methodology: 1.5-2 pages
- Results: 1.5-2 pages
- Discussion: 1-1.5 pages

---

## CHECKLIST:
- [ ] Introduction/background
- [ ] Given data (Part I results, constants)
- [ ] Methodology (Lambert's problem, pork-chop generation)
- [ ] Pork-chop plot results
- [ ] Optimal transfer parameters
- [ ] Comparison: Ephemeris vs Constant Elements
- [ ] Injection ΔV calculation
- [ ] Heliocentric frame patching
- [ ] Pork-chop plots (Figures 1 & 2)
- [ ] Trajectory visualization (if available)
- [ ] Discussion of optimal window
- [ ] ΔV requirements analysis
- [ ] Method comparison
- [ ] Limitations and assumptions
- [ ] Summary/conclusion
- [ ] All values properly formatted with units
- [ ] All figures properly captioned
- [ ] All tables properly labeled


