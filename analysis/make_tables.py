# -*- coding: utf-8 -*-
"""Rebuild every table of the manuscript and of its Supplementary Material.

    python3 analysis/make_tables.py [outdir]          writes the .tex tables to outdir
    python3 analysis/make_tables.py --check           also compares them, byte for byte,
                                                      with the deposited tables in tables/

Each table is kept in tables/templates/ as LaTeX in which every number that comes
from the simulations is replaced by a placeholder such as

    @@mu1|Pb_30Wt|59.5|4@@      Phase 1 linear attenuation coefficient, 4 decimals

Every simulation result in the body of a table is a placeholder. The script reads
the deposited datasets, computes each placeholder and writes the filled table.
Everything else is kept as written in the template: column heads, the configuration
rows and run counts of Table 1, the literature values in Table 5, the prose cells of
Tables S6 and S19, and the captions. Some captions quote numbers taken from the
results (for example the ranges in the caption of Table S17); those are text in the
template and are not recomputed. The file names in tables/supplementary carry the
Supplementary Material table numbers (S06 to S19); Tables S1 to S5 and S20 hold
material inputs and script names, not simulation results, and are not in tables/. The list of placeholder
functions is in FUNCTIONS below, each with the formula it applies.

Rules used throughout, as stated in the manuscript:
  mu        mean over the five thicknesses (2 to 10 mm) of ln(I0/I)/x, x in cm.
            Phase 1 I0 is the 10^7 photons fired; Phase 2 I0 is the air-baseline
            photopeak count of that energy.
            For the two calibration materials (G4_Pb, G4_W) at energies where a
            thicker slab passes no photon, mu comes from the 2 mm run alone; where
            even the 2 mm run passes none, the value is reported as a dash.
  XCOM      total attenuation with coherent scattering (seventh of the eight
            XCOM columns) times the density of the Geant4 material.
  deviation 100 (mu - mu_XCOM) / mu_XCOM, from the mass coefficients.
  offset    100 (mu_Phase2 - mu_Phase1) / mu_Phase1.
  HVL = 10 ln2/mu, TVL = 10 ln10/mu, MFP = 10/mu (mm); T10 = 100 exp(-mu) and
  RPE = 100 - T10 for a 1 cm slab; Pb equivalent = 10 mu/mu(G4_Pb) (mm);
  rho_c HVL = rho ln2/mu (g cm-2).
  window    the +-2 sigma photopeak window as summed by run_phase2.py, bins int(E-2s)
            to int(E+2s), bin i holding pulse heights from i to i+1 keV; its share of
            the Gaussian area is Phi((hi+1-E)/s) - Phi((lo-E)/s).

Only the Python standard library is needed.
"""
import math
import os
import re
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, 'data')
TEMPLATES = os.path.join(ROOT, 'tables', 'templates')
DEPOSITED = os.path.join(ROOT, 'tables')

P1_FILES = [os.path.join(DATA, 'phase1', f) for f in
            ('Phase1_Master_Dataset.txt', 'Calibration_Master_Dataset.txt',
             'Controls_Master_Dataset.txt')] + \
           [os.path.join(DATA, 'phase1_added', f) for f in
            ('Phase1_AddedEnergies_Dataset.txt', 'Calibration_AddedEnergies_Dataset.txt',
             'Controls_AddedEnergies_Dataset.txt', 'Phase1_Mn54_Dataset.txt',
             'Calibration_Mn54_Dataset.txt', 'Controls_Mn54_Dataset.txt')]
P2_FILES = [os.path.join(DATA, 'phase2', 'Phase2_Master_Dataset.txt'),
            os.path.join(DATA, 'phase2_added', 'Phase2_AddedEnergies_Dataset.txt')]
XCOM_FILES = [os.path.join(DATA, 'reference', 'NIST_XCOM_values.txt'),
              os.path.join(DATA, 'reference', 'NIST_XCOM_values_added_energies_mixture.txt')]

ENERGIES = [59.5, 80.9979, 122.06065, 241.997, 356.0, 511.0, 662.0, 834.848, 1173.0, 1332.0]
THICKNESSES = [2.0, 4.0, 6.0, 8.0, 10.0]
FILLERS = ['Pb', 'W', 'BaSO4', 'Bi2O3', 'Ti3C2O2']
LOADINGS = [5, 10, 15, 20, 25, 30]
DESIGN = ['PPS_0Wt'] + ['%s_%dWt' % (f, w) for f in FILLERS for w in LOADINGS]

# Densities of the Geant4 materials, g cm-3, as in src/DetectorConstruction.cc.
RHO_PPS = 1.35
RHO_FILLER = {'Pb': 11.34, 'W': 19.25, 'BaSO4': 4.50, 'Bi2O3': 8.90, 'Ti3C2O2': 5.44,
              'TiC': 4.93, 'TiO2': 4.23}
