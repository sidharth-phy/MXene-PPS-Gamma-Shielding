# Figure scripts

These scripts draw every figure of the ten-energy manuscript and of its Supplementary
Material from the datasets in `data/`. From the repository root:

    python3 figures/render_all_final.py figures_out

This writes `figures_out/Manuscript figures/` (Figs 1 to 8 as PDF, with a PNG preview of
Figs 3 to 8) and `figures_out/Supplementary document figures/` (Fig. S1, the ten
per-energy series figures and the spectra figure, as PNG). Each group runs in its own
Python process. A line starting `PROBLEM` in the output means that figure must not be used.

The figure numbers in this file are those of release v2.0.1. In the submitted
article, figures 1, 3 and 8 here are Figs S13, S14 and S15 of the Supplementary Material,
and figures 2 and 4 to 7 here are Figs 1 to 5 of the manuscript.

| Script | Draws |
|---|---|
| `fig1_fig2_schematics.py` | Fig. 1, Ti3C2O2 structure, and Fig. 2, Phase 1 and Phase 2 geometry, from the v1.5.0 scripts `fig1.py`, `fig2.py` and `fig3.py` with three label positions moved (listed at the head of the script; it stops if any edit does not find its text) |
| `render_ten_energy_figures.py` | runs `fig3_series.py` to `fig8_litcomp.py` |
| `fig3_series.py` | Fig. 3, Phase 1 Beer-Lambert series at 30 wt %, one panel per energy |
| `fig4_replica.py` | Fig. 4, Phase 2 against NIST/XCOM and against Phase 1 |
| `fig5_merit.py` | Fig. 5, Phase 2 figures of merit |
| `fig6_loading.py` | Fig. 6, Phase 2 coefficient against filler loading |
| `fig7_zeff.py` | Fig. 7, effective atomic number and the increase of the MXene composite over pure PPS |
| `fig8_litcomp.py` | Fig. 8, comparison with published composites |
| `supp_figures.py` | Fig. S1 (from the v1.5.0 `fig4.py`, unchanged), the per-energy series figures and the transmitted spectra |
| `tenE_data.py` | reads the datasets and computes the coefficients, the mean over the five thicknesses of ln(I0/I)/x |
| `tenE_style.py`, `tenE_check.py` | type sizes, and the layout check each figure prints |

The scripts need numpy and matplotlib. Drawn with Python 3.13, matplotlib 3.11.2, numpy
2.5.3 and fonttools 4.67.0 on Linux, the PDFs of Figs 2 to 8 came out byte for byte the
same as the submitted ones; matplotlib embeds the fonts with fonttools, and another
fonttools version or zlib build can change the bytes of every PDF, but not what it draws.
Fig. 1 and the PNG files can still differ slightly, by a pixel or two in size or in where
text falls, since the placing of text on the pixel grid can differ between builds of
matplotlib; the plotted values do not depend on the machine.

`fig8_litcomp.py` prints a self-check of the eight Phase 1 values in Table 5, for pure PPS
and 30 wt % Ti3C2O2/PPS at four energies. One reference value in that check, pure PPS at
356 keV, was corrected from 0.1041 to 0.1040 to match the table; the correction did not
change the figure. In release v2.0.1 the legend entry for Mahmoud et al. (2018) became
"PbO (bulk)/HDPE", as in Table 5.

`v1.5.0/` holds the scripts of the earlier fifteen-figure arrangement; see its README.
