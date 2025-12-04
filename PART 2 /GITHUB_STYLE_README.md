# GitHub-Style Pork-Chop Plot Generator

This script (`part2_github_style.py`) matches the style and approach of the [interplanetary-porkchop repository](https://github.com/jeremyengels/interplanetary-porkchop).

## Features

✅ **High Resolution Grid**: 500×500 points (250,000 calculations) - matches GitHub  
✅ **Constant Orbital Elements**: Uses J2000 mean elements (no ephemeris)  
✅ **Simple Visualization**: Clean contour plots like GitHub  
✅ **Both Short and Long Way**: Computes both and selects minimum energy  
✅ **Fast Computation**: Constant elements are faster than ephemeris  

## Quick Start

### Basic Usage

```bash
cd "PART 2 "
python part2_github_style.py
```

### Configuration Options

Edit the configuration section in the script:

```python
USE_HIGH_RESOLUTION = True   # Use 500×500 grid (takes 10-30 min)
USE_2020_WINDOW = False      # Set True to match GitHub's 2020 example
```

### Recommended Settings

**For Testing (Faster):**
```python
USE_HIGH_RESOLUTION = False  # Uses 200×200 instead
```

**For Production (Matches GitHub):**
```python
USE_HIGH_RESOLUTION = True   # Full 500×500 resolution
```

## Output Files

1. **porkchop_github_style_2029.png** (or _2020.png)
   - Main contour plot showing total ΔV
   - Matches GitHub repository style

2. **porkchop_separate_dv_github_style.png**
   - Separate departure and arrival ΔV contours
   - Red = departure, Blue = arrival

## Comparison with GitHub Repository

| Feature | GitHub Repo | This Script |
|---------|-------------|-------------|
| Grid Resolution | 500×500 | 500×500 (configurable) |
| Orbital Elements | Constant (J2000) | Constant (J2000) |
| Lambert Solver | Izzo's algorithm | Izzo's algorithm |
| Long Way | Yes | Yes |
| Visualization | Simple contour | Simple contour |
| Time Period | 2020 | 2029 (or 2020) |

## Performance

- **500×500 grid**: ~10-30 minutes (depending on CPU)
- **200×200 grid**: ~2-5 minutes
- **40×30 grid**: ~10-30 seconds

## Differences from Enhanced Version

| Feature | Enhanced Version | GitHub Style |
|---------|-----------------|--------------|
| Resolution | 40×30 (default) | 500×500 |
| Ephemeris | Astropy (default) | Constant elements |
| Plots | 4-panel enhanced | Simple contour |
| Accuracy | Higher (ephemeris) | Lower (constant) |
| Speed | Faster | Slower (high res) |

## Example Output

```
======================================================================
Generating High-Resolution Pork-Chop Plot (GitHub Style)
======================================================================
Launch window: 2029-03-01 to 2029-10-31
Grid resolution: 500 × 500
Total calculations: 250,000
Using constant orbital elements (J2000)

Progress: 100.0% (250,000/250,000)
Calculation complete!

======================================================================
Optimal Transfer Found:
======================================================================
  Launch Date: 2029-09-02
  Arrival Date: 2030-05-10
  Time of Flight: 250.0 days
  Departure ΔV: 2.486 km/s
  Arrival ΔV: 3.463 km/s
  Total ΔV: 5.949 km/s
```

## Notes

1. **High resolution takes time**: 500×500 = 250,000 Lambert solutions
2. **Constant elements**: Less accurate but faster and matches GitHub
3. **2020 window option**: Set `USE_2020_WINDOW = True` to match GitHub's example
4. **Memory usage**: High resolution requires ~500 MB RAM

## Troubleshooting

### Issue: "Takes too long"
**Solution**: Set `USE_HIGH_RESOLUTION = False` for faster testing

### Issue: "Out of memory"
**Solution**: Reduce grid resolution or close other applications

### Issue: "Plot looks different"
**Solution**: 
- Ensure `USE_HIGH_RESOLUTION = True`
- Check that constant elements are being used
- Verify time window matches your expectations

## References

- [GitHub Repository](https://github.com/jeremyengels/interplanetary-porkchop)
- Izzo's Algorithm: ESA Advanced Concepts Team
- J2000 Orbital Elements: NASA Planetary Fact Sheets


