# -*- coding: utf-8 -*-
"""Fig. 7: (a) effective atomic number of the formulations from Mayneord's
power law (m = 2.94), a compositional parameter that enters no attenuation
calculation; (b) percentage increase of the Phase 2 linear attenuation coefficient of
Ti3C2O2/PPS over the unfilled matrix, 100 (mu - mu_PPS) / mu_PPS, by loading
and photon energy (ten energies).

The effective atomic number follows analysis/effective_atomic_number.py.

Usage: python3 fig7_zeff.py [outdir]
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

EL = {'H': (1, 1.008), 'C': (6, 12.011), 'O': (8, 15.999), 'S': (16, 32.06),
      'Ti': (22, 47.867), 'Ba': (56, 137.327), 'W': (74, 183.84),
      'Pb': (82, 207.2), 'Bi': (83, 208.980)}


def _frac(formula):
    tot = sum(EL[e][1] * n for e, n in formula.items())
    return {e: EL[e][1] * n / tot for e, n in formula.items()}


PPS = _frac({'C': 6, 'H': 4, 'S': 1})
FILL = {'Pb': _frac({'Pb': 1}), 'W': _frac({'W': 1}),
        'BaSO4': _frac({'Ba': 1, 'S': 1, 'O': 4}), 'Bi2O3': _frac({'Bi': 2, 'O': 3}),
        'Ti3C2O2': _frac({'Ti': 3, 'C': 2, 'O': 2})}


def zeff(filler, wt, m=2.94):
    wf = wt / 100.0
    w = {}
    for e, f in PPS.items():
        w[e] = w.get(e, 0.0) + f * (1 - wf)
    for e, f in FILL[filler].items():
        w[e] = w.get(e, 0.0) + f * wf
    terms = {e: wi * EL[e][0] / EL[e][1] for e, wi in w.items()}
    tot = sum(terms.values())
    return sum((t / tot) * EL[e][0] ** m for e, t in terms.items()) ** (1.0 / m)


def main():
    _, _, _, mu2, _ = d.load_all()
    xs = [0] + d.LOADINGS
    fig = plt.figure(figsize=(6.34, 2.95))
    gs = fig.add_gridspec(1, 2, left=0.085, right=0.985, top=0.915, bottom=0.40,
                          wspace=0.30)
    a, b = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
    for key, lab, col, mk in d.FILLERS:
        a.plot(xs, [zeff(key, w) for w in xs], '-', marker=mk, color=col, label=lab)
    a.axhline(zeff('Pb', 0), color=d.PPS_COLOUR, ls='--', lw=1.0, label='pure PPS')
    a.set_xticks(xs)
    a.set_ylim(0, 60)
    a.set_xlabel('Filler weight fraction (wt %)')
    a.set_ylabel('Effective atomic number, $Z_{\\mathrm{eff}}$')
    a.set_title('(a) Effective atomic number', pad=3)
    a.grid(True, alpha=0.3)

    cmap = plt.get_cmap('Blues')
    ramp = ['o', 's', '^', 'D', 'v', 'P']
    for k, w in enumerate(d.LOADINGS):
        ys = [100.0 * (mu2[('Ti3C2O2_%dWt' % w, e)] - mu2[('PPS_0Wt', e)]) / mu2[('PPS_0Wt', e)]
              for e in E]
        b.plot(E, ys, '-', marker=ramp[k], color=cmap(0.5 + 0.5 * k / 5),
               markeredgecolor='#08306b', markeredgewidth=0.4,
               label='%d wt %%' % w)
    b.set_xscale('log')
    b.set_xlim(50, 1600)
    b.xaxis.set_major_locator(FixedLocator(XT))
    b.set_xticklabels([str(x) for x in XT])
    b.xaxis.set_minor_locator(FixedLocator(E))
    b.xaxis.set_minor_formatter(NullFormatter())
    b.set_xlabel('Energy (keV)')
    b.set_ylabel('Increase over pure PPS (%)')
    b.set_ylim(0, None)
    lo, hi = b.get_ylim()
    b.set_ylim(0, hi * 1.05)
    b.set_title('(b) Ti$_3$C$_2$O$_2$/PPS increase (Phase 2)', pad=3)
    b.grid(True, which='major', alpha=0.3)

    for ax, ncol, title in ((a, 3, None), (b, 3, 'Filler loading')):
        h, l = ax.get_legend_handles_labels()
        ax.legend(h, l, loc='upper center', bbox_to_anchor=(0.5, -0.27), ncol=ncol,
                  frameon=True, title=title,
                  handlelength=2.0, columnspacing=0.9, borderpad=0.35,
                  labelspacing=0.25, handletextpad=0.4)
    return st.save(fig, 'Fig7_zeff_ten_energies', OUT)


if __name__ == '__main__':
    print(main())
