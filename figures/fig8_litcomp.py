# -*- coding: utf-8 -*-
"""Fig. 8: mass attenuation coefficients against photon energy, the present
work (Phase 1, all ten energies) with the measured literature values of
Table 5 at the energies the cited works report. (a) Full range on logarithmic
axes; (b) 356 to 1332 keV on linear axes. Lines only join reported points.

Usage: python3 fig8_litcomp.py [outdir]
"""
import sys
import tenE_style as st
import tenE_data as d
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, NullFormatter

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'

# Literature rows of Table 5: label, colour, marker, {energy keV: MAC cm2/g}
LIT = [
    ('Pb/UPR, 20 wt % (Kilicoglu et al., 2022)', '#000000', '^',
     {59.5: 0.9579, 356: 0.1292, 662: 0.0864, 1332: 0.0594}),
    ('Bi$_2$O$_3$/UPR, 30 wt % (Ghule et al., 2024)', '#800080', 'P',
     {356: 0.1654, 662: 0.0915, 1332: 0.0593}),
    ('PbO (bulk)/HDPE, 50 wt % (Mahmoud et al., 2018)', '#666666', 'D',
     {59.5: 2.445, 356: 0.200, 662: 0.104, 1332: 0.064}),
    ('SnO$_2$/UPR, 30 wt % (More et al., 2025)', '#008000', 'v',
     {356: 0.0999, 662: 0.0743, 1332: 0.0484}),
    ('Bi$_2$O$_3$/PMMA, 40 wt % (Alsaab and Zeghib, 2023b)', '#ff0000', 'X',
     {662: 0.0971, 1332: 0.0574}),
]


def main():
    _, _, mu1, _, _ = d.load_all()
    ours = [('Ti3C2O2_30Wt', 'Ti$_3$C$_2$O$_2$/PPS, 30 wt % (this work)', '#0000ff', 's'),
            ('PPS_0Wt', 'PPS, unfilled (this work)', d.PPS_COLOUR, 'o')]
    fig = plt.figure(figsize=(st.TEXTWIDTH_IN, 3.25))
    gs = fig.add_gridspec(1, 2, left=0.08, right=0.985, top=0.925, bottom=0.375,
                          wspace=0.26)
    a, b = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
    for ax, emin in ((a, 0), (b, 356)):
        for mat, lab, col, mk in ours:
            es = [e for e in d.ENERGIES if e >= emin]
            ax.plot(es, [mu1[(mat, e)] / d.density(mat) for e in es], '-', marker=mk,
                    color=col, label=lab, zorder=3)
        for lab, col, mk, vals in LIT:
            es = sorted(e for e in vals if e >= emin)
            ax.plot(es, [vals[e] for e in es], '--', marker=mk, color=col, label=lab)
    a.set_xscale('log')
    a.set_yscale('log')
    a.set_xlim(50, 1600)
    a.xaxis.set_major_locator(FixedLocator([60, 100, 200, 500, 1000]))
    a.set_xticklabels(['60', '100', '200', '500', '1000'])
    a.xaxis.set_minor_locator(FixedLocator(d.ENERGIES))
    a.xaxis.set_minor_formatter(NullFormatter())
    a.yaxis.set_major_locator(FixedLocator([0.05, 0.1, 0.2, 0.5, 1, 2]))
    a.set_yticklabels(['0.05', '0.1', '0.2', '0.5', '1', '2'])
    a.yaxis.set_minor_formatter(NullFormatter())
    a.set_ylim(0.04, 3.2)
    a.set_title('(a) Full range, logarithmic axes', pad=3)
    b.set_xlim(320, 1370)
    b.set_xticks([356, 511, 662, 835, 1173, 1332])
    b.set_xticklabels(['356', '511', '662', '835', '1173', '1332'])
    b.set_ylim(0.04, 0.21)
    b.set_title('(b) 356 to 1332 keV, linear axes', pad=3)
    for ax in (a, b):
        ax.set_xlabel('Energy (keV)')
        ax.set_ylabel('MAC, $\\mu/\\rho$ (cm$^2$ g$^{-1}$)')
        ax.grid(True, which='major', alpha=0.3)
    h, l = a.get_legend_handles_labels()
    fig.legend(h, l, loc='lower center', ncol=2, frameon=True,
               bbox_to_anchor=(0.53, 0.0), handlelength=2.2,
               columnspacing=1.4, borderpad=0.4, labelspacing=0.3, handletextpad=0.5)
    return st.save(fig, 'Fig8_litcomp_ten_energies', OUT), mu1


if __name__ == '__main__':
    res, mu1 = main()
    print(res)
    for mat, row in (('Ti3C2O2_30Wt', [0.3570, 0.1019, 0.0781, 0.0555]),
                     ('PPS_0Wt', [0.2502, 0.1040, 0.0801, 0.0570])):
        got = [round(mu1[(mat, e)] / d.density(mat), 4) for e in (59.5, 356.0, 662.0, 1332.0)]
        print(mat, 'Table 5', row, 'computed', got)
