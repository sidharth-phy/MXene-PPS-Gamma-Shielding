# -*- coding: utf-8 -*-
"""Figures of the Supplementary Material (ten-energy manuscript).

  sections.png           Fig. S1: sections of the Phase 2 collimators and detector
                         assembly, drawn by the deposited fig4.py, unchanged
  series_<energy>.png    Figs. S2 to S11: Phase 2 ln(I0/I) against slab thickness,
                         one figure per photon energy (seven panels: 5 to 30 wt %
                         of each filler and pure PPS)
  spectra.png            transmitted spectra through 10 mm of pure PPS and of the
                         five 30 wt % composites, ten panels, one per energy

ln(I0/I) is computed from the counts in the Phase 2 datasets; the spectra are the
per-run spectrum files (in the repository data/phase2/spectra and
data/phase2_added/spectra; in the project archive Phase 2/data/spectra and
Phase 2 Part 2/data/spectra_added).

Usage: python3 supp_figures.py [outdir]
"""
import math
import os
import shutil
import subprocess
import sys
import tempfile

import matplotlib
matplotlib.rcdefaults()
matplotlib.use('Agg')
matplotlib.rcParams.update({'font.family': 'DejaVu Sans', 'font.sans-serif': ['DejaVu Sans'],
                            'mathtext.fontset': 'dejavusans', 'pdf.fonttype': 42,
                            'ps.fonttype': 42})
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import LogLocator

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tenE_data as d  # noqa: E402  (data paths only; sets no style)

ARCHIVE = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
REPO_DATA = os.path.abspath(os.path.join(HERE, '..', 'data'))
if os.path.isdir(os.path.join(REPO_DATA, 'phase1_added')):
    # Repository layout: the v1.5.0 scripts are in figures/v1.5.0, the data in data/.
    _DEP = os.path.join(HERE, 'v1.5.0')
    _SPEC_A = os.path.join(REPO_DATA, 'phase2', 'spectra')
    _SPEC_B = os.path.join(REPO_DATA, 'phase2_added', 'spectra')
else:
    _DEP = os.path.join(ARCHIVE, 'Codes for graphs', 'Deposited v1.5.0 figure scripts')
    _SPEC_A = os.path.join(ARCHIVE, 'Phase 2', 'data', 'spectra')
    _SPEC_B = os.path.join(ARCHIVE, 'Phase 2 Part 2', 'data', 'spectra_added')
DEP = os.environ.get('DEPOSITED_FIGS', _DEP)
SPEC_A = os.environ.get('SPECTRA_A', _SPEC_A)
SPEC_B = os.environ.get('SPECTRA_B', _SPEC_B)
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'figures_out')

E = d.ENERGIES
ORIGINAL_SIX = (59.5, 356.0, 511.0, 662.0, 1173.0, 1332.0)
FNAME = {59.5: '59p5', 80.9979: '80p9979', 122.06065: '122p06065', 241.997: '241p997',
         356.0: '356', 511.0: '511', 662.0: '662', 834.848: '834p848', 1173.0: '1173',
         1332.0: '1332'}
L = [5, 10, 15, 20, 25, 30]
FILLERS = [('Ti3C2O2', 'Ti$_3$C$_2$O$_2$/PPS', '#0000ff', 's'), ('Pb', 'Pb/PPS', '#000000', '^'),
           ('W', 'W/PPS', '#ff0000', 'D'), ('BaSO4', 'BaSO$_4$/PPS', '#008000', 'v'),
           ('Bi2O3', 'Bi$_2$O$_3$/PPS', '#800080', 'P')]
PPS_COLOUR = '#ffa500'


# ---------------------------------------------------------------- Figs. S2 to S11
def series(energy, r2):
    def lnr(mat):
        runs = r2[(mat, energy)]
        xs = sorted(runs)
        return xs, [math.log(runs[t][0] / runs[t][1]) for t in xs]

    fig, axes = plt.subplots(2, 4, figsize=(10.60, 6.10))
    for k, (ax, wt) in enumerate(zip(axes.flat, L)):
        for key, _, colour, mk in FILLERS:
            xs, ys = lnr('%s_%dWt' % (key, wt))
            ax.plot(xs, ys, linestyle='--', marker=mk, markersize=7, linewidth=1.6, color=colour)
        ax.set_title('(%s) %d wt %%' % ('abcdefg'[k], wt), fontsize=21, pad=8)
    ax = axes.flat[6]
    xs, ys = lnr('PPS_0Wt')
    ax.plot(xs, ys, linestyle='-', marker='o', markersize=7, linewidth=1.6, color=PPS_COLOUR)
    ax.set_title('(g) pure PPS', fontsize=21, pad=8)
    for ax in list(axes.flat)[:7]:
        ax.set_xlabel('Thickness (mm)', fontsize=20)
        ax.set_ylabel('ln(I$_0$ / I)', fontsize=20)
        ax.tick_params(labelsize=18)
        ax.set_xticks([2, 6, 10])
        ax.set_xticks([4, 8], minor=True)
        ax.margins(x=0.08, y=0.10)
        ax.grid(True, alpha=0.3)
    lax = axes.flat[7]
    lax.axis('off')
    h = [Line2D([], [], color=c, linestyle='--', marker=mk, markersize=7, linewidth=1.6, label=lab)
         for _, lab, c, mk in FILLERS]
    h.append(Line2D([], [], color=PPS_COLOUR, linestyle='-', marker='o', markersize=7,
                    linewidth=1.6, label='pure PPS'))
    lax.legend(handles=h, title='Materials', loc='center', fontsize=18, title_fontsize=20,
               frameon=True, labelspacing=0.45, handlelength=1.6, borderpad=0.45,
               handletextpad=0.45)
    fig.tight_layout()
    # Second pass: more room above the panel titles, so that no title touches the
    # top tick label of its panel; laid out again from the first pass.
    for ax in list(axes.flat)[:7]:
        ax.set_title(ax.get_title(), fontsize=21, pad=14)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------- spectra
