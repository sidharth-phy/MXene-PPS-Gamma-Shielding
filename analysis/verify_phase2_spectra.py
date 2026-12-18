"""Re-derive every Phase 2 photopeak count from the deposited spectrum files.

Run from the repository root:

    python3 analysis/verify_phase2_spectra.py

For each row of data/phase2/Phase2_Master_Dataset.txt (six energies) and of
data/phase2_added/Phase2_AddedEnergies_Dataset.txt (four added energies) the
script reads the matching spectrum file and sums the counts in the photopeak
window. The file names, the spectrum reader and the window are not written out
again here: they are imported from the two run drivers that produced the data,
phase2-digital-twin/run_phase2.py and
phase2-digital-twin/added_energies/run_phase2_added_energies.py, so the check
uses exactly the code of the production runs (FWHM = 2.06 sqrt(E) keV,
+/- 2 sigma, window edges truncated to whole 1 keV bins).

Both the sample count I and the air-baseline count I0 of every row are checked.
Nothing is written: the script only reports, and exits with status 1 if any
count differs or any spectrum file is missing.
"""

import importlib.util
import os
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

CAMPAIGNS = [
    # driver, dataset, spectrum folder
    (os.path.join(ROOT, "phase2-digital-twin", "run_phase2.py"),
     os.path.join(ROOT, "data", "phase2", "Phase2_Master_Dataset.txt"),
     os.path.join(ROOT, "data", "phase2", "spectra")),
    (os.path.join(ROOT, "phase2-digital-twin", "added_energies", "run_phase2_added_energies.py"),
     os.path.join(ROOT, "data", "phase2_added", "Phase2_AddedEnergies_Dataset.txt"),
     os.path.join(ROOT, "data", "phase2_added", "spectra")),
]


def load_driver(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # module level holds constants and functions only
    return module


def rows(path):
    for raw in open(path, encoding="utf-8"):
        c = [s.strip() for s in raw.split("|")]
        if len(c) < 5:
            continue
        try:
            yield float(c[0]), c[1], int(c[2]), int(c[3]), int(c[4])
        except ValueError:
            continue


def main():
    checked = bad = missing = 0
    for driver_path, dataset, folder in CAMPAIGNS:
        d = load_driver(driver_path)
        d.OUTPUT_DIR = folder
        energies = list(d.ENERGIES_KEV)
        n_rows = n_bad = 0
        for e_read, mat, thick, i0, i in rows(dataset):
            hits = [e for e in energies if abs(e - e_read) <= 5e-4 * e]
            if len(hits) != 1:
                raise RuntimeError("energy %r in %s matches %d driver energies" % (e_read, dataset, len(hits)))
            e = hits[0]
            for path, expected, label in ((d.csv_filename(mat, thick, e), i, "I"),
                                          (d.baseline_filename(e), i0, "I0")):
                if not os.path.exists(path):
                    missing += 1
                    print("MISSING %s" % path)
                    continue
                got = d.integrate_peak(d.read_spectrum(path), e)
                checked += 1
                if got != expected:
                    bad += 1
                    n_bad += 1
                    print("DIFFERS %s %s %s %s mm %s keV: dataset %d, spectrum %d"
                          % (label, os.path.basename(dataset), mat, thick, e, expected, got))
            n_rows += 1
        print("%-36s %4d rows, %d counts differ" % (os.path.basename(dataset), n_rows, n_bad))
    print("%d counts checked, %d differ, %d spectrum files missing" % (checked, bad, missing))
    if bad or missing:
        print("PROBLEM")
        return 1
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
