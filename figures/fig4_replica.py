# -*- coding: utf-8 -*-
"""Fig. 4: Phase 2 laboratory replica at the ten photon energies.

(a) Phase 2 coefficients of pure PPS and 30 wt % Pb/PPS with the NIST/XCOM
    mixture-rule values.
(b) Mean absolute deviation of the Phase 2 per-thickness coefficients from
    NIST/XCOM, pure PPS and the five 30 wt % composites.
(c) Shortfall of the Phase 2 coefficient against Phase 1, percent of the
    Phase 1 value, against filler loading; each point is the mean over the
    five filler systems, and 0 wt % is the unfilled matrix.

Usage: python3 fig4_replica.py [outdir]
"""
import math
import sys
import numpy as np
import tenE_style as st
import tenE_data as d
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, NullFormatter, NullLocator

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
E = d.ENERGIES
XT = [60, 100, 200, 500, 1000]


def energy_axis(ax):
    ax.set_xscale('log')
    ax.set_xlim(50, 1600)
    ax.xaxis.set_major_locator(FixedLocator(XT))
    ax.set_xticklabels([str(x) for x in XT])
    ax.xaxis.set_minor_locator(FixedLocator(E))
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel('Energy (keV)')


def dev_per_thickness(r2, nist, mat, e):
    lac_nist = nist[(mat, e)] * d.density(mat)
    vals = [abs(math.log(i0 / i) / (t / 10.0) - lac_nist) / lac_nist * 100.0
            for t, (i0, i) in r2[(mat, e)].items()]
    return sum(vals) / len(vals)


def compute():
    r1, r2, mu1, mu2, nist = d.load_all()
    a = {}
    for mat in ('PPS_0Wt', 'Pb_30Wt'):
        a[mat] = ([mu2[(mat, e)] for e in E], [nist[(mat, e)] * d.density(mat) for e in E])
    b = {}
    for mat in ['PPS_0Wt'] + ['%s_30Wt' % f for f, *_ in d.FILLERS]:
        b[mat] = [dev_per_thickness(r2, nist, mat, e) for e in E]
    c = {}
    for e in E:
        row = [100.0 * (mu1[('PPS_0Wt', e)] - mu2[('PPS_0Wt', e)]) / mu1[('PPS_0Wt', e)]]
        for w in d.LOADINGS:
            v = [100.0 * (mu1[('%s_%dWt' % (f, w), e)] - mu2[('%s_%dWt' % (f, w), e)])
                 / mu1[('%s_%dWt' % (f, w), e)] for f, *_ in d.FILLERS]
            row.append(sum(v) / len(v))
        c[e] = row
    return a, b, c


def main():
    a, b, c = compute()
    fig = plt.figure(figsize=(st.TEXTWIDTH_IN, 3.45))
    gs = fig.add_gridspec(1, 3, left=0.075, right=0.985, top=0.925, bottom=0.42,
                          wspace=0.42)
    ax1, ax2, ax3 = [fig.add_subplot(gs[0, k]) for k in range(3)]

    # (a)
    for mat, lab, col in (('Pb_30Wt', 'Pb/PPS, 30 wt %', '#000000'),
                          ('PPS_0Wt', 'pure PPS', d.PPS_COLOUR)):
        sim, ref = a[mat]
        ax1.plot(E, sim, '-o', color=col, label='%s, Phase 2' % lab, zorder=3)
        ax1.plot(E, ref, '--x', color=col, markersize=4.5, mew=0.9,
                 label='%s, NIST/XCOM' % lab, zorder=2)
    ax1.set_yscale('log')
    ax1.yaxis.set_major_locator(FixedLocator([0.05, 0.1, 0.2, 0.5, 1, 2, 5]))
    ax1.set_yticklabels(['0.05', '0.1', '0.2', '0.5', '1', '2', '5'])
    ax1.yaxis.set_minor_formatter(NullFormatter())
    ax1.set_ylim(0.06, 5)
    ax1.set_ylabel('LAC, $\\mu$ (cm$^{-1}$)')
    energy_axis(ax1)
    ax1.set_title('(a) Phase 2 against NIST/XCOM', pad=3)
    ax1.grid(True, which='major', alpha=0.3)

    # (b)
    styles = [('PPS_0Wt', 'pure PPS', d.PPS_COLOUR, 'o', '-')] + \
             [('%s_30Wt' % f, lab, col, mk, '--') for f, lab, col, mk in d.FILLERS]
    for mat, lab, col, mk, ls in styles:
        ax2.plot(E, b[mat], ls=ls, marker=mk, color=col, label=lab)
    ax2.axhline(5.0, color='#555555', lw=0.8, ls=':')
    ax2.text(1450, 5.0 + 0.12, '5 % (Phase 1 criterion)', ha='right',
             va='bottom', fontsize=7.2, color='#555555')
    ax2.set_ylim(0, 6.0)
    ax2.set_ylabel('Deviation from NIST/XCOM (%)')
    energy_axis(ax2)
    ax2.set_title('(b) Deviation from NIST/XCOM', pad=3)
    ax2.grid(True, which='major', alpha=0.3)

    # (c)
    # ordinal ramp kept out of the pale end of viridis, and each energy given
    # its own marker with a dark outline, so the lines stay distinct in print
    # and in greyscale
    cmap = plt.get_cmap('viridis')
    marks = ['o', 's', '^', 'D', 'v', 'P', 'X', '<', '>', 'h']
    xs = [0] + d.LOADINGS
    for k, e in enumerate(E):
        ax3.plot(xs, c[e], '-', marker=marks[k], color=cmap(0.78 * k / (len(E) - 1)),
                 markersize=3.2, markeredgecolor='#222222', markeredgewidth=0.4,
                 label='%s keV' % d.ELABEL[e])
    ax3.set_xticks(xs)
    ax3.set_xlabel('Filler weight fraction (wt %)')
    ax3.set_ylabel('Shortfall against Phase 1 (%)')
    ax3.set_ylim(0, max(max(v) for v in c.values()) * 1.12)
    ax3.set_title('(c) Phase 1 to Phase 2 offset', pad=3)
    ax3.grid(True, alpha=0.3)

    # legends below each panel, outside the axes
    for ax, ncol in ((ax1, 1), (ax2, 2), (ax3, 2)):
        h, l = ax.get_legend_handles_labels()
        ax.legend(h, l, loc='upper center', bbox_to_anchor=(0.5, -0.26), ncol=ncol,
                  frameon=True, handlelength=2.0, columnspacing=0.9,
                  borderpad=0.35, labelspacing=0.25, handletextpad=0.4)
    return st.save(fig, 'Fig4_replica_ten_energies', OUT), a, b, c


if __name__ == '__main__':
    print(main()[0])
