# -*- coding: utf-8 -*-
"""Figs. 1 and 2 of the ten-energy manuscript, as vector PDF.

Fig. 1: Ti3C2O2 MXene structure, drawn by the deposited fig1.py.
Fig. 2: (a) Phase 1 narrow-beam geometry (deposited fig2.py) and (b) Phase 2
        side elevation (deposited fig3.py), side by side.

The deposited v1.5.0 scripts are run unchanged except for three label
positions, made so that no text touches a leader line or arrow:
  fig1.py  arrow to "Titanium (Ti) layers" starts at X0 - 2.5 (was X0 - 3.1)
  fig2.py  leader to the composite target starts at (-1.35, -4.05) (was (-1.6, -4.9))
  fig2.py  "Source" label at y = 4.6 (was 4.2)
The drawing itself (geometry, dimensions, labels) is otherwise the deposited one.

Usage: python3 fig1_fig2_schematics.py [outdir]
"""
import io
import contextlib
import os
import sys

import matplotlib
matplotlib.rcdefaults()
matplotlib.use('Agg')
matplotlib.rcParams.update({'font.family': 'DejaVu Sans', 'font.sans-serif': ['DejaVu Sans'],
                            'mathtext.fontset': 'dejavusans', 'pdf.fonttype': 42,
                            'ps.fonttype': 42})
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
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
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'figures_out')
META = {'CreationDate': None, 'ModDate': None}


def run_into(path, ax, edits):
    """Run a deposited drawing script on the given axes, with exact text edits."""
    src = open(path, encoding='utf-8').read()
    for old, new in edits:
        if src.count(old) != 1:
            raise SystemExit('PROBLEM: expected text not found once in %s: %s' % (path, old))
        src = src.replace(old, new)
    src = src.replace('fig.savefig(', '(lambda *a, **k: None)(')
    real_subplots, real_tight = plt.subplots, plt.tight_layout
    plt.subplots = lambda *a, **k: (ax.figure, ax)
    plt.tight_layout = lambda *a, **k: None
    g = {'__name__': '__main__', '__file__': path}
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(src, path, 'exec'), g)
    finally:
        plt.subplots, plt.tight_layout = real_subplots, real_tight
    return g


def fig1():
    fig = plt.figure(figsize=(7.28, 5.37))
    ax = fig.add_subplot(111)
    run_into(os.path.join(DEP, 'fig1.py'), ax,
             [("arrow(X0 - 3.1, ZT['Ti_top'] + 0.45, X0 - 0.55, ZT['Ti_top'] + 0.2)",
               "arrow(X0 - 2.5, ZT['Ti_top'] + 0.42, X0 - 0.55, ZT['Ti_top'] + 0.2)")])
    fig.tight_layout(pad=0.2)
    return fig


def fig2():
    fig = plt.figure(figsize=(14.0, 7.6))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.0], wspace=0.03,
                          left=0.0, right=1.0, top=0.94, bottom=0.0)
    axa, axb = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
    run_into(os.path.join(DEP, 'fig2.py'), axa,
             [("leader(-1.6, -4.9, -0.55, -2.2)", "leader(-1.35, -4.05, -0.55, -2.2)"),
              ("lab(-10.0, 4.2, 'Source\\n$z$ = \u221210 cm')",
               "lab(-10.0, 4.6, 'Source\\n$z$ = \u221210 cm')")])
    run_into(os.path.join(DEP, 'fig3.py'), axb, [])
    axa.set_title('(a) Phase 1 narrow beam', fontsize=19, loc='left')
    axb.set_title('(b) Phase 2 side elevation', fontsize=19, loc='left')
    for a in fig.axes:
        a.set_anchor('N')
    return fig


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for stem, make in (('Fig1_structure', fig1), ('Fig2_geometry', fig2)):
        f = make()
        p = os.path.join(OUT, stem + '.pdf')
        f.savefig(p, bbox_inches='tight', facecolor='white', metadata=META)
        plt.close(f)
        print('written', p)
