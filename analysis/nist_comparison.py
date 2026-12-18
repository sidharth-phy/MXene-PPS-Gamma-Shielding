"""
Compare the Phase 1 simulated attenuation coefficients against the NIST/XCOM
mixture-rule benchmark and regenerate data/phase1/Phase1_Validation_Dataset.csv.

Run from the repository root:

    python3 analysis/nist_comparison.py

Optional arguments, original form (one reference file, one master file):

    python3 analysis/nist_comparison.py <nist_file> <phase1_master_file> <output_csv>

Optional arguments, several files (used for the ten-energy campaign, whose
reference values and Phase 1 runs are held in more than one file):

    python3 analysis/nist_comparison.py --nist A.txt --nist B.txt \
        --master M1.txt --master M2.txt --out out.csv [--summary table.csv]

Notes on the benchmark column. The XCOM block for each material carries eight
columns: photon energy, coherent scattering, incoherent scattering,
photoelectric absorption, pair production in the nuclear field, pair production
in the electron field, total attenuation WITH coherent scattering, and total
attenuation WITHOUT coherent scattering. Column 7 (index 6) is the one used
throughout this study, because the Phase 1 counter rejects coherently scattered
photons along with every other interaction, so the simulated quantity is the
total interaction coefficient including coherent scattering.

Notes on energy matching. XCOM computes at the energy entered but prints it to
four significant figures, so 80.9979 keV is listed as 8.100E-02 MeV and
122.06065 keV as 1.221E-01 MeV. Each run energy in the master files is therefore
matched to the single XCOM energy that agrees with it within half a unit in the
fourth significant figure (relative 5e-4). A run energy with no match, or with
more than one, stops the script, and so does any composite that appears in the
reference but not in the runs, or the reverse. Nothing is dropped silently.
"""

import csv
import math
import os
import re
import sys

# --- 1. Composite densities, as produced by analysis/composite_density.py ---
densities = {
    "PPS_0Wt": 1.3500,
    "Pb": {5: 1.4122, 10: 1.4804, 15: 1.5556, 20: 1.6387, 25: 1.7313, 30: 1.8350},
    "BaSO4": {5: 1.3990, 10: 1.4516, 15: 1.5084, 20: 1.5698, 25: 1.6364, 30: 1.7089},
    "W": {5: 1.4158, 10: 1.4884, 15: 1.5688, 20: 1.6584, 25: 1.7589, 30: 1.8723},
    "Bi2O3": {5: 1.4098, 10: 1.4751, 15: 1.5468, 20: 1.6258, 25: 1.7134, 30: 1.8109},
    "Ti3C2O2": {5: 1.4027, 10: 1.4597, 15: 1.5216, 20: 1.5889, 25: 1.6625, 30: 1.7432},
}

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEFAULT_NIST = os.path.join(ROOT, "data", "reference", "NIST_XCOM_values.txt")
DEFAULT_MASTER = os.path.join(ROOT, "data", "phase1", "Phase1_Master_Dataset.txt")
DEFAULT_OUT = os.path.join(ROOT, "data", "phase1", "Phase1_Validation_Dataset.csv")

# The seventh of the eight XCOM columns, index 6, is total attenuation with
# coherent scattering. The eighth, index 7, excludes it and is not used.
TOTAL_WITH_COHERENT = 6

# Number of composite formulations in the design matrix: pure PPS plus five
# fillers at six loadings.
N_COMPOSITES = 31

# Half a unit in the fourth significant figure of the XCOM energy column.
ENERGY_REL_TOL = 5e-4

HEADER_RE = re.compile(r"^(\d+)\s+(Pb|W|BaSO4|Bi2O3|Ti3C2O2)$")
# The reference files also carry control blocks (30 TiC, 30 TiO2) and, in the
# added-energy file, calibration blocks (100 G4_Pb, 100 G4_W), none of which is
# one of the 31 composites. They have to be recognised and skipped rather than
# merely not matched: a block header that falls through leaves the previous
# material selected, and the control numbers then overwrite it. That is what
# used to happen to Ti3C2O2_30Wt, the block immediately before them.
ANY_BLOCK_RE = re.compile(r"^\d+\s+\S")


def get_density(mat_name):
    if mat_name == "PPS_0Wt":
        return densities["PPS_0Wt"]
    filler, wt = mat_name.split("_")
    return densities[filler][int(wt.replace("Wt", ""))]


