"""
Smoke test for run_phase2_added_energies.py, not a production run.

Runs one case, Ti3C2O2_30Wt at 2 mm and 80.9979 keV with 10^6 histories,
through the driver's own run_geant4() so that both material guards are
exercised exactly as in production. Prints the four photopeak windows, the
serial-mode check, the integrated photopeak count and the wall-clock time.

Writes only into smoke_spectra/ and smoke_geant4.log; it does not touch
Phase2_AddedEnergies_Dataset.txt or spectra_added/.

Run from the build directory:  python3 smoke_phase2.py
"""
import os
import subprocess
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
import run_phase2_added_energies as d

d.HISTORIES = 1_000_000
d.OUTPUT_DIR = "smoke_spectra"
d.MACRO_FILE = "temp_smoke.mac"

captured = {}
_original_run = subprocess.run


def _capture(*args, **kwargs):
    result = _original_run(*args, **kwargs)
    captured["result"] = result
    return result


d.subprocess.run = _capture

print("Photopeak windows (FWHM = 2.06 x sqrt(E), +/-2 sigma, edges truncated to whole bins):")
for energy in d.ENERGIES_KEV:
    lo, hi = d.peak_window(energy)
    print(f"  {energy:>10} keV  ->  bins {lo} to {hi}")

material, thickness, energy = "Ti3C2O2_30Wt", 2, 80.9979
csv_path = os.path.join(d.OUTPUT_DIR, "smoke_Ti3C2O2_30Wt_2mm_80p9979keV.csv")
print(f"\nRunning {material}, {thickness} mm, {energy} keV, {d.HISTORIES:,} histories ...")
t0 = time.time()
ok = d.run_geant4(material, thickness, energy, csv_path)
elapsed = time.time() - t0

result = captured.get("result")
text = ((result.stdout or "") + (result.stderr or "")) if result else ""
with open("smoke_geant4.log", "w") as f:
    f.write(text)

print(f"run_geant4 returned {ok} (False means a guard or Geant4 failed)")
print("Target lines:", [l.strip() for l in text.splitlines() if "[DetectorConstruction] Target" in l])
print("Worker-thread lines (G4WT):", sum(1 for l in text.splitlines() if l.startswith("G4WT")))
print("Multi-threaded banner present:", "Multi-threaded" in text)
print("Task run manager present:", "G4TaskRunManager" in text)
for l in text.splitlines():
    if "Total histories" in l or "Total NaI hits" in l or "Detection efficiency" in l:
        print(" ", l.strip())
if ok:
    spectrum = d.read_spectrum(csv_path)
    lo, hi = d.peak_window(energy)
    print(f"Photopeak counts in bins {lo} to {hi}: {d.integrate_peak(spectrum, energy):,}")
print(f"Wall clock: {elapsed:.1f} s")

if os.path.exists(d.MACRO_FILE):
    os.remove(d.MACRO_FILE)
