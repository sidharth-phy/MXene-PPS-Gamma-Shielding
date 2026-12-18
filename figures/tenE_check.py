# -*- coding: utf-8 -*-
"""Layout checks on a drawn matplotlib figure, done on the artists themselves.

1. Every visible text is set at 7 pt or more (the canvas is the printed size,
   so the set size is the printed size; mathtext super- and subscripts print
   at 0.7 of it and are reported separately).
2. No two visible texts overlap (bounding boxes, rotated labels included).
3. No legend overlaps any axes area (legends are kept outside the plots).
4. Every text and legend lies inside the canvas.
"""
from matplotlib.text import Text
from matplotlib.legend import Legend


def check(fig, min_pt=7.0):
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    W, H = fig.bbox.width, fig.bbox.height
    ticklabels = set()
    for ax in fig.axes:
        for axis, lim in ((ax.xaxis, ax.get_xlim()), (ax.yaxis, ax.get_ylim())):
            lo, hi = min(lim), max(lim)
            for tk in axis.get_major_ticks() + axis.get_minor_ticks():
                for lab in (tk.label1, tk.label2):
                    ticklabels.add(id(lab))
                    if not (lo - 1e-12 <= tk.get_loc() <= hi + 1e-12):
                        lab._offview = True
    texts = [t for t in fig.findobj(Text)
             if t.get_visible() and t.get_text().strip()
             and not getattr(t, '_offview', False)]
    problems, scripts = [], 0
    boxes = []
    for t in texts:
        fs = t.get_fontsize()
        if fs < min_pt:
            problems.append('text %r at %.1f pt' % (t.get_text(), fs))
        if '$' in t.get_text() and ('^' in t.get_text() or '_' in t.get_text()):
            scripts += 1
        bb = t.get_window_extent(r)
        if bb.x0 < -0.5 or bb.y0 < -0.5 or bb.x1 > W + 0.5 or bb.y1 > H + 0.5:
            problems.append('text %r outside canvas' % t.get_text())
        boxes.append((t, bb))
    # text-text overlaps (ignore texts that belong to the same legend box, which
    # matplotlib lays out without overlap, and tick labels of one axis with themselves
    # only if they actually intersect)
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i][1], boxes[j][1]
            ox = min(a.x1, b.x1) - max(a.x0, b.x0)
            oy = min(a.y1, b.y1) - max(a.y0, b.y0)
            if ox > 0.5 and oy > 0.5:
                problems.append('texts overlap: %r and %r'
                                % (boxes[i][0].get_text(), boxes[j][0].get_text()))
    legends = fig.findobj(Legend)
    axes = [ax for ax in fig.axes if ax.get_visible() and ax.axison]
    for lg in legends:
        lb = lg.get_window_extent(r)
        own = set(id(t) for t in lg.get_texts()) | {id(lg.get_title())}
        for t, bb in boxes:
            if id(t) in own:
                continue
            gap = 4.0      # points of clear space required around a legend
            if (bb.x0 < lb.x1 + gap and bb.x1 > lb.x0 - gap and
                    bb.y0 < lb.y1 + gap and bb.y1 > lb.y0 - gap):
                problems.append('legend touches text %r' % t.get_text())
        if lb.x0 < -0.5 or lb.y0 < -0.5 or lb.x1 > W + 0.5 or lb.y1 > H + 0.5:
            problems.append('legend outside canvas')
        for ax in axes:
            ab = ax.get_window_extent(r)
            ox = min(lb.x1, ab.x1) - max(lb.x0, ab.x0)
            oy = min(lb.y1, ab.y1) - max(lb.y0, ab.y0)
            if ox > 0.5 and oy > 0.5:
                problems.append('legend overlaps an axes area')
    return problems, scripts, len(texts)