def load_nist_file(filepath):
    """Return {(material, energy_MeV_as_printed): mass_coeff_cm2_per_g} for one file."""
    nist = {}
    current = None
    with open(filepath, "r") as f:
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            if line == "100% PPS":
                current = "PPS_0Wt"
                continue
            m = HEADER_RE.match(line)
            if m:
                current = "{}_{}Wt".format(m.group(2), m.group(1))
                continue
            if ANY_BLOCK_RE.match(line) and "\t" not in line:
                current = None          # a block this study does not use
                continue
            cols = line.split("\t")
            if len(cols) != 8 or current is None:
                continue
            try:
                vals = [float(c) for c in cols]
            except ValueError:
                continue
            key = (current, vals[0])
            if key in nist:
                raise RuntimeError("{}: duplicate XCOM row for {} at {} MeV".format(
                    filepath, current, vals[0]))
            nist[key] = vals[TOTAL_WITH_COHERENT]
    materials = {k[0] for k in nist}
    energies = sorted({k[1] for k in nist})
    if len(materials) != N_COMPOSITES or len(nist) != N_COMPOSITES * len(energies):
        raise RuntimeError(
            "{}: parsed {} entries for {} materials and {} energies; expected {} materials, "
            "each at every energy. Check the reference file format.".format(
                filepath, len(nist), len(materials), len(energies), N_COMPOSITES))
    return nist


def load_nist_data(filepaths):
    """Merge one or more reference files; an energy may appear in only one file."""
    merged = {}
    for path in filepaths:
        part = load_nist_file(path)
        overlap = set(part) & set(merged)
        if overlap:
            raise RuntimeError("{} repeats {} entries already read".format(path, len(overlap)))
        merged.update(part)
    return merged


def load_master(filepaths):
    """Return {(material, energy_keV): {thickness_mm: (I0, I)}} from the Phase 1 master files."""
    runs = {}
    for filepath in filepaths:
        with open(filepath, "r") as f:
            for raw in f:
                if "|" not in raw:
                    continue
                parts = [p.strip() for p in raw.split("|")]
                if len(parts) < 7 or not re.match(r"^[\d.]+$", parts[0]):
                    continue
                energy = float(parts[0])
                mat = parts[1]
                thick = float(parts[2])
                i0 = int(parts[3])
                i = int(parts[4])
                series = runs.setdefault((mat, energy), {})
                if thick in series:
                    raise RuntimeError("{}: duplicate run {} {} keV {} mm".format(
                        filepath, mat, energy, thick))
                series[thick] = (i0, i)
    return runs


def match_energies(nist, runs):
    """Map each run energy (keV) to the one XCOM energy (MeV, as printed) that agrees with it."""
    xcom_mev = sorted({k[1] for k in nist})
    mapping = {}
    for e_kev in sorted({k[1] for k in runs}):
        hits = [x for x in xcom_mev if abs(x * 1000.0 - e_kev) <= ENERGY_REL_TOL * e_kev]
        if len(hits) != 1:
            raise RuntimeError("run energy {} keV matches {} XCOM energies: {}".format(
                e_kev, len(hits), hits))
        mapping[e_kev] = hits[0]
    if sorted(mapping.values()) != xcom_mev:
        raise RuntimeError("XCOM energies without Phase 1 runs: {}".format(
            sorted(set(xcom_mev) - set(mapping.values()))))
    resolved = {}
    for (mat, e_kev) in runs:
        key = (mat, mapping[e_kev])
        if key not in nist:
            raise RuntimeError("no XCOM value for {} at {} keV".format(mat, e_kev))
        mass_coeff = nist[key]
        resolved[(mat, e_kev)] = (mass_coeff, mass_coeff * get_density(mat))
    missing = {(m, x) for (m, x) in nist} - {(m, mapping[e]) for (m, e) in runs}
    if missing:
        raise RuntimeError("XCOM entries without Phase 1 runs: {}".format(sorted(missing)))
    return resolved


