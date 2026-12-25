# -*- coding: utf-8 -*-
"""Write the combined ten-energy result files in data/combined/ from the per-campaign
datasets, without changing any value, and check every merged value against its source.

    python3 analysis/merge_ten_energies.py            writes data/combined/
    python3 analysis/merge_ten_energies.py OUTDIR     writes to OUTDIR instead

The study was run in two campaigns: the six original energies (59.5, 356, 511, 662,
1173 and 1332 keV, data/phase1 and data/phase2) and the four added energies (80.9979,
122.06065, 241.997 and 834.848 keV, data/phase1_added and data/phase2_added). The
per-campaign files are the deposited record and are not modified. This script writes:

  Phase1_Validation_Dataset_AllEnergies.csv
      Every Phase 1 run of the 31 composites at the ten energies with its coefficient
      and the NIST/XCOM comparison, made by analysis/nist_comparison.py from the
      Phase 1 master datasets and the two XCOM reference files.
  Phase1_Deviation_by_Energy_AllEnergies.csv
      The mean and largest absolute deviation from NIST/XCOM at each energy.
  Phase2_Coefficients_AllEnergies.csv
      Phase 1 and Phase 2 linear attenuation coefficients of all 33 materials at the
      ten energies, in the layout of
      data/phase2_added/Phase2_AddedEnergies_Coefficients_vs_Phase1.csv.

Checks, each of which stops the script on failure:
  - every row of data/phase1/Phase1_Validation_Dataset.csv (six energies) appears,
    character for character, in the combined Phase 1 file, and the combined file holds
    exactly 1550 runs (31 composites, ten energies, five thicknesses);
  - every row of the added-energy coefficient file is reproduced character for
    character in the combined Phase 2 file;
  - at the six original energies every Phase 2 coefficient equals the averaged
    coefficient printed in data/phase2/Phase2_Data_Validated.txt, and every Phase 1
    coefficient equals the averaged coefficient printed in
    data/phase1/Phase1_Validation_Dataset.csv, each to the precision printed there.

Coefficient rule (as in the manuscript and analysis/make_tables.py): mean over the five
thicknesses of ln(I0/I)/x; for G4_Pb and G4_W, where a thicker slab passes no photon,
the 2 mm run alone, with its count quoted; no value if even the 2 mm count is zero.
"""
import csv
import hashlib
import importlib.util
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'data')


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + '.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def md5(path):
    return hashlib.md5(open(path, 'rb').read()).hexdigest()


def stop(msg):
    sys.exit('PROBLEM: ' + msg)


def phase1(out):
    nc = load('nist_comparison')
    nist = [os.path.join(DATA, 'reference', 'NIST_XCOM_values.txt'),
            os.path.join(DATA, 'reference', 'NIST_XCOM_values_added_energies_mixture.txt')]
    master = [os.path.join(DATA, 'phase1', 'Phase1_Master_Dataset.txt'),
              os.path.join(DATA, 'phase1_added', 'Phase1_AddedEnergies_Dataset.txt'),
              os.path.join(DATA, 'phase1_added', 'Phase1_Mn54_Dataset.txt')]
    csv_out = os.path.join(out, 'Phase1_Validation_Dataset_AllEnergies.csv')
    sum_out = os.path.join(out, 'Phase1_Deviation_by_Energy_AllEnergies.csv')
    old = sys.stdout
    sys.stdout = io.StringIO()
    try:
        runs = nc.load_master(master)
        nc.analyse(nc.match_energies(nc.load_nist_data(nist), runs), runs, csv_out, sum_out)
    finally:
        sys.stdout = old
    combined = open(csv_out, encoding='utf-8').read().splitlines()
    six = open(os.path.join(DATA, 'phase1', 'Phase1_Validation_Dataset.csv'),
               encoding='utf-8').read().splitlines()
    if combined[0] != six[0]:
        stop('the combined Phase 1 header differs from the six-energy file')
    have = set(combined[1:])
    missing = [r for r in six[1:] if r not in have]
    if missing:
        stop('%d six-energy Phase 1 rows are not reproduced, first: %s' % (len(missing), missing[0]))
    if len(combined) - 1 != 1550:
        stop('the combined Phase 1 file holds %d runs, not 1550' % (len(combined) - 1))
    print('Phase 1: %d runs written; all %d six-energy rows reproduced unchanged'
          % (len(combined) - 1, len(six) - 1))
    return csv_out


