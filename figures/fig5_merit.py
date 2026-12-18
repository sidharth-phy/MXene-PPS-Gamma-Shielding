# -*- coding: utf-8 -*-
"""Fig. 5: Phase 2 figures of merit for pure PPS and the five 30 wt %
composites at the ten photon energies: (a) mass attenuation coefficient,
(b) half-value layer, (c) radiation protection efficiency of a 10 mm panel.

MAC = mu / rho, HVL = ln 2 / mu, RPE = (1 - exp(-mu t)) x 100 %, t = 1 cm.

Usage: python3 fig5_merit.py [outdir]
"""
import math
import sys
import tenE_style as st
import tenE_data as d
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, NullFormatter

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


def compute():
    _, _, _, mu2, _ = d.load_all()
    out = {}
    for mat in ['PPS_0Wt'] + ['%s_30Wt' % f for f, *_ in d.FILLERS]:
        mu = [mu2[(mat, e)] for e in E]
        out[mat] = ([m / d.density(mat) for m in mu],
                    [10.0 * math.log(2) / m for m in mu],
                    [(1 - math.exp(-m * 1.0)) * 100.0 for m in mu])
    return out


def main():
    v = compute()
    fig = plt.figure(figsize=(st.TEXTWIDTH_IN, 2.85))
    gs = fig.add_gridspec(1, 3, left=0.075, right=0.985, top=0.91, bottom=0.30,
                          wspace=0.40)
    axes = [fig.add_subplot(gs[0, k]) for k in range(3)]
    styles = [('PPS_0Wt', 'pure PPS', d.PPS_COLOUR, 'o', '-')] + \
             [('%s_30Wt' % f, lab, col, mk, '--') for f, lab, col, mk in d.FILLERS]
    for mat, lab, col, mk, ls in styles:
        for k, ax in enumerate(axes):
            ax.plot(E, v[mat][k], ls=ls, marker=mk, color=col, label=lab)
    a, b, c = axes
    a.set_yscale('log')
    a.set_ylabel('MAC, $\\mu/\\rho$ (cm$^2$ g$^{-1}$)')
    a.yaxis.set_major_locator(FixedLocator([0.05, 0.1, 0.2, 0.5, 1, 2]))
    a.set_yticklabels(['0.05', '0.1', '0.2', '0.5', '1', '2'])
    a.yaxis.set_minor_formatter(NullFormatter())
    a.set_title('(a) Mass attenuation coefficient', pad=3)
    b.set_yscale('log')
    b.set_ylabel('HVL (mm)')
    b.yaxis.set_major_locator(FixedLocator([1, 2, 5, 10, 20, 50, 100]))
    b.set_yticklabels(['1', '2', '5', '10', '20', '50', '100'])
    b.yaxis.set_minor_formatter(NullFormatter())
    b.set_title('(b) Half-value layer', pad=3)
    c.set_ylim(0, 105)
    c.set_ylabel('RPE at 10 mm (%)')
    c.set_title('(c) RPE of a 10 mm panel', pad=3)
    for ax in axes:
        energy_axis(ax)
        ax.grid(True, which='major', alpha=0.3)
    h, l = a.get_legend_handles_labels()
    fig.legend(h, l, loc='lower center', ncol=6, frameon=True,
               bbox_to_anchor=(0.53, 0.0), handlelength=2.2, columnspacing=1.2,
               borderpad=0.4, handletextpad=0.5)
    return st.save(fig, 'Fig5_merit_ten_energies', OUT), v


if __name__ == '__main__':
    print(main()[0])