def analyse(nist, runs, output_csv, summary_csv=None):
    headers = [
        "Energy (keV)", "Material", "Thickness (mm)", "I_0", "I", "Ratio (I/I_0)",
        "Abs. sigma(T)", "LAC_sim (cm-1)", "MAC_sim (cm2/g)", "Avg LAC_sim (cm-1)",
        "LAC_NIST (cm-1)", "% Error LAC", "Avg MAC_sim (cm2/g)", "MAC_NIST (cm2/g)",
        "% Error MAC",
    ]
    rows = []
    unrounded = {}      # (material, energy) -> |% deviation| before rounding, for the summary
    for (mat, energy) in sorted(runs, key=lambda k: (k[1], k[0])):
        series = runs[(mat, energy)]
        mac_nist, lac_nist = nist[(mat, energy)]
        density = get_density(mat)
        per_thickness = {}
        for thick, (i0, i) in series.items():
            if i <= 0:
                continue
            per_thickness[thick] = -math.log(i / i0) / (thick / 10.0)
        if len(per_thickness) != len(series):
            raise RuntimeError("{} at {} keV has a zero-count thickness; the composite "
                               "average is defined only for complete series".format(mat, energy))
        avg_lac = sum(per_thickness.values()) / len(per_thickness)
        avg_mac = avg_lac / density
        err_lac = (avg_lac - lac_nist) / lac_nist * 100.0
        err_mac = (avg_mac - mac_nist) / mac_nist * 100.0
        unrounded[(mat, energy)] = abs(err_lac)
        for thick in sorted(series):
            i0, i = series[thick]
            ratio = i / i0
            rows.append({
                "Energy (keV)": energy,
                "Material": mat,
                "Thickness (mm)": thick,
                "I_0": i0,
                "I": i,
                "Ratio (I/I_0)": "{:.6f}".format(ratio),
                "Abs. sigma(T)": "{:.8f}".format(math.sqrt(i) / i0 if i > 0 else 0.0),
                "LAC_sim (cm-1)": "{:.8f}".format(per_thickness.get(thick, float("nan"))),
                "MAC_sim (cm2/g)": "{:.8f}".format(per_thickness.get(thick, float("nan")) / density),
                "Avg LAC_sim (cm-1)": "{:.8f}".format(avg_lac),
                "LAC_NIST (cm-1)": "{:.4f}".format(lac_nist),
                "% Error LAC": "{:.4f}".format(err_lac),
                "Avg MAC_sim (cm2/g)": "{:.8f}".format(avg_mac),
                "MAC_NIST (cm2/g)": "{:.5f}".format(mac_nist),
                "% Error MAC": "{:.4f}".format(err_mac),
            })

    with open(output_csv, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)

    per_combo = {(r["Material"], r["Energy (keV)"]): abs(float(r["% Error LAC"])) for r in rows}
    deviations = sorted(per_combo.items(), key=lambda kv: kv[1])
    mean_dev = sum(v for _, v in deviations) / len(deviations)
    worst_key, worst = deviations[-1]
    print("Wrote {} rows to {}".format(len(rows), output_csv))
    print("Material-energy combinations: {}".format(len(deviations)))
    print("Mean absolute deviation from NIST/XCOM: {:.4f} %".format(mean_dev))
    print("Largest deviation: {:.4f} % for {} at {} keV".format(worst, worst_key[0], worst_key[1]))

    # Per-energy summary: the content of the manuscript's deviation-by-energy table.
    # It is computed from the unrounded deviations, so a value such as 1.66752 %
    # prints as 1.668 and not as the 1.667 that the four-decimal CSV column gives.
    energies = sorted({e for (_, e) in unrounded})
    summary = []
    for e in energies:
        vals = [v for (m, x), v in unrounded.items() if x == e]
        summary.append((e, sum(vals) / len(vals), max(vals), len(vals)))
    allv = list(unrounded.values())
    summary.append(("All", sum(allv) / len(allv), max(allv), len(allv)))
    print("Energy (keV), mean APD (%), maximum APD (%), n")
    for e, mean_v, max_v, n in summary:
        print("{}, {:.3f}, {:.3f}, {}".format(e, mean_v, max_v, n))
    if summary_csv:
        with open(summary_csv, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["Energy (keV)", "Mean APD (%)", "Maximum APD (%)", "n"])
            for e, mean_v, max_v, n in summary:
                w.writerow([e, "{:.6f}".format(mean_v), "{:.6f}".format(max_v), n])


def parse_args(argv):
    if not any(a.startswith("--") for a in argv):
        nist_files = [argv[0]] if len(argv) > 0 else [DEFAULT_NIST]
        master_files = [argv[1]] if len(argv) > 1 else [DEFAULT_MASTER]
        out_file = argv[2] if len(argv) > 2 else DEFAULT_OUT
        return nist_files, master_files, out_file, None
    import argparse
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--nist", action="append", required=True)
    p.add_argument("--master", action="append", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--summary")
    a = p.parse_args(argv)
    return a.nist, a.master, a.out, a.summary


if __name__ == "__main__":
    nist_files, master_files, out_file, summary_file = parse_args(sys.argv[1:])
    nist_raw = load_nist_data(nist_files)
    master = load_master(master_files)
    nist_data = match_energies(nist_raw, master)
    analyse(nist_data, master, out_file, summary_file)
