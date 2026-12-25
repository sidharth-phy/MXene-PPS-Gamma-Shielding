# -*- coding: utf-8 -*-
"""Shared data layer for the ten-energy figures.

Every quantity is computed from the transmitted and reference counts in the
master datasets, by the extraction rule of the manuscript: the coefficient of a
series is the mean of the five per-thickness values ln(I0/I)/x, x in cm.

Data locations: inside the repository (scripts in figures/, data in data/) and
inside the project archive the datasets are found relative to this file (see
below); otherwise the defaults are the repository clone and the
~/Phase1_Part2/data and ~/Phase2_Part2/data folders, which can be overridden
with the environment variables REPO, P1ADD and P2ADD.
"""
import math
import os
import re
from collections import defaultdict

HOME = os.path.expanduser('~')
HERE = os.path.dirname(os.path.abspath(__file__))
# Inside the project archive "Results and Codes for Gamma Ray Attenuation
# Project (Ten energies)" these scripts sit in
#   Codes for graphs/Ten-energy figures (Figs 3 to 8)/scripts/
# and the datasets are found relative to that, so the archive runs on its own.
ARCHIVE = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
if os.environ.get('REPO') is None and os.path.isdir(os.path.join(ARCHIVE, 'Phase 1 Part 2')):
    _p1 = os.path.join(ARCHIVE, 'Phase 1', 'data')
    _p2 = os.path.join(ARCHIVE, 'Phase 2', 'data')
    _p1b = os.path.join(ARCHIVE, 'Phase 1 Part 2', 'data')
    _p2b = os.path.join(ARCHIVE, 'Phase 2 Part 2', 'data')
    _ref = os.path.join(ARCHIVE, 'Reference data (NIST XCOM)')
    P1_FILES = [os.path.join(_p1, 'Phase1_Master_Dataset.txt'),
                os.path.join(_p1b, 'Phase1_AddedEnergies_Dataset.txt'),
                os.path.join(_p1b, 'Phase1_Mn54_Dataset.txt')]
    P2_FILES = [os.path.join(_p2, 'Phase2_Master_Dataset.txt'),
                os.path.join(_p2b, 'Phase2_AddedEnergies_Dataset.txt')]
    NIST_FILES = [os.path.join(_ref, 'NIST_XCOM_values.txt'),
                  os.path.join(_ref, 'NIST_XCOM_values_added_energies_mixture.txt')]
elif os.environ.get('REPO') is None and os.path.isdir(os.path.join(HERE, '..', 'data', 'phase1_added')):
    # Repository layout (MXene-PPS-Gamma-Shielding, v2.0.0 onwards): these scripts
    # sit in figures/ and the datasets in data/.
    _d = os.path.abspath(os.path.join(HERE, '..', 'data'))
    P1_FILES = [os.path.join(_d, 'phase1', 'Phase1_Master_Dataset.txt'),
                os.path.join(_d, 'phase1_added', 'Phase1_AddedEnergies_Dataset.txt'),
                os.path.join(_d, 'phase1_added', 'Phase1_Mn54_Dataset.txt')]
    P2_FILES = [os.path.join(_d, 'phase2', 'Phase2_Master_Dataset.txt'),
                os.path.join(_d, 'phase2_added', 'Phase2_AddedEnergies_Dataset.txt')]
    NIST_FILES = [os.path.join(_d, 'reference', 'NIST_XCOM_values.txt'),
                  os.path.join(_d, 'reference', 'NIST_XCOM_values_added_energies_mixture.txt')]
else:
    # Working layout on the author's machine (repository clone plus the
    # Phase1_Part2 and Phase2_Part2 folders); override with REPO, P1ADD, P2ADD.
    REPO = os.environ.get('REPO', os.path.join(HOME, 'MXene-PPS-Gamma-Shielding'))
    P1ADD = os.environ.get('P1ADD', os.path.join(HOME, 'Phase1_Part2', 'data'))
    P2ADD = os.environ.get('P2ADD', os.path.join(HOME, 'Phase2_Part2', 'data'))
    P1_FILES = [os.path.join(REPO, 'data', 'phase1', 'Phase1_Master_Dataset.txt'),
                os.path.join(P1ADD, 'Phase1_AddedEnergies_Dataset.txt'),
                os.path.join(P1ADD, 'Phase1_Mn54_Dataset.txt')]
    P2_FILES = [os.path.join(REPO, 'data', 'phase2', 'Phase2_Master_Dataset.txt'),
                os.path.join(P2ADD, 'Phase2_AddedEnergies_Dataset.txt')]
    NIST_FILES = [os.path.join(REPO, 'data', 'reference', 'NIST_XCOM_values.txt'),
                  os.path.join(P1ADD, 'NIST_XCOM_values_added_energies_mixture.txt')]

# Exact photon energies of the campaign, keV, as run.
ENERGIES = [59.5, 80.9979, 122.06065, 241.997, 356.0, 511.0, 662.0, 834.848,
            1173.0, 1332.0]
# Labels used on axes and panel heads (rounded); exact values go in captions.
ELABEL = {59.5: '59.5', 80.9979: '81', 122.06065: '122', 241.997: '242',
          356.0: '356', 511.0: '511', 662.0: '662', 834.848: '835',
          1173.0: '1173', 1332.0: '1332'}
LOADINGS = [5, 10, 15, 20, 25, 30]