def row(mt, m, e):
    def part(mu, used, runs):
        key = (m, e)
        n = used[key]
        if n == 5:
            return ['%.6f' % mu[key], '5pt', '']
        count = str(runs[key][2.0][1])
        if n == 1:
            return ['%.6f' % mu[key], '2mm', count]
        return ['', 'none', count]
    p1 = part(mt.MU1, mt.USED1, mt.R1)
    p2 = part(mt.MU2, mt.USED2, mt.R2)
    off = ''
    if p1[0] and p2[0]:
        off = '%+.4f' % (100.0 * (mt.MU2[(m, e)] - mt.MU1[(m, e)]) / mt.MU1[(m, e)])
    return [mt.energy_text(e) if e != 59.5 else '59.5', m] + p1 + p2 + [off]


def phase2(out):
    mt = load('make_tables')
    added_path = os.path.join(DATA, 'phase2_added', 'Phase2_AddedEnergies_Coefficients_vs_Phase1.csv')
    added = open(added_path, encoding='utf-8').read().splitlines()
    header = added[3]
    materials = sorted(mt.DESIGN + ['G4_Pb', 'G4_W'])
    lines = []
    for e in mt.ENERGIES:
        for m in materials:
            if (m, e) not in mt.MU2 or (m, e) not in mt.MU1:
                stop('%s at %s keV is missing from the Phase 1 or Phase 2 runs' % (m, e))
            lines.append(','.join(row(mt, m, e)))
    # 1. the added-energy file, row for row
    have = set(lines)
    missing = [r for r in added[4:] if r not in have]
    if missing:
        stop('%d added-energy rows are not reproduced, first: %s' % (len(missing), missing[0]))
    # 2. the six original energies against the averaged values printed in the sources
    checked = 0
    for raw in open(os.path.join(DATA, 'phase2', 'Phase2_Data_Validated.txt'), encoding='utf-8'):
        c = [s.strip() for s in raw.split('|')]
        if len(c) < 11 or not c[0].replace('.', '').isdigit():
            continue
        key = (c[1], mt.energy_key(float(c[0])))
        printed = c[10]
        if printed in ('N/A', ''):
            if mt.MU2.get(key) is not None and mt.USED2[key] == 5:
                stop('Phase 2 %s has no printed average but a five-point value here' % (key,))
            continue
        if mt.USED2[key] != 5:
            continue
        digits = len(printed.split('.')[1])
        if '%.*f' % (digits, mt.MU2[key]) != printed:
            stop('Phase 2 %s: %s here, %s in Phase2_Data_Validated.txt'
                 % (key, '%.*f' % (digits, mt.MU2[key]), printed))
        checked += 1
    with open(os.path.join(DATA, 'phase1', 'Phase1_Validation_Dataset.csv'), encoding='utf-8') as fh:
        for r in csv.DictReader(fh):
            key = (r['Material'], mt.energy_key(float(r['Energy (keV)'])))
            printed = r['Avg LAC_sim (cm-1)']
            digits = len(printed.split('.')[1])
            if '%.*f' % (digits, mt.MU1[key]) != printed:
                stop('Phase 1 %s: %s here, %s in Phase1_Validation_Dataset.csv'
                     % (key, '%.*f' % (digits, mt.MU1[key]), printed))
            checked += 1
    # Written with '/' on every system, so that the file is the same on Windows.
    sources = ['phase1/Phase1_Master_Dataset.txt',
               'phase1/Calibration_Master_Dataset.txt',
               'phase2/Phase2_Master_Dataset.txt',
               'phase1_added/Phase1_AddedEnergies_Dataset.txt',
               'phase1_added/Phase1_Mn54_Dataset.txt',
               'phase1_added/Calibration_AddedEnergies_Dataset.txt',
               'phase1_added/Calibration_Mn54_Dataset.txt',
               'phase2_added/Phase2_AddedEnergies_Dataset.txt']
    head = [
        '# Linear attenuation coefficients (1/cm), Phase 1 (ideal counter) and Phase 2 (NaI photopeak), all ten energies',
        '# Rule: five-point equal-weight mean of ln(I0/I)/x if all five thicknesses non-zero; else 2 mm slab only, count quoted; no value if the 2 mm count is zero',
        '# Sources: ' + '; '.join('%s md5 %s' % (s, md5(os.path.join(DATA, *s.split('/'))))
                                  for s in sources),
        header]
    path = os.path.join(out, 'Phase2_Coefficients_AllEnergies.csv')
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        fh.write('\n'.join(head + lines) + '\n')
    print('Phase 2: %d coefficient rows written; all %d added-energy rows reproduced unchanged; '
          '%d six-energy averages agree with their sources' % (len(lines), len(added) - 4, checked))
    return path


def main(argv):
    out = os.path.abspath(argv[0]) if argv else os.path.join(DATA, 'combined')
    os.makedirs(out, exist_ok=True)
    phase1(out)
    phase2(out)
    print('PASS: combined files written to %s' % out)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
