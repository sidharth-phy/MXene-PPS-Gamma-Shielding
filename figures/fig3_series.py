# -*- coding: utf-8 -*-
"""Fig. 3: Phase 1 five-point Beer-Lambert series at 30 wt %, one panel per
photon energy (ten energies), with pure PPS for reference.

Each point is ln(I0/I) for one slab, computed from the Phase 1 counts. Points
are joined for legibility; no line is fitted.

Usage: python3 fig3_series.py [outdir]
"""
import sys
import tenE_style as st
import tenE_data as d
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'


def main():
    r1, *_ = d.load_all()
    fig, axes = plt.subplots(2, 5, figsize=(st.TEXTWIDTH_IN, 3.75))
    fig.subplots_adjust(left=0.088, right=0.99, top=0.93, bottom=0.225,
                        wspace=0.42, hspace=0.42)
    for k, (ax, e) in enumerate(zip(axes.flat, d.ENERGIES)):
        for key, lab, col, mk in d.FILLERS:
            s = d.per_thickness(r1, '%s_30Wt' % key, e)
            xs = sorted(s)
            ax.plot(xs, [s[x] for x in xs], ls='--', marker=mk, color=col, label=lab)
        s = d.per_thickness(r1, 'PPS_0Wt', e)
        xs = sorted(s)
        ax.plot(xs, [s[x] for x in xs], ls='-', marker='o', color=d.PPS_COLOUR,
                label='pure PPS')
        ax.set_title('(%s) %s keV' % ('abcdefghij'[k], d.ELABEL[e]), pad=3)
        ax.set_xticks([2, 6, 10])
        ax.set_xticks([4, 8], minor=True)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4, min_n_ticks=3))
        ax.set_ylim(0, ax.get_ylim()[1] * 1.06)
        ax.margins(x=0.08)
        ax.grid(True, alpha=0.3)
        if k % 5 == 0:
            ax.set_ylabel('ln(I$_0$ / I)')
    fig.text(0.539, 0.135, 'Thickness (mm)', ha='center', va='center', fontsize=8.7)
    h, l = axes.flat[0].get_legend_handles_labels()
    fig.legend(h, l, loc='lower center', ncol=6, frameon=True,
               bbox_to_anchor=(0.539, 0.01), handlelength=2.2, columnspacing=1.2,
               borderpad=0.4, handletextpad=0.5)
    return st.save(fig, 'Fig3_series_ten_energies', OUT)


if __name__ == '__main__':
    print(main())
