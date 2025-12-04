# Plot Comparison: Our Implementation vs. GitHub Repository

## Reference
[GitHub Repository](https://github.com/jeremyengels/interplanetary-porkchop) by jeremyengels

## Key Differences

### 1. **Grid Resolution** ⚠️ **MAJOR DIFFERENCE**

**GitHub Repository:**
- 500 × 500 grid points (250,000 total calculations)
- Very fine resolution for smooth contours

**Our Implementation:**
- Default: 40 × 30 grid points (1,200 total calculations)
- Comparison script: 30 × 25 grid points (750 total calculations)
- **~200x fewer points** = less detailed contours

**Impact:** Our plots will have:
- Less smooth contour lines
- Fewer data points visible
- Coarser resolution in optimal regions
- Faster computation but less detail

---

### 2. **Time Period** 📅

**GitHub Repository:**
- 2020 launch window (Earth to Mars 2020)
- Specific focus on Mars 2020 mission dates

**Our Implementation:**
- 2029 launch window (March 1 - October 31, 2029)
- Different planetary positions = different optimal windows

**Impact:** 
- Completely different launch windows
- Different optimal dates
- Different ΔV values due to planetary alignment

---

### 3. **Ephemeris vs. Constant Elements** 🌍

**GitHub Repository:**
- **Only constant orbital elements** (J2000 mean elements)
- No perturbations
- Fast but less accurate for specific dates

**Our Implementation:**
- **Default: Astropy ephemeris** (JPL/built-in)
- More accurate planetary positions
- Accounts for perturbations
- Option to use constant elements

**Impact:**
- Our plots (with ephemeris) show **more realistic** but **higher ΔV** values
- Constant elements method gives **optimistic** (lower) ΔV values
- Ephemeris method: C3 ~11.9 km²/s², ΔV ~11.2 km/s
- Constant elements: C3 ~6.2 km²/s², ΔV ~5.9 km/s

---

### 4. **Gravitational Parameter** 🔢

**GitHub Repository:**
```matlab
mu = 1.327124e11;  % km^3/s^2
```

**Our Implementation:**
```python
MU_SUN = 1.32712440018e11  # km^3/s^2
```

**Difference:** ~0.00003% (negligible)

---

### 5. **Lambert Solver Implementation** 🚀

**GitHub Repository:**
- Uses Izzo's algorithm (same source)
- Has fallback to Lancaster-Blanchard method
- Computes both short and long way, takes minimum

**Our Implementation:**
- Uses Izzo's algorithm (same source, Python port)
- Computes both short and long way, takes minimum
- Same algorithm, different language

**Impact:** Should produce similar results (algorithm is the same)

---

### 6. **Mars Secular Rates** 🔴

**GitHub Repository:**
- **No secular rates applied to Mars** (only Earth has them)
- Mars elements remain constant

**Our Implementation:**
- Secular rates defined for Mars but **set to zero**
- Same effect as GitHub (no change over time)

**Impact:** Identical behavior

---

### 7. **Visualization Style** 📊

**GitHub Repository:**
- Simple contour plots
- Single plot showing total ΔV
- Clean, minimal style

**Our Implementation:**
- **4-panel enhanced visualization:**
  1. C3 contour plot
  2. Total ΔV contour plot
  3. Time of flight scatter plot
  4. Departure vs Arrival ΔV scatter plot
- Contour overlays with scatter points
- More comprehensive analysis

**Impact:** More informative but different appearance

---

### 8. **Orbital Elements Values** 📐

**Earth Elements (Both Same):**
```
a = 1.00000011 AU
e = 0.01671022
i = 0.00005°
Omega = -11.26064°
omega = 102.94719°
L = 100.46435°
```

**Mars Elements (Both Same):**
```
a = 1.52366231 AU
e = 0.09341233
i = 1.85061°
Omega = 49.57854°
omega = 336.04084°
L = 355.45332°
```

**Impact:** Identical when using constant elements

---

## Why Our Plots Look Different

### Primary Reasons:

1. **Lower Grid Resolution** (Most Visible)
   - 40×30 vs 500×500 = much coarser grid
   - Contours appear jagged/stepped
   - Less smooth transitions

2. **Different Time Period**
   - 2029 vs 2020 = different planetary positions
   - Different optimal windows
   - Different ΔV ranges

3. **Ephemeris vs Constant Elements**
   - We use ephemeris by default (more accurate)
   - Shows higher, more realistic ΔV values
   - Constant elements gives optimistic results

4. **Visualization Style**
   - 4-panel layout vs single plot
   - More information but different appearance

---

## How to Make Our Plots More Similar

### Option 1: Increase Grid Resolution
```python
# In part2_earth_mars_transfer_enhanced.py
(launch_dates, arrival_dates, c3_grid, tof_grid, vinf_grid,
 dv_depart_grid, dv_arrive_grid) = generate_porkchop_plot_enhanced(
    launch_start, launch_end, 
    num_launch_dates=200,  # Increase from 40
    num_arrival_dates=200,  # Increase from 30
    use_izzo=USE_IZZO, use_const_elements=True  # Use constant elements
)
```

### Option 2: Use Constant Elements (Match GitHub)
```python
USE_CONST_ELEMENTS = True  # Instead of False (ephemeris)
```

### Option 3: Match 2020 Window
```python
launch_start = datetime(2020, 1, 1)
launch_end = datetime(2020, 7, 1)
arrival_times = np.linspace(200, 600, num_arrival_dates)  # Adjust TOF range
```

---

## Summary Table

| Feature | GitHub Repo | Our Implementation | Impact on Plots |
|---------|-------------|-------------------|-----------------|
| **Grid Resolution** | 500×500 | 40×30 (default) | ⚠️ **Major** - Coarser contours |
| **Time Period** | 2020 | 2029 | ⚠️ **Major** - Different windows |
| **Ephemeris** | Constant only | Ephemeris (default) | ⚠️ **Major** - Higher ΔV values |
| **Lambert Solver** | Izzo + fallback | Izzo only | Minor - Same algorithm |
| **Long Way** | Yes | Yes | None - Same |
| **Visualization** | Simple | Enhanced 4-panel | Minor - Different style |
| **MU_SUN** | 1.327124e11 | 1.32712440018e11 | Negligible |
| **Mars Secular** | None | None (set to 0) | None - Same |

---

## Conclusion

The main differences are:
1. **Grid resolution** (most visible difference)
2. **Time period** (2020 vs 2029)
3. **Ephemeris vs constant elements** (accuracy vs speed)

To match the GitHub repository's appearance more closely:
- Increase grid resolution to 200×200 or higher
- Use constant elements instead of ephemeris
- Use the 2020 launch window

However, our implementation with **ephemeris** is actually **more accurate** for real mission planning, even though it shows higher ΔV values and takes longer to compute.


