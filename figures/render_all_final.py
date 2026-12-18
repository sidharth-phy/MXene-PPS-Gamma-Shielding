# -*- coding: utf-8 -*-
"""Render every figure of the ten-energy manuscript and its Supplementary Material.

    python3 render_all_final.py [outdir]

writes
    <outdir>/Manuscript figures/       Fig1_structure.pdf, Fig2_geometry.pdf and
                                       Fig3 ... Fig8 *.pdf (with a PNG preview of Figs 3 to 8)
    <outdir>/Supplementary document figures/
                                       sections.png, series_<energy>.png (ten), spectra.png

Each group runs in its own Python process, so that the type settings of one group
cannot leak into another. A line starting PROBLEM means that figure must not be used.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'figures_out')
MAN = os.path.join(OUT, 'Manuscript figures')
SUP = os.path.join(OUT, 'Supplementary document figures')

for script, out in (('fig1_fig2_schematics.py', MAN),
                    ('render_ten_energy_figures.py', MAN),
                    ('supp_figures.py', SUP)):
    subprocess.run([sys.executable, os.path.join(HERE, script), out], check=True)
print('done:', OUT)
