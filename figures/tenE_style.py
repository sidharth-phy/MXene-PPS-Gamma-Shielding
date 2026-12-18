# -*- coding: utf-8 -*-
"""Shared typography for the ten-energy figures.

The canvas is drawn at the printed width, so a font size given here is the size
it prints at. Nothing is set below 7 pt, the Elsevier minimum.
"""
import matplotlib
matplotlib.rcdefaults()
matplotlib.use('Agg')
matplotlib.rcParams.update({
    'font.family': 'DejaVu Sans',
    'font.sans-serif': ['DejaVu Sans'],
    'mathtext.fontset': 'dejavusans',
    'pdf.fonttype': 42,
    'ps.fonttype': 42,
    'font.size': 8,
    'axes.titlesize': 8.7,
    'axes.labelsize': 8.7,
    'xtick.labelsize': 7.5,
    'ytick.labelsize': 7.5,
    'legend.fontsize': 8.7,
    'legend.title_fontsize': 8.7,
    'axes.linewidth': 0.6,
    'xtick.major.width': 0.6,
    'ytick.major.width': 0.6,
    'xtick.minor.width': 0.5,
    'ytick.minor.width': 0.5,
    'lines.linewidth': 1.0,
    'lines.markersize': 3.6,
    'grid.linewidth': 0.4,
    'savefig.dpi': 600,
})

TEXTWIDTH_IN = 7.2      # elsarticle 5p full text width, as the current figure PDFs


def save(fig, stem, outdir):
    import os
    os.makedirs(outdir, exist_ok=True)
    png = os.path.join(outdir, stem + '.png')
    pdf = os.path.join(outdir, stem + '.pdf')
    import tenE_check
    probs, scripts, n = tenE_check.check(fig)
    print('layout check on %s: %d texts, %d with super/subscripts, %d problems'
          % (stem, n, scripts, len(probs)))
    for p_ in probs:
        print('  PROBLEM', p_)
    # Fixed canvas, no tight bounding box: the printed size is the canvas size.
    fig.savefig(png, dpi=600, facecolor='white')
    fig.savefig(pdf, facecolor='white', metadata={'CreationDate': None, 'ModDate': None})
    return png, pdf