RHO_NIST = {'G4_Pb': 11.35, 'G4_W': 19.30}


def density(mat, rho_filler=None):
    """Inverse rule of mixtures, rounded to four decimals as in the Geant4 source."""
    if mat in RHO_NIST:
        return RHO_NIST[mat]
    if mat == 'PPS_0Wt':
        return RHO_PPS
    filler, wt = mat.rsplit('_', 1)
    w = int(wt[:-2]) / 100.0
    rf = RHO_FILLER[filler] if rho_filler is None else rho_filler
    return round(1.0 / (w / rf + (1.0 - w) / RHO_PPS), 4)


def energy_key(value):
    hits = [e for e in ENERGIES if abs(value - e) <= 5e-4 * e]
    if len(hits) != 1:
        raise RuntimeError('energy %r matches %d campaign energies' % (value, len(hits)))
    return hits[0]


def load_counts(paths):
    """{(material, energy): {thickness: (I0, I)}}; stops on a repeated run."""
    runs = defaultdict(dict)
    for path in paths:
        for raw in open(path, encoding='utf-8'):
            c = [s.strip() for s in raw.split('|')]
            if len(c) < 5 or not re.match(r'^[\d.]+$', c[0]):
                continue
            key = (c[1], energy_key(float(c[0])))
            t = float(c[2])
            if t in runs[key]:
                raise RuntimeError('repeated run %s %s mm in %s' % (key, t, path))
            runs[key][t] = (int(float(c[3])), int(float(c[4])))
    for key, s in runs.items():
        if sorted(s) != THICKNESSES:
            raise RuntimeError('%s does not have the five thicknesses' % (key,))
    return dict(runs)


def coefficients(runs):
    """mu (cm-1) and the number of thicknesses used, for every series."""
    mu, used = {}, {}
    for key, s in runs.items():
        if all(i > 0 for _, i in s.values()):
            mu[key] = sum(math.log(i0 / i) / (t / 10.0) for t, (i0, i) in s.items()) / 5.0
            used[key] = 5
        elif key[0] in RHO_NIST and s[2.0][1] > 0:
            i0, i = s[2.0]
            mu[key] = math.log(i0 / i) / 0.2
            used[key] = 1
        elif key[0] in RHO_NIST:
            mu[key] = None
            used[key] = 0
        else:
            raise RuntimeError('%s has a zero count' % (key,))
    return mu, used


def load_xcom(paths):
    """{(material, energy): mass attenuation coefficient with coherent, cm2 g-1}."""
    out = {}
    for path in paths:
        cur = None
        for raw in open(path, encoding='utf-8'):
            line = raw.strip()
            if not line:
                continue
            m = re.match(r'^(\d+)%?\s+(\S+)', line)
            if m and '\t' not in line:
                n, name = m.group(1), m.group(2)
                cur = 'PPS_0Wt' if name == 'PPS' else (name if name.startswith('G4_') else '%s_%sWt' % (name, n))
                continue
            cols = line.split('\t')
            if len(cols) != 8 or cur is None:
                continue
            try:
                v = [float(x) for x in cols]
            except ValueError:
                continue
            key = (cur, energy_key(v[0] * 1000.0))
            if key in out:
                raise RuntimeError('repeated XCOM entry %s' % (key,))
            out[key] = v[6]
    return out


R1 = load_counts(P1_FILES)
R2 = load_counts(P2_FILES)
MU1, USED1 = coefficients(R1)
MU2, USED2 = coefficients(R2)
XCOM = load_xcom(XCOM_FILES)


def E(s):
    return energy_key(float(s))


def fix(v, p):
    return '%.*f' % (int(p), v)


def signed(v, p=2):
    s = '%+.*f' % (int(p), v)
    if float(s) == 0:
        s = '%.*f' % (int(p), 0.0)
    return '$%s$' % s


def mac1(m, e):
    return MU1[(m, e)] / density(m)


def dev(m, e):
    x = XCOM[(m, e)]
    return 100.0 * (mac1(m, e) - x) / x


def off(m, e):
    return 100.0 * (MU2[(m, e)] - MU1[(m, e)]) / MU1[(m, e)]


def energies(arg):
    return ENERGIES if arg == 'all' else [E(arg)]


def mu_x(runs, m, e, x):
    i0, i = runs[(m, e)][float(x)]
    return math.log(i0 / i) / (float(x) / 10.0)


def enh(mu, load, e):
    m = 'PPS_0Wt' if load == '0' else 'Ti3C2O2_%sWt' % load
    return 100.0 * (mu[(m, e)] - mu[('PPS_0Wt', e)]) / mu[('PPS_0Wt', e)]


