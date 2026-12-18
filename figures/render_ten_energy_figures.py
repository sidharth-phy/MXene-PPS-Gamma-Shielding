# -*- coding: utf-8 -*-
"""Render Figs. 3 to 8 of the ten-energy manuscript into one folder.

    python3 render_ten_energy_figures.py [outdir]

Each script prints a layout check (font sizes, text overlaps, legends kept
outside the plotting areas, everything inside the canvas). Any line starting
with PROBLEM means the figure must not be used.
"""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else 'figures_out')
for s in ('fig3_series', 'fig4_replica', 'fig5_merit', 'fig6_loading', 'fig7_zeff',
          'fig8_litcomp'):
    sys.argv = [s + '.py', OUT]
    runpy.run_path(os.path.join(HERE, s + '.py'), run_name='__main__')
print('done:', OUT)