MATS = ['PPS', 'Ti3C2O2', 'Pb', 'W', 'BaSO4', 'Bi2O3']
COLORS = {'PPS': 'orange', 'Ti3C2O2': 'blue', 'Pb': 'black', 'W': 'red', 'BaSO4': 'green',
          'Bi2O3': 'purple'}
DASHES = {'PPS': None, 'Ti3C2O2': (6, 2), 'Pb': (1, 2), 'W': (5, 2, 1, 2), 'BaSO4': (9, 3),
          'Bi2O3': (3, 2, 1, 2)}
LABELS = {'PPS': 'pure PPS (baseline)', 'Ti3C2O2': 'Ti$_{3}$C$_{2}$O$_{2}$/PPS, 30 wt %',
          'Pb': 'Pb/PPS, 30 wt %', 'W': 'W/PPS, 30 wt %', 'BaSO4': 'BaSO$_{4}$/PPS, 30 wt %',
          'Bi2O3': 'Bi$_{2}$O$_{3}$/PPS, 30 wt %'}


def read_spectrum(energy, m):
    folder = SPEC_A if energy in ORIGINAL_SIX else SPEC_B
    fn = 'spec_%s%sWt_10mm_%skeV.csv' % (m, '0' if m == 'PPS' else '30', FNAME[energy])
    x, y = [], []
    for line in open(os.path.join(folder, fn)):
        s = line.strip()
        if not s or s.startswith('#'):
            continue
        p = [q for q in s.replace(',', ' ').split() if q]
        try:
            x.append(float(p[0]))
            y.append(float(p[1]))
        except (ValueError, IndexError):
            continue
    return np.array(x), np.array(y)


def spectra():
    fig, axes = plt.subplots(5, 2, figsize=(11.7, 15.4))
    for k, e in enumerate(E):
        ax = axes[k // 2][k % 2]
        for m in MATS:
            x, y = read_spectrum(e, m)
            ln, = ax.plot(x, y, drawstyle='steps-mid', color=COLORS[m], linewidth=1.3, alpha=0.95)
            if DASHES[m] is not None:
                ln.set_dashes(DASHES[m])
        ax.set_yscale('log')
        ax.set_ylim(bottom=10)
        ax.set_xlim(e - 50 if e > 50 else 0, e + 50)
        ax.grid(True, which='major', ls='-', alpha=0.25)
        ax.yaxis.set_major_locator(LogLocator(base=10.0, numticks=6))
        ax.tick_params(labelsize=16)
        ax.set_title('(%s) %s keV' % ('abcdefghij'[k], d.ELABEL[e]), fontsize=20,
                     fontweight='bold', pad=8, loc='left')
    fig.supylabel('Transmitted photon counts per 1 keV channel', fontsize=20)
    handles = []
    for m in MATS:
        h = Line2D([0], [0], color=COLORS[m], lw=2.2, label=LABELS[m])
        if DASHES[m] is not None:
            h.set_dashes(DASHES[m])
        handles.append(h)
    fig.tight_layout(rect=[0.02, 0.085, 1, 1], h_pad=1.2, w_pad=1.5)
    fig.supxlabel('Energy (keV)', fontsize=20, y=0.07)
    fig.legend(handles=handles, loc='lower center', bbox_to_anchor=(0.5, 0.0), ncol=3,
               fontsize=17, frameon=True)
    # Tick labels raised to 17 so that the powers of ten print at 6 pt or more in
    # the Supplementary Material, then laid out again.
    for ax in fig.axes[:10]:
        ax.tick_params(labelsize=17)
    fig.tight_layout(rect=[0.02, 0.085, 1, 1], h_pad=1.2, w_pad=1.5)
    return fig


# ---------------------------------------------------------------- Fig. S1
def sections(out):
    """Run the deposited fig4.py unchanged in a scratch folder and keep its PNG."""
    tmp = tempfile.mkdtemp()
    try:
        subprocess.run([sys.executable, os.path.join(DEP, 'fig4.py')], cwd=tmp, check=True,
                       stdout=subprocess.DEVNULL)
        shutil.copyfile(os.path.join(tmp, 'Figure4_Phase2_sections.png'),
                        os.path.join(out, 'sections.png'))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    _, r2, _, _, _ = d.load_all()
    sections(OUT)
    print('written', os.path.join(OUT, 'sections.png'))
    for e in E:
        f = series(e, r2)
        p = os.path.join(OUT, 'series_%s.png' % FNAME[e])
        f.savefig(p, dpi=300, facecolor='white', bbox_inches='tight')
        plt.close(f)
        print('written', p)
    f = spectra()
    p = os.path.join(OUT, 'spectra.png')
    f.savefig(p, dpi=400, bbox_inches='tight', facecolor='white')
    plt.close(f)
    print('written', p)
