# -*- coding: utf-8 -*-
"""Fig. 6: Phase 2 linear attenuation coefficient against filler weight
fraction, one panel per photon energy (ten energies). Every series starts from
the pure PPS value at 0 wt %.

Usage: python3 fig6_loading.py [outdir]
"""
import sys
import tenE_style as st
import tenE_data as d
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'


def main():
    _, _, _, mu2, _ = d.load_all()
    xs = [0] + d.LOADINGS
    fig, axes = plt.subplots(2, 5, figsize=(st.TEXTWIDTH_IN, 3.75))
    fig.subplots_adjust(left=0.088, right=0.99, top=0.93, bottom=0.225,
                        wspace=0.42, hspace=0.42)
    for k, (ax, e) in enumerate(zip(axes.flat, d.ENERGIES)):
        for key, lab, col, mk in d.FILLERS:
            ys = [mu2[('PPS_0Wt', e)]] + [mu2[('%s_%dWt' % (key, w), e)] for w in d.LOADINGS]
            ax.plot(xs, ys, ls='-', marker=mk, color=col, label=lab)
        ax.set_title('(%s) %s keV' % ('abcdefghij'[k], d.ELABEL[e]), pad=3)
        ax.set_xticks([0, 10, 20, 30])
        ax.set_xticks([5, 15, 25], minor=True)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4, min_n_ticks=3, steps=[1, 2, 2.5, 5, 10]))
        lo, hi = ax.get_ylim()
        ax.set_ylim(lo - 0.04 * (hi - lo), hi + 0.06 * (hi - lo))
        ax.margins(x=0.06)
        ax.grid(True, alpha=0.3)
        if k % 5 == 0:
            ax.set_ylabel('LAC, $\\mu$ (cm$^{-1}$)')
    fig.text(0.539, 0.135, 'Filler weight fraction (wt %)', ha='center', va='center',
             fontsize=8.7)
    h, l = axes.flat[0].get_legend_handles_labels()
    fig.legend(h, l, loc='lower center', ncol=5, frameon=True,
               bbox_to_anchor=(0.539, 0.01), handlelength=2.2, columnspacing=1.2,
               borderpad=0.4, handletextpad=0.5)
    return st.save(fig, 'Fig6_loading_ten_energies', OUT)


if __name__ == '__main__':
    print(main())