def calib(m, e):
    n = USED1[(m, E(e))]
    if n == 0:
        return '--$^{b}$'
    return '%.3f' % MU1[(m, E(e))] + ('$^{a}$' if n == 1 else '')


def calib_mac(m, e):
    n = USED1[(m, E(e))]
    return '--' if n == 0 else '%.4f' % (MU1[(m, E(e))] / density(m))


LABEL = {'Pb': 'Pb/PPS', 'W': 'W/PPS', 'BaSO4': '\\BaSO/PPS', 'Bi2O3': '\\BiO/PPS',
         'Ti3C2O2': '\\TiCO/PPS'}


def energy_text(e):
    return ('%r' % e)[:-2] if e == int(e) else '%r' % e


def where(item):
    """'Pb/PPS, 30 \\wt, 80.9979 keV' for the (value, material, energy) given."""
    _, m, e = item
    if m == 'PPS_0Wt':
        return 'pure PPS, %s keV' % energy_text(e)
    filler, wt = m.rsplit('_', 1)
    return '%s, %s \\wt, %s keV' % (LABEL[filler], wt[:-2], energy_text(e))


def shortfall(value):
    """Table 1 words these as 'below Phase 1'; stop rather than print a wrong word."""
    if value >= 0:
        raise RuntimeError('Phase 2 offset %.3f %% is not below Phase 1; Table 1 wording needs changing' % value)
    return -value


def i0_of(e):
    vals = {v[0] for (m, en), s in R2.items() if en == E(e) for v in s.values()}
    if len(vals) != 1:
        raise RuntimeError('Phase 2 I0 at %s keV is not one value' % e)
    return vals.pop()


def fwhm(e):
    return 2.06 * math.sqrt(float(e))


def window_share(e):
    """Percentage of the Gaussian photopeak inside the summed bins at energy e."""
    s = fwhm(e) / 2.355
    lo, hi = int(e - 2 * s), int(e + 2 * s)
    phi = lambda z: 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))
    return 100.0 * (phi((hi + 1 - e) / s) - phi((lo - e) / s))


def pick(which, values):
    return min(values) if which == 'min' else max(values)


def sens_mu(rf, e='59.5'):
    """Phase 1 mu of 30 wt % Ti3C2O2/PPS if the MXene density were rf: the mass
    coefficient is kept and the composite density recomputed."""
    m = 'Ti3C2O2_30Wt'
    return mac1(m, E(e)) * density(m, float(rf))


