"""
Simple script to display the ground track plot
"""
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
import os

# Check if file exists
plot_file = 'ground_track.png'
if os.path.exists(plot_file):
    print(f"Found plot file: {plot_file}")
    print(f"File size: {os.path.getsize(plot_file) / 1024:.1f} KB")
    
    # Load and display the image
    img = mpimg.imread(plot_file)
    
    plt.figure(figsize=(16, 8))
    plt.imshow(img)
    plt.axis('off')  # Hide axes for image display
    plt.title('Ground Track Plot', fontsize=16, fontweight='bold', pad=20)
    plt.tight_layout()
    
    print("Displaying plot...")
    plt.show(block=True)  # Block until window is closed
else:
    print(f"Error: {plot_file} not found!")
    print("Please run part1_orbit_determination.py first to generate the plot.")

