"""v5_cathedral_exterior — Frasier's warehouse from outside. Only one water tower stands in this set. A second one was painted beside it in angles 11, 15
and 16, and a corner of another picture was pasted into the sky of angle 9 with a hard edge. The tower goes and the sky and the works behind it are carried
on from beside it; the pasted corner takes the light of the sky it stands in, and the wires run on through it."""
from touch import *

OF = {8: '5baccc1b49d610c23e1e012eafe9b946', 10: '281b3831f3768af40a72a42aefeab09b', 14: '9290de8e927e563d0276e115e66933e4', 15: 'd59090faaad6d97d533b862768732bdc'}


def go(p, parts, block=None, lam=.02):
    """what stands beside a place, laid there: its own colours, and at the rim the light of the sky round it"""
    T = p.o.copy()
    for m, dx, dy in parts: g, _ = shifted(p.o, dx, dy); T[m] = g[m]
    p.fill(parts, block=block, tgt=T, lam=lam)


def v008(p):
    seam = [(1974, -4), (1806, 90), (1799, 175), (1795, 236)]; strip = line(p.o, seam, 17); C = poly(p.o, seam + [(1790, 262), (1850, 330), (1900, 402), (2049, 402), (2049, -4)]) | (strip & rect(p.o, 0, 0, 2048, 240))      # the pasted corner, down to the works
    p.fill([(C, 0, 0)], bad=strip)                                # its hard edge says nothing about the sky
    for a, b in (((1794, 174), (2049, 121)), ((1794, 207), (2049, 160))): p.wire([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 3), b], (14, 20, 30), 1.7, .85, within=C)


def v010(p):
    roof = poly(p.o, [(560, 400), (740, 417), (860, 430), (860, 500), (560, 500)]) | rect(p.o, 728, 398, 744, 420)
    up = poly(p.o, [(796, 276), (846, 302), (846, 346), (744, 346), (744, 302)]); low = poly(p.o, [(743, 345), (848, 345), (850, 430), (742, 420)]) & ~roof
    go(p, [(up, -165, 0), (low, 250, 6)], roof)


def v014(p):
    up = poly(p.o, [(796, 279), (845, 305), (845, 346), (742, 346), (742, 305)]); gable = poly(p.o, [(736, 474), (798, 426), (862, 455), (862, 500), (736, 500)])
    left = poly(p.o, [(740, 345), (800, 345), (800, 440), (745, 470)]) & ~gable; right = poly(p.o, [(800, 345), (848, 345), (848, 452), (800, 432)]) & ~gable
    go(p, [(up, -165, 0), (left, 152, 0), (right, 245, 0)], gable)


def v015(p):
    up = poly(p.o, [(1500, 236), (1568, 236), (1592, 268), (1592, 332), (1466, 332), (1466, 272)]); low = poly(p.o, [(1464, 331), (1594, 331), (1586, 452), (1462, 462)])
    W = [[(1440, a + 1.5), (1610, b - 1)] for a, b in ((257, 246), (266.5, 255.5), (275, 264.5))]; near = np.any([line(p.o, w, 9) for w in W], 0)
    row = np.arange(up.shape[0])[:, None]; go(p, [(up & (row < 284), 0, -46), (up & (row >= 284), -150, -93), (low, 216, 0)], near, .015)
    for w in W: p.wire(w, (16, 24, 36), 1.7, .8, within=dil(up, 3))
