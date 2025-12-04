# How to Run Part I - Terminal Instructions

## Quick Start (If virtual environment already exists)

```bash
cd "/Users/acharya/Downloads/AE 313 project"
source venv/bin/activate
python part1_orbit_determination.py
```

## Complete Setup (First Time)

### Step 1: Navigate to Project Directory
```bash
cd "/Users/acharya/Downloads/AE 313 project"
```

### Step 2: Activate Virtual Environment
```bash
source venv/bin/activate
```

You should see `(venv)` appear at the beginning of your terminal prompt.

### Step 3: Run Part I Script
```bash
python part1_orbit_determination.py
```

## What You'll See

The script will:
1. Convert radar measurements to SEZ coordinates
2. Transform to ECEF, then ECI
3. Compute orbital elements
4. Identify orbit type
5. Generate ground track plot
6. Save results to `part1_results.txt`

## Output Files Generated

After running, you'll have:
- `part1_results.txt` - Detailed results with ECI state vector and orbital elements
- `ground_track.png` - Ground track plot (2D)
- `orbit_3d.png` - 3D orbit visualization
- `orbit_3d_topview.png` - 3D orbit top view

## Optional: Generate 3D Plots Separately

If you want to regenerate just the 3D plots:
```bash
python plot_3d_orbit.py
```

## Troubleshooting

### If virtual environment doesn't exist:
```bash
python3 -m venv venv
source venv/bin/activate
pip install numpy matplotlib astropy
```

### If you get "command not found":
- Make sure you're in the correct directory
- Check that Python is installed: `python3 --version`
- Try `python3` instead of `python`

### To deactivate virtual environment:
```bash
deactivate
```

