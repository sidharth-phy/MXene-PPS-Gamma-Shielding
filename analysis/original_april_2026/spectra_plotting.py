import pandas as pd
import matplotlib.pyplot as plt
import os
from matplotlib.lines import Line2D

# ==========================================
# 1. Paths
# ==========================================
# The "Spectra for Plotting" folder
base_dir = r"C:\Users\user.LAPTOP-E0C2TMGH\OneDrive\Desktop\Result of Project\Phase 2\Spectra for Plotting"

# Energies, one folder each
energies = ["59.5", "356", "511", "662", "1173", "1332"]

# Materials and plot styles
materials = ['PPS', 'Ti3C2O2', 'Pb', 'W', 'BaSO4', 'Bi2O3']
colors = {'PPS': 'orange', 'Ti3C2O2': 'blue', 'Pb': 'black', 'W': 'red', 'BaSO4': 'green', 'Bi2O3': 'purple'}
labels = {
    'PPS': 'Pure PPS (Baseline)',
    'Ti3C2O2': '30 Wt% Ti₃C₂O₂ MXene', 
    'Pb': '30 Wt% Lead (Pb)', 
    'W': '30 Wt% Tungsten (W)', 
    'BaSO4': '30 Wt% Barium Sulphate (BaSO₄)', 
    'Bi2O3': '30 Wt% Bismuth Oxide (Bi₂O₃)'
}

# ==========================================
# 2. One figure per energy
# ==========================================
for energy in energies:
    # Handle folder naming (59.5 keV folder vs filename 59p5)
    energy_folder = energy
    energy_filename = energy.replace(".", "p")
    
    current_folder = os.path.join(base_dir, energy_folder)
    
    if not os.path.exists(current_folder):
        print(f"Skipping {energy} keV: Folder not found.")
        continue

    print(f"Processing Spectra for {energy} keV...")

    # New figure
    fig, ax = plt.subplots(figsize=(12, 7))
    
    # Set when at least one spectrum is plotted
    plotted_count = 0

    for mat in materials:
        # Build the file name
        # e.g., spec_Pb30Wt_10mm_59p5keV.csv
        fname = f"spec_{mat}{'0' if mat=='PPS' else '30'}Wt_10mm_{energy_filename}keV.csv"
        
        # Some MXene files carry a _2 suffix
        # Try the standard name first, then other spellings
        fpath = os.path.join(current_folder, fname)
        
        if not os.path.exists(fpath):
            # Any file that starts with the material and ends with the energy
            potential_files = [f for f in os.listdir(current_folder) if f.startswith(f"spec_{mat}") and energy_filename in f]
            if potential_files:
                fpath = os.path.join(current_folder, potential_files[0])
            else:
                print(f"  [MISSING] {mat} in {energy} keV folder")
                continue

        try:
            # Read Geant4 CSV (ignore '#' headers)
            df = pd.read_csv(fpath, comment='#', header=None, sep=r'\s+|,', engine='python')
            x = pd.to_numeric(df.iloc[:, 0])
            y = pd.to_numeric(df.iloc[:, 1])

            # Step plot, mid-bin
            ax.plot(x, y, drawstyle='steps-mid', color=colors[mat], linewidth=2.0, alpha=0.9)
            ax.fill_between(x, y, step="mid", color=colors[mat], alpha=0.05)
            plotted_count += 1
            
        except Exception as e:
            print(f"  [ERROR] Could not plot {mat}: {e}")

    # ==========================================
    # 3. Formatting for each energy
    # ==========================================
    ax.set_title(f'Transmitted Gamma Ray Spectra ({energy} keV Source)', fontsize=18, fontweight='bold', pad=20)
    ax.set_xlabel('Energy (keV)', fontsize=14, fontweight='bold')
    ax.set_ylabel('Transmitted Photon Counts (Log Scale)', fontsize=14, fontweight='bold')
    
    # 1. Log scale
    ax.set_yscale('log')
    
    # 2. Hide the low-count region (below 10-100 counts)
    ax.set_ylim(bottom=10) 
    
    # 3. X range set from the peak position
    e_val = float(energy)
    ax.set_xlim(e_val - 50 if e_val > 50 else 0, e_val + 50)

    # 4. Grid and legend
    ax.grid(True, which="both", ls="-", alpha=0.2)
    legend_elements = [Line2D([0], [0], color=colors[m], lw=3, label=labels[m]) for m in materials]
    ax.legend(handles=legend_elements, loc='upper right', fontsize=10, frameon=True, shadow=True)

    # Save the image
    output_name = f"Final_Plot_{energy_filename}keV.png"
    plt.savefig(os.path.join(base_dir, output_name), dpi=300, bbox_inches='tight')
    plt.close()
    print(f"  Saved {output_name}\n")

print("Done: all figures saved.")