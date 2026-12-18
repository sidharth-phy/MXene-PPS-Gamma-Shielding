import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import os

# 1. Setup Directories and File Path
base_dir = r"C:\Users\user.LAPTOP-E0C2TMGH\OneDrive\Desktop\Result of Project\Phase 2\Simulation Results"
filepath = os.path.join(base_dir, "Phase2_Master_Dataset.txt")

print("Initializing Master Data Pipeline...")

# 2. Bulletproof Data Loading
with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

header_idx = 0
for i, line in enumerate(lines):
    if line.startswith('Energy(keV)'):
        header_idx = i
        break

# Read the data using the exact header index
df = pd.read_csv(filepath, sep='|', skiprows=header_idx, skipinitialspace=True)
df.columns = [col.strip() for col in df.columns]

# Remove the dashed formatting line '----------' 
df = df[~df['Energy(keV)'].astype(str).str.contains('-')].copy()

# Strip hidden whitespace from all text columns
for col in df.columns:
    if df[col].dtype == 'O':
        df[col] = df[col].astype(str).str.strip()

# Convert core columns to pure numbers
df['Thickness(mm)'] = pd.to_numeric(df['Thickness(mm)'])
df['Thickness(cm)'] = df['Thickness(mm)'] / 10.0  
df['I0'] = pd.to_numeric(df['I0'])
df['I'] = pd.to_numeric(df['I'])
df['Energy(keV)'] = pd.to_numeric(df['Energy(keV)'])

# Filter out runs where radiation was completely blocked (I=0)
df = df[df['I'] > 0].copy()

# Calculate ln(I0/I)
df['ln(I0/I)'] = np.log(df['I0'] / df['I'])

# Define plotting dictionaries
materials = ['Ti3C2O2', 'Pb', 'W', 'BaSO4', 'Bi2O3']
colors = {'Ti3C2O2': 'blue', 'Pb': 'black', 'W': 'red', 'BaSO4': 'green', 'Bi2O3': 'purple'}
weights = ['5Wt', '10Wt', '15Wt', '20Wt', '25Wt', '30Wt']

def calc_slope(x, y):
    return np.sum(x * y) / np.sum(x**2)

# Extract unique energies to loop through (59.5, 356.0, 511.0, 662.0, 1173.0, 1332.0)
energies = sorted(df['Energy(keV)'].unique())

print(f"Data loaded successfully. Found {len(energies)} energy levels to plot. Rendering canvases...")

# 3. Master Automation Loop
for energy_target in energies:
    print(f"   -> Rendering canvas for {energy_target} keV...")
    
    df_energy = df[df['Energy(keV)'] == energy_target]
    
    # Create Canvas
    fig, axes = plt.subplots(nrows=2, ncols=4, figsize=(24, 14))
    fig.suptitle(f'Linear Attenuation Regression at {energy_target} keV', fontsize=28, fontweight='bold', y=0.98)
    axes = axes.flatten() 

    # Loop through the 6 weight percentages
    for i, wt in enumerate(weights):
        ax = axes[i]
        
        for mat in materials:
            mat_tag = f"{mat}_{wt}"
            mat_data = df_energy[df_energy['Material'] == mat_tag]
            
            if not mat_data.empty:
                x_mm = mat_data['Thickness(mm)'].values
                x_cm = mat_data['Thickness(cm)'].values
                y = mat_data['ln(I0/I)'].values
                
                # Calculate mu
                mu = calc_slope(x_cm, y)
                
                # Plot
                ax.scatter(x_mm, y, color=colors[mat], s=60)
                ax.plot(x_mm, mu * x_cm, color=colors[mat], linestyle='--', linewidth=2)
        
        ax.set_title(f'Composites at {wt.replace("Wt", " Wt%")}', fontsize=18, pad=15)
        ax.set_xlabel('Thickness (mm)', fontsize=15)
        ax.set_ylabel('ln(I₀ / I)', fontsize=15)
        ax.grid(True, alpha=0.3)

    # Plot Pure PPS on the 7th Subplot
    ax_pps = axes[6]
    pps_data = df_energy[df_energy['Material'] == 'PPS_0Wt']
    if not pps_data.empty:
        x_mm = pps_data['Thickness(mm)'].values
        x_cm = pps_data['Thickness(cm)'].values
        y = pps_data['ln(I0/I)'].values
        
        mu_pps = calc_slope(x_cm, y)
        
        ax_pps.scatter(x_mm, y, color='orange', s=60)
        ax_pps.plot(x_mm, mu_pps * x_cm, color='orange', linestyle='-', linewidth=2)
        
        ax_pps.set_title('Pure PPS (0 Wt%) Baseline', fontsize=18, pad=15)
        ax_pps.set_xlabel('Thickness (mm)', fontsize=15)
        ax_pps.set_ylabel('ln(I₀ / I)', fontsize=15)
        ax_pps.grid(True, alpha=0.3)

    # Build Master Legend on the 8th Subplot
    ax_legend = axes[7]
    ax_legend.axis('off')  
    
    legend_elements = [
        Line2D([0], [0], color='blue', linestyle='--', linewidth=2, marker='o', markersize=8, label='Ti₃C₂O₂ MXene'),
        Line2D([0], [0], color='black', linestyle='--', linewidth=2, marker='o', markersize=8, label='Lead (Pb)'),
        Line2D([0], [0], color='red', linestyle='--', linewidth=2, marker='o', markersize=8, label='Tungsten (W)'),
        Line2D([0], [0], color='green', linestyle='--', linewidth=2, marker='o', markersize=8, label='Barium Sulphate (BaSO₄)'),
        Line2D([0], [0], color='purple', linestyle='--', linewidth=2, marker='o', markersize=8, label='Bismuth Oxide (Bi₂O₃)'),
        Line2D([0], [0], color='orange', linestyle='-', linewidth=2, marker='o', markersize=8, label='Pure PPS (Baseline)')
    ]
    ax_legend.legend(handles=legend_elements, loc='center', fontsize=16, frameon=True, title='Material Types', title_fontsize=20)

    # Adjust layout
    plt.subplots_adjust(top=0.88, bottom=0.08, left=0.05, right=0.98, hspace=0.45, wspace=0.25)
    
    # Save the figure as a high-res PNG
    save_filename = f"Attenuation_Regression_{energy_target}keV.png"
    save_path = os.path.join(base_dir, save_filename)
    
    # bbox_inches='tight' ensures the saved file doesn't crop the suptitle
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    
    # Close the figure to free up system memory before rendering the next one
    plt.close(fig)

print("\nSuccess! All 6 high-resolution publication canvases have been saved to your Simulation Results folder.")