FUNCTIONS = {
    # Phase 1 and Phase 2 coefficients
    'mu1': lambda m, e, p: fix(MU1[(m, E(e))], p),
    'mu2': lambda m, e, p: fix(MU2[(m, E(e))], p),
    'mac1': lambda m, e, p: fix(mac1(m, E(e)), p),
    'xmu': lambda m, e, p: fix(XCOM[(m, E(e))] * density(m), p),
    'dev': lambda m, e: signed(dev(m, E(e))),
    'off': lambda m, e: signed(off(m, E(e))),
    # deviation from XCOM over the 31 composites
    'apd_mean': lambda a: '%.3f' % (sum(abs(dev(m, e)) for e in energies(a) for m in DESIGN) / (31 * len(energies(a)))),
    'apd_max': lambda a: '%.3f' % max(abs(dev(m, e)) for e in energies(a) for m in DESIGN),
    'n31': lambda a: str(31 * len(energies(a))),
    'apd_where': lambda: where(max((abs(dev(m, e)), m, e) for e in ENERGIES for m in DESIGN)),
    # Phase 1 to Phase 2 offset over the 31 composites
    'off_mean': lambda a: signed(sum(off(m, e) for e in energies(a) for m in DESIGN) / (31 * len(energies(a)))),
    'off_hi': lambda a: signed(max(off(m, e) for e in energies(a) for m in DESIGN)),
    'off_lo': lambda a: signed(min(off(m, e) for e in energies(a) for m in DESIGN)),
    'off_mean_abs': lambda: '%.2f' % shortfall(sum(off(m, e) for e in ENERGIES for m in DESIGN) / 310.0),
    'off_max_abs': lambda: '%.2f' % shortfall(min(off(m, e) for e in ENERGIES for m in DESIGN)),
    'off_where': lambda: where(min((off(m, e), m, e) for e in ENERGIES for m in DESIGN)),
    'offx': lambda e, x: signed(sum(100.0 * (mu_x(R2, m, E(e), x) - mu_x(R1, m, E(e), x)) / mu_x(R1, m, E(e), x)
                                    for m in DESIGN) / 31.0),
    # figures of merit
    'hvl1': lambda m, e: '%.2f' % (10 * math.log(2) / MU1[(m, E(e))]),
    'tvl1': lambda m, e: '%.2f' % (10 * math.log(10) / MU1[(m, E(e))]),
    'mfp1': lambda m, e: '%.2f' % (10 / MU1[(m, E(e))]),
    't10_1': lambda m, e: '%.1f' % (100 * math.exp(-MU1[(m, E(e))])),
    'hvl2': lambda m, e: '%.2f' % (10 * math.log(2) / MU2[(m, E(e))]),
    'rpe2': lambda m, e: '%.1f' % (100 * (1 - math.exp(-MU2[(m, E(e))]))),
    'peq': lambda m, e: '%.3f' % (10 * MU1[(m, E(e))] / MU1[('G4_Pb', E(e))]),
    'rhohvl': lambda m, e: '%.3f' % (density(m) * math.log(2) / MU1[(m, E(e))]),
    'enh1': lambda load, e: '%.1f' % enh(MU1, load, E(e)),
    'enh2': lambda load, e: '%.1f' % enh(MU2, load, E(e)),
    # calibration materials
    'cal': calib,
    'calmac': calib_mac,
    'calpts': lambda m, e: str(USED1[(m, E(e))]),
    # detector window and reference counts
    'fwhm': lambda e: '%.1f' % fwhm(e),
    'res': lambda e: '%.1f' % (100 * fwhm(e) / float(e)),
    'sigma': lambda e: '%.2f' % (fwhm(e) / 2.355),
    'bins': lambda e: '%d to %d' % (int(float(e) - 2 * fwhm(e) / 2.355), int(float(e) + 2 * fwhm(e) / 2.355)),
    'i0': lambda e: '{:,}'.format(i0_of(e)),
    'i0share': lambda e: '%.2f' % (100.0 * i0_of(e) / 1e7),
    # sensitivity to the MXene density (Table S19)
    's14enh': lambda rf: '%.1f' % (100 * (sens_mu(rf) - MU1[('PPS_0Wt', 59.5)]) / MU1[('PPS_0Wt', 59.5)]),
    's14hvl': lambda rf: '%.2f' % (10 * math.log(2) / sens_mu(rf)),
    's14ratio': lambda rf: '%.2f' % (MU1[('Pb_30Wt', 59.5)] / sens_mu(rf)),
    's14t1332': lambda rf: '%.1f' % (100 * math.exp(-sens_mu(rf, '1332'))),
    # how far the MXene composite falls below a control at filler density rf, Phase 1,
    # percent of the control coefficient, over the energies from e0 up
    's14below': lambda ctrl, rf, e0, which: '%.2f' % pick(which, [
        100 * (MU1[(ctrl, e)] - sens_mu(rf, str(e))) / MU1[(ctrl, e)]
        for e in ENERGIES if e >= E(e0)]),
    # thickness of the MXene composite at density rf that matches the given composite,
    # as a multiple of that composite's thickness, Phase 1, energies from e0 up
    's14thick': lambda m, rf, e0, which: '%.3f' % pick(which, [
        MU1[(m, e)] / sens_mu(rf, str(e)) for e in ENERGIES if e >= E(e0)]),
    # share of the photopeak inside the summed window, over all ten energies
    'wshare': lambda which: '%.2f' % pick(which, [window_share(e) for e in ENERGIES]),
}

PLACEHOLDER = re.compile(r'@@([^@]+)@@')


def fill(text):
    def one(match):
        parts = match.group(1).split('|')
        return FUNCTIONS[parts[0]](*parts[1:])
    return PLACEHOLDER.sub(one, text)


def main(argv):
    check = '--check' in argv
    args = [a for a in argv if a != '--check']
    out = os.path.abspath(args[0] if args else 'tables_out')
    bad = 0
    count = 0
    for dirpath, _, files in os.walk(TEMPLATES):
        for name in sorted(files):
            if not name.endswith('.tex'):
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), TEMPLATES)
            text = open(os.path.join(TEMPLATES, rel), encoding='utf-8').read()
            count += len(PLACEHOLDER.findall(text))
            result = fill(text)
            dest = os.path.join(out, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, 'w', encoding='utf-8', newline='') as f:
                f.write(result)
            if check:
                ref = open(os.path.join(DEPOSITED, rel), encoding='utf-8').read()
                same = ref == result
                bad += not same
                print('%-38s %s' % (rel, 'identical' if same else 'DIFFERS'))
    print('%d computed cells written to %s' % (count, out))
    if check:
        print('all tables identical to the deposited ones' if bad == 0 else
              'PROBLEM: %d tables differ from the deposited ones' % bad)
        return 1 if bad else 0
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
