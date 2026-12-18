import pandas as pd
import os

# ==========================================
# 1. UPDATED PATHS (Based on your description)
# ==========================================
# Folder containing the 6 baseline files (spec_BASELINE_...)
baseline_dir = r"C:\Users\user.LAPTOP-E0C2TMGH\OneDrive\Desktop\Result of Project\Phase 2\Simulation Results\spectra"

# Main folder containing the energy subfolders (59.5, 662, etc.) for materials
comp_dir = r"C:\Users\user.LAPTOP-E0C2TMGH\OneDrive\Desktop\Result of Project\Phase 2\Spectra for Plotting"

energies = {"59.5": "59p5", "356": "356", "511": "511", "662": "662", "1173": "1173", "1332": "1332"}
materials = ['PPS', 'Ti3C2O2', 'Pb', 'W', 'BaSO4', 'Bi2O3']

def get_max_peak(filepath):
    if not os.path.exists(filepath): return None
    try:
        df = pd.read_csv(filepath, comment='#', header=None, sep=r'\s+|,', engine='python')
        return df.iloc[:, 1].max()
    except: return None

# ==========================================
# 2. ANALYSIS LOOP
# ==========================================
results = []

for energy, code in energies.items():
    # 1. Grab I0 from the main 'spectra' folder
    # Matches: spec_BASELINE_59p5keV.csv, etc.
    qc_fname = f"spec_BASELINE_{code}keV.csv"
    # Handling potential _2 suffix for 59.5
    if code == "59p5" and not os.path.exists(os.path.join(baseline_dir, qc_fname)):
        qc_fname = f"spec_BASELINE_{code}keV_2.csv"
        
    i0 = get_max_peak(os.path.join(baseline_dir, qc_fname))
    
    if i0 is None:
        print(f"⚠️ Skipping {energy} keV: Baseline file {qc_fname} not found in 'Simulation Results\\spectra'.")
        continue

    # 2. Grab Material results from 'Spectra for Plotting' subfolders
    energy_folder = os.path.join(comp_dir, energy)
    
    for mat in materials:
        wt = "0" if mat == "PPS" else "30"
        fname = f"spec_{mat}{wt}Wt_10mm_{code}keV.csv"
        fpath = os.path.join(energy_folder, fname)
        
        # Fallback for MXene suffixes like _2[cite: 2]
        if not os.path.exists(fpath):
            potential_files = [f for f in os.listdir(energy_folder) if f.startswith(f"spec_{mat}") and code in f]
            if potential_files:
                fpath = os.path.join(energy_folder, potential_files[0])

        i = get_max_peak(fpath)
        if i is not None:
            trans = i / i0
            rse = (1 - trans) * 100
            
            results.append({
                "Energy (keV)": energy,
                "Material": mat,
                "Shielding Efficiency (%)": round(rse, 2),
                "Transmission (I/I0)": round(trans, 4)
            })

# ==========================================
# 3. OUTPUT
# ==========================================
df = pd.DataFrame(results)
print("\n" + "="*65)
print("             FINAL VERIFIED SHIELDING REPORT")
print("="*65)
if not df.empty:
    print(df.to_string(index=False))
    # Saves to your main project folder
    output_path = r"C:\Users\user.LAPTOP-E0C2TMGH\OneDrive\Desktop\Result of Project\Phase 2\Shielding_Master_Report.xlsx"
    df.to_excel(output_path, index=False)
    print(f"\n✅ SUCCESS: Report saved to {output_path}")
else:
    print("❌ Error: No data was matched. Check file naming patterns.")