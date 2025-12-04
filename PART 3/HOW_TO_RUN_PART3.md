# How to Run Part III: Sensitivity and Contingency Analysis

## Quick Start

1. **Navigate to Part 3 directory:**
   ```bash
   cd "PART 3"
   ```

2. **Update baseline values** (IMPORTANT!):
   - Open `part3_sensitivity_contingency.py`
   - Go to lines 30-37
   - Update these values with your Part 2 optimal transfer results:
     ```python
     BASELINE_LAUNCH = datetime(2029, 9, 2)  # Your optimal launch date
     BASELINE_ARRIVAL = datetime(2030, 5, 10)  # Your optimal arrival date
     BASELINE_VINF = 2.486  # Your optimal v∞ (km/s)
     BASELINE_C3 = 6.181  # Your optimal C3 (km²/s²)
     BASELINE_DV_DEPART = 2.628  # Your departure ΔV (km/s)
     BASELINE_DV_ARRIVE = 3.253  # Your arrival ΔV (km/s)
     BASELINE_DV_TOTAL = 5.881  # Your total ΔV (km/s)
     BASELINE_TOF = 250.0  # Your time of flight (days)
     ```

3. **Run the script:**
   ```bash
   python part3_sensitivity_contingency.py
   ```

4. **Review outputs:**
   - Console output with detailed analysis
   - `part3_sensitivity_analysis.png` - 4 sensitivity plots
   - `part3_contingency_analysis.png` - Contingency comparison plots

## What the Script Does

### Step 1: Sensitivity Analysis
- **v∞ Variations**: Tests ±0.1 km/s variations
  - Computes injection ΔV for each variation
  - Computes total ΔV for each variation
  - Creates plots showing sensitivity

- **Launch Delays**: Tests ±1, ±3, ±7 day delays
  - Recomputes transfer for each delay
  - Calculates ΔV changes
  - Calculates C3 changes
  - Creates plots showing sensitivity

### Step 2: Contingency Analysis
- **Option 1: Wait One Orbit**
  - Computes orbital period
  - Calculates new launch date
  - Quantifies ΔV and time penalties

- **Option 2: Raise Apoapsis**
  - Raises parking orbit by 500 km
  - Computes ΔV to raise orbit
  - Computes new injection ΔV
  - Quantifies total ΔV penalty

- **Option 3: Higher-Energy Burn**
  - Increases v∞ by 0.5 km/s
  - Computes new injection ΔV
  - Quantifies ΔV penalty

### Step 3: Recommendations
- Analyzes sensitivity results
- Recommends ΔV margin (typically 0.5-1.0 km/s)
- Recommends schedule margin (typically 7 days)
- Provides rationale

## Configuration Options

In the script, you can adjust:

```python
USE_CONST_ELEMENTS = False  # True = faster (less accurate), False = slower (more accurate)
USE_IZZO = True  # Use Izzo's algorithm (recommended)
```

## Expected Runtime

- With `USE_CONST_ELEMENTS = True`: ~2-5 minutes
- With `USE_CONST_ELEMENTS = False`: ~5-15 minutes

## Troubleshooting

### Import Errors
If you get import errors for Part 2 modules:
- Make sure you're running from the "PART 3" directory
- Check that "PART 2 " directory exists at the same level
- The script should automatically find the modules

### No Solutions Found
If some transfers show "No solution found":
- This is normal for some launch delays
- The script will continue with valid solutions
- Check that your baseline dates are reasonable

### Slow Performance
- Set `USE_CONST_ELEMENTS = True` for faster computation
- Reduce the number of test points if needed
- The script prints progress updates

## Output Files

1. **part3_sensitivity_analysis.png**
   - Top left: Injection ΔV vs v∞ variation
   - Top right: Total ΔV vs v∞ variation
   - Bottom left: Total ΔV vs Launch Delay
   - Bottom right: C3 vs Launch Delay

2. **part3_contingency_analysis.png**
   - Left: ΔV Penalties for each contingency option
   - Right: Time Penalties for each contingency option

## Next Steps

After running:
1. Review the sensitivity plots - understand design robustness
2. Compare contingency options - which is best?
3. Document recommendations in your report
4. Include plots in Part III section of final report

## Questions?

Refer to:
- `PART3_PLAN.md` - Detailed implementation plan
- `README.md` - Overview and requirements