DENS = {
    'PPS_0Wt': 1.3500,
    'Pb': {5: 1.4122, 10: 1.4804, 15: 1.5556, 20: 1.6387, 25: 1.7313, 30: 1.8350},
    'BaSO4': {5: 1.3990, 10: 1.4516, 15: 1.5084, 20: 1.5698, 25: 1.6364, 30: 1.7089},
    'W': {5: 1.4158, 10: 1.4884, 15: 1.5688, 20: 1.6584, 25: 1.7589, 30: 1.8723},
    'Bi2O3': {5: 1.4098, 10: 1.4751, 15: 1.5468, 20: 1.6258, 25: 1.7134, 30: 1.8109},
    'Ti3C2O2': {5: 1.4027, 10: 1.4597, 15: 1.5216, 20: 1.5889, 25: 1.6625, 30: 1.7432},
}

# filler key, legend label, colour, marker (same scheme as the deposited scripts)
FILLERS = [('Ti3C2O2', 'Ti$_3$C$_2$O$_2$/PPS', '#0000ff', 's'),
           ('Pb', 'Pb/PPS', '#000000', '^'),
           ('W', 'W/PPS', '#ff0000', 'D'),
           ('BaSO4', 'BaSO$_4$/PPS', '#008000', 'v'),
           ('Bi2O3', 'Bi$_2$O$_3$/PPS', '#800080', 'P')]
PPS_COLOUR = '#ffa500'

COMPOSITES = ['PPS_0Wt'] + ['%s_%dWt' % (f, w) for f, *_ in FILLERS for w in LOADINGS]


def density(mat):
    if mat == 'PPS_0Wt':
        return DENS['PPS_0Wt']
    filler, wt = mat.split('_')
    return DENS[filler][int(wt.replace('Wt', ''))]


def _energy_key(value):
    """Map a run energy read from a file to the exact campaign energy."""
    hits = [e for e in ENERGIES if abs(value - e) <= 5e-4 * e]
    if len(hits) != 1:
        raise RuntimeError('energy %r matches %d campaign energies' % (value, len(hits)))
    return hits[0]


def load_counts(paths):
    """{(material, energy): {thickness_mm: (I0, I)}}; stops on duplicates."""
    runs = defaultdict(dict)
    for path in paths:
        for raw in open(path, encoding='utf-8'):
            if '|' not in raw:
                continue
            c = [s.strip() for s in raw.split('|')]
            if len(c) < 6 or not re.match(r'^[\d.]+$', c[0]):
                continue
            e = _energy_key(float(c[0]))
            t = float(c[2])
            key = (c[1], e)
            if t in runs[key]:
                raise RuntimeError('duplicate run %s %s %s mm in %s' % (c[1], e, t, path))
            runs[key][t] = (int(float(c[3])), int(float(c[4])))
    return dict(runs)


def coefficients(runs, materials=None):
    """{(material, energy): mean of five ln(I0/I)/x, cm-1}; composites only."""
    out = {}
    for (mat, e), s in runs.items():
        if materials is not None and mat not in materials:
            continue
        if sorted(s) != [2.0, 4.0, 6.0, 8.0, 10.0]:
            raise RuntimeError('%s at %s keV does not have the five thicknesses' % (mat, e))
        if any(i <= 0 for _, i in s.values()):
            raise RuntimeError('%s at %s keV has a zero count' % (mat, e))
        out[(mat, e)] = sum(math.log(i0 / i) / (t / 10.0) for t, (i0, i) in s.items()) / 5.0
    return out


def per_thickness(runs, mat, e):
    """{thickness_mm: ln(I0/I)} for one series."""
    return {t: math.log(i0 / i) for t, (i0, i) in runs[(mat, e)].items()}


HEADER_RE = re.compile(r'^(\d+)\s+(Pb|W|BaSO4|Bi2O3|Ti3C2O2)$')
ANY_BLOCK_RE = re.compile(r'^\d+\s+\S')


def load_nist(paths=None):
    """{(material, energy): mass attenuation coefficient with coherent, cm2/g}."""
    out = {}
    for path in (paths or NIST_FILES):
        cur = None
        for raw in open(path, encoding='utf-8'):
            line = raw.strip()
            if not line:
                continue
            if line == '100% PPS':
                cur = 'PPS_0Wt'
                continue
            m = HEADER_RE.match(line)
            if m:
                cur = '%s_%sWt' % (m.group(2), m.group(1))
                continue
            if ANY_BLOCK_RE.match(line) and '\t' not in line:
                cur = None
                continue
            cols = line.split('\t')
            if len(cols) != 8 or cur is None:
                continue
            try:
                v = [float(x) for x in cols]
            except ValueError:
                continue
            key = (cur, _energy_key(v[0] * 1000.0))
            if key in out:
                raise RuntimeError('duplicate XCOM entry %s' % (key,))
            out[key] = v[6]
    missing = [(m, e) for m in COMPOSITES for e in ENERGIES if (m, e) not in out]
    if missing:
        raise RuntimeError('XCOM values missing for %d combinations, e.g. %s' % (len(missing), missing[:3]))
    return out


def load_all():
    """Phase 1 counts, Phase 2 counts, Phase 1 and Phase 2 coefficients, XCOM MAC."""
    r1 = load_counts(P1_FILES)
    r2 = load_counts(P2_FILES)
    mu1 = coefficients(r1, set(COMPOSITES))
    mu2 = coefficients(r2, set(COMPOSITES))
    for name, mu in (('Phase 1', mu1), ('Phase 2', mu2)):
        missing = [(m, e) for m in COMPOSITES for e in ENERGIES if (m, e) not in mu]
        if missing:
            raise RuntimeError('%s coefficients missing for %d combinations, e.g. %s'
                               % (name, len(missing), missing[:3]))
    return r1, r2, mu1, mu2, load_nist()
