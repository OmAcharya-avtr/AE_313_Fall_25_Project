# How to Run Part II: Earth-Mars Transfer Design

## Quick Start

1. **Navigate to Part II directory:**
   ```bash
   cd "PART 2 "
   ```

2. **Activate virtual environment (if using):**
   ```bash
   source ../PART\ 1/venv/bin/activate  # On macOS/Linux
   # or
   ..\PART 1\venv\Scripts\activate  # On Windows
   ```

3. **Run the script:**
   ```bash
   python part2_earth_mars_transfer.py
   ```

## Expected Output

The script will:
1. Generate pork-chop plot for 2029 launch window
2. Identify optimal transfer parameters
3. Compute injection ΔV
4. Analyze burn timing
5. Create trajectory visualizations
6. Save results to files

## Output Files Generated

- `porkchop_plot.png` - Pork-chop plot showing C3 and time of flight
- `trajectory_plot.png` - Combined trajectory visualization
- `part2_results.txt` - Detailed numerical results

## Troubleshooting

### Issue: "No module named 'astropy'"
**Solution:** Install dependencies:
```bash
pip install -r ../PART\ 1/requirements.txt
```

### Issue: "Ephemeris not found"
**Solution:** The script will automatically fall back to built-in ephemeris. For better accuracy, ensure internet connection for JPL ephemeris download.

### Issue: "No valid transfers found"
**Solution:** This may occur if the Lambert solver fails. Try:
- Adjusting the launch window dates
- Increasing the number of evaluation points
- Checking that astropy can access planetary ephemeris

## Runtime

Expected runtime: 2-5 minutes depending on:
- Number of launch/arrival date combinations evaluated
- System performance
- Ephemeris download time (first run)

## Verification

After running, verify:
1. `porkchop_plot.png` shows colored regions indicating feasible transfers
2. `trajectory_plot.png` shows parking orbit, burn, and heliocentric transfer
3. `part2_results.txt` contains optimal transfer parameters and ΔV values


