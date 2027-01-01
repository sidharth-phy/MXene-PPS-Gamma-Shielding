# Published figures

This folder holds the figure files exactly as they appear in the manuscript and its
Supplementary Material, so that each one can be looked at without running anything. The
scripts in `figures/` draw them again from the deposited data:

    python3 figures/render_all_final.py figures_out

On the machine that drew them, the scripts reproduce every file here byte for byte, except
`sections.png`, which they reproduce pixel for pixel. The script saves that image with a
fully opaque alpha channel and a text and resolution note, while the published copy is
plain RGB without them, so the colours of every pixel agree but the bytes do not. The
scripts write the PDF figures under the names given in the "Written as" column.
Elsewhere the result depends on the package versions; see `figures/README.md`.

Figure numbers in this file are those of the manuscript and its Supplementary Material. The
file and script names were given before the figures were renumbered, so the number in a name
is not the figure number: `fig2` and `fig4` to `fig7` are Figs 1 to 5, and `fig1`, `fig3`
and `fig8` are Figs S13, S14 and S15. The comments inside the scripts also keep the earlier
numbers.

## PDF figures

| File | Figure | Drawn by | Written as | md5 |
|---|---|---|---|---|
| `fig1.pdf` | Fig. S13, layer structure of Ti3C2O2 | `fig1_fig2_schematics.py` | `Fig1_structure.pdf` | 3d754508efba0f6cbfe147a3d57be351 |
| `fig2.pdf` | Fig. 1, Phase 1 and Phase 2 geometries | `fig1_fig2_schematics.py` | `Fig2_geometry.pdf` | bc2e3d29a438cbe242d7c60e9d8937c3 |
| `fig3.pdf` | Fig. S14, Phase 1 Beer-Lambert series | `fig3_series.py` | `Fig3_series_ten_energies.pdf` | d8e32baadbf39ccf50da8eee3b097cc2 |
| `fig4.pdf` | Fig. 2, Phase 2 against NIST/XCOM and against Phase 1 | `fig4_replica.py` | `Fig4_replica_ten_energies.pdf` | 3318cae7e1b489da42d614cc189d4ae8 |
| `fig5.pdf` | Fig. 3, Phase 2 figures of merit | `fig5_merit.py` | `Fig5_merit_ten_energies.pdf` | 1b31ad8e387801b0e03300551f8cb2d2 |
| `fig6.pdf` | Fig. 4, coefficient against loading | `fig6_loading.py` | `Fig6_loading_ten_energies.pdf` | ed92272f7339e5d722c8781d29efd91b |
| `fig7.pdf` | Fig. 5, effective atomic number and the increase over pure PPS | `fig7_zeff.py` | `Fig7_zeff_ten_energies.pdf` | e9a824643818a7873e4cc77afbbc193c |
| `fig8.pdf` | Fig. S15, comparison with the literature | `fig8_litcomp.py` | `Fig8_litcomp_ten_energies.pdf` | 7bfda54b2f97ef4d53fd3d29658a2b22 |

`fig3.pdf` to `fig8.pdf` are drawn through `render_ten_energy_figures.py`.

## PNG figures, all in the Supplementary Material

All twelve are drawn by `supp_figures.py` under the same file names.

| File | Figure | md5 |
|---|---|---|
| `sections.png` | Fig. S1, sections through the Phase 2 geometry | eb6fe4094a0ad3716b4c34ff70daad25 |
| `series_59p5.png` | Fig. S2, Phase 2 series at 59.5 keV | 1c80302e765f7d5564632d326f4c0e3b |
| `series_80p9979.png` | Fig. S3, Phase 2 series at 80.9979 keV | 8c2d407a88e0aef64522276997cea9a9 |
| `series_122p06065.png` | Fig. S4, Phase 2 series at 122.06065 keV | 1f2db19b4f906c7a092c84d310a03f55 |
| `series_241p997.png` | Fig. S5, Phase 2 series at 241.997 keV | d6e0ded9b11794c6b089b4c64a2ce328 |
| `series_356.png` | Fig. S6, Phase 2 series at 356 keV | aed78bcc764363a480354e2c9f34f272 |
| `series_511.png` | Fig. S7, Phase 2 series at 511 keV | 6585cbeaa24f5bcdf08b1f08f152a17b |
| `series_662.png` | Fig. S8, Phase 2 series at 662 keV | 3d757ce4a2d068607be98ff385939384 |
| `series_834p848.png` | Fig. S9, Phase 2 series at 834.848 keV | 2862ca701d813f68303e51abeac5d94a |
| `series_1173.png` | Fig. S10, Phase 2 series at 1173 keV | 05c26d9ee00c033c5dd19c5fa3614ed8 |
| `series_1332.png` | Fig. S11, Phase 2 series at 1332 keV | b8913ff76f86a2fc1705a840d2304edb |
| `spectra.png` | Fig. S12, simulated NaI(Tl) spectra | b75425ac1718667b946f1d2a55641bc6 |

The file names keep the energies unrounded, with `p` in place of the decimal point.
