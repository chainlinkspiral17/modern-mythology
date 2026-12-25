"""v6_meadowlark_circle — one water tower, one sun. The tower stands south-east of the circle (right in angles 1, 2, 5, 16 and at the left edge of
angle 11); the painter put a second one, and twice a second sun, in other directions. They are taken out: the sky from beside them at the same height,
so that the bands of the dawn go on, and the hazy treeline from beside it. Leaves, roofs, lamps and posts in front stay the painter's."""
from touch import *

OF = {2: 'c9a13bcba59dfe5a323370458a28d832', 3: '3732366d6259a97d6001dee662d923bf', 5: 'bca1d766197a9f7efbe9981586318081', 6: '919eb5f295238a5d175be03773a95d10', 7: '9706ae6cd397d882ec4b92b90e3c80dd', 8: '95980ed3a52fdffe3dd4c6bbe14c0616', 10: 'c14d07285e215cc0e3213c0cf0de904d', 11: '2d926d9bb97ea576545be8d1d0bc89a7', 12: '164fcbd09297be0d94ad67b9fead607a', 13: '648a176313f62084ccb270df545695dd', 14: '6e4fa9921b64047787a2e049b43488ec'}


def dark(p, pts, T, grow=0, least=8, blue=9):
    """what is dark and not bluish (leaves and branches; the tower's shaded steel is blue) inside a polygon; specks under `least` pixels don't count"""
    b = cv2.GaussianBlur(p.o, (0, 0), .7); m = (lum(b) < T) & (b[..., 0] - b[..., 2] < blue) & poly(p.o, pts); n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    return dil(m & (st[:, 4] >= least)[lab], grow)


def beside(p, parts, keep=None, bad=None, grow=0, block=True, **k):
    """parts = [(polygon or mask, dx, dy)]: fill each from dx, dy away. keep = leaves in front; bad = what the donor must not give (trees in a sky)"""
    kp = p.keep if keep is None else p.keep | keep; H, W = p.keep.shape; q = []
    for m, dx, dy in parts:
        m = (m if isinstance(m, np.ndarray) else poly(p.o, m)); q.append((dil(m, grow) & ~kp, dx, dy))
    p.fill(q, block=kp if block else None, bad=bad, **k)


def strips(p, legs, keep=None):
    """legs seen in front of leaves or haze: [(points, width, dx, dy)], each healed from close by"""
    for pts, w, dx, dy in legs:
        m = line(p.o, pts, w) & ~p.keep
        if keep is not None: m &= ~keep
        p.fill([(m, dx, dy)])


def tank(x0, x1, xt, yt, ys, yr, yb):
    """outline of tower top: tank from x0 to x1, aerial at xt (top yt), shoulder ys, rail between yr and yb"""
    c = (x0 + x1) / 2; r = (x1 - x0) / 2
    return [(xt - 20, yt + 14), (xt - 5, yt), (xt + 5, yt), (xt + 20, yt + 14)] + [(c + r * np.cos(t), ys + (yt + 16 - ys) * np.sin(t) ** .8) for t in np.linspace(np.pi / 3, 0, 8)] + [(x1 + 11, yr), (x1 + 11, yb), (x0 - 11, yb), (x0 - 11, yr)] + [(c + r * np.cos(t), ys + (yt + 16 - ys) * np.sin(t) ** .8) for t in np.linspace(np.pi, 2 * np.pi / 3, 8)]


def crowns(shape, C, floor, seed=1, leaf=4.5, soft=1.1):
    """silhouette of trees far off in the haze: round clumps on crowns C = [(cx, cy, rx, ry)], solid from the line `floor` = [(x, y), ...] down"""
    r = np.random.default_rng(seed); s = 4; H, W = shape; xs = [c[0] for c in C]; x0 = int(max(0, min(xs) - 90)); x1 = int(min(W, max(xs) + 90)); a = np.zeros((H * s, (x1 - x0) * s), np.uint8)
    for cx, cy, rx, ry in C:
        for _ in range(int(7 + rx * ry / 14)):
            t = r.uniform(0, 2 * np.pi); q = np.sqrt(r.random()); z = leaf * r.uniform(.6, 1.25)
            cv2.ellipse(a, (int((cx + np.cos(t) * rx * q - x0) * s), int((cy + np.sin(t) * ry * q) * s)), (int(z * s), int(z * s * r.uniform(.65, .95))), r.uniform(0, 180), 0, 360, 255, -1)
    f = np.array(floor, float); X = np.arange(x0, x1); Y = np.interp(X, f[:, 0], f[:, 1]); n = cv2.GaussianBlur(r.normal(0, 1, (1, len(X))).astype(np.float32), (0, 0), 5)[0]; Y = Y + n / n.std() * 1.5
    P = [((x - x0) * s, y * s) for x, y in zip(X, Y)]; cv2.fillPoly(a, [np.array([(0, H * s)] + P + [(a.shape[1], H * s)], np.int32)], 255)
    a = cv2.resize(cv2.GaussianBlur(a.astype(np.float32) / 255, (0, 0), s * soft), (x1 - x0, H), interpolation=cv2.INTER_AREA); o = np.zeros((H, W), np.float32); o[:, x0:x1] = a; return o


def hazecol(p, x0, x1, ys, m=None):
    """row by row colour of the haze, learnt between x0 and x1 (rows ys = (from, to)), held beyond them"""
    v = np.zeros(p.keep.shape, bool); v[ys[0]:ys[1], x0:x1] = True
    if m is not None: v &= m
    c = np.array([p.o[y][v[y]].mean(0) if v[y].sum() > 3 else [np.nan] * 3 for y in range(ys[0], ys[1])]); g = ~np.isnan(c[:, 0]); y = np.arange(ys[0], ys[1])
    c = np.stack([np.interp(np.arange(p.o.shape[0]), y[g], c[g, i]) for i in range(3)], 1); c = cv2.GaussianBlur(c[:, None].astype(np.float32), (0, 0), sigmaX=.1, sigmaY=5)
    return np.repeat(c, p.o.shape[1], 1)


def view(p, M, sky, keep=None, bad=None, far=None, lam=.002, rag=None, soft=None):
    """what one would see with nothing in the way: the sky from its donors, the far trees far = (silhouette, colour) over it, then all of it settled into the rim.
    rag = plain sky in which the border of M may run uneven, streak by streak; soft = the leaves in `keep` whose cut edge is to be softened"""
    kp = p.keep if keep is None else p.keep | keep
    if rag is not None:
        d = cv2.distanceTransform((~M).astype(np.uint8), cv2.DIST_L2, 5); n = np.random.default_rng(21).normal(0, 1, M.shape).astype(np.float32); n = cv2.GaussianBlur(n, (0, 0), 9, sigmaY=2.2); n = np.minimum(n / n.std(), 1.4)
        M = M | ((d < 7 + 7 * n) & poly(p.o, rag))
    M = M & ~kp
    n, lab, st, _ = cv2.connectedComponentsWithStats(M.astype(np.uint8), connectivity=4); M &= (st[:, 4] >= 30)[lab]   # no lone pixels among the leaves
    G = p.im
    for q in sky:                                                   # one after the other, so that no light or shade gathers where two donors meet
        m = (q[0] if isinstance(q[0], np.ndarray) else poly(p.o, q[0])) & M; G = fill(G, [(m,) + tuple(q[1:4])], kp, bad if len(q) < 5 or bad is None else q[4](bad), p.im)
    if far is not None:
        a, c = far; n = cv2.GaussianBlur(np.random.default_rng(8).normal(0, 1, M.shape).astype(np.float32), (0, 0), 4); n = n / n.std() * 2.2 + grain(M.shape, 1.6, 9, .9)[..., 0]
        G = over(G, c + n[..., None], a)                             # beyond M too, so that the haze meets the haze outside without a step
    p.im = fill(p.im, [(M, 0, 0)], kp, None, G, tgt=G, lam=lam); p.T |= M
    if soft is not None:                                            # leaves cut out of the old view: their own dark colour, a soft edge
        e = soft & ~ero(soft, 1); C, _ = smooth(p.o, ero(soft, 1) | (soft & (lum(p.o) < 45)), 1.3); a = cv2.GaussianBlur(soft.astype(np.float32), (0, 0), .75); c = np.where((soft & ~e)[..., None], p.o, C)
        z = dil(M, 1) & (dil(soft, 1)); base = p.im.copy(); B, _ = smooth(p.im, M, 1.5); base[soft] = B[soft]; p.im = np.where(z[..., None], over(base, c, a), p.im); p.T |= z


ALL = [(-9, -9), (2057, -9), (2057, 1160), (-9, 1160)]


def mir(p, m, c, dy=0):
    """fill m from the mirror image about the column c"""
    return (m, p.o.shape[1] - 1 - 2 * c, dy, p.im[:, ::-1], lambda b: b[:, ::-1])


def drawn(p, m, c, k):
    """fill m with the sky left of the column c, mirrored and drawn out k times along the streaks"""
    x = np.clip(c - np.abs(np.arange(p.o.shape[1]) - c) / k, 0, None); i = np.floor(x).astype(int); f = (x - i)[None, :, None].astype(np.float32)
    return (m, 0, 0, p.im[:, i] * (1 - f) + p.im[:, i + 1] * f, lambda b: b[:, i] | b[:, i + 1])


def behind(p, k, leg, T=42):
    """a leg that stands behind the leaves k: only what is really dark there is leaf"""
    k = k & ~(poly(p.o, leg) & (lum(p.o) > T)); n, lab, st, _ = cv2.connectedComponentsWithStats(k.astype(np.uint8), connectivity=4); return k & (st[:, 4] >= 14)[lab]


def leaves(p, C, dx, dy=0, seed=3, leaf=3.2, keep=None):
    """grow a leafy edge: clumps on crowns C filled with the same tree's leaves from dx, dy away (for a tree that a leg had cut off straight)"""
    a = crowns(p.keep.shape, C, [(0, 9999), (2048, 9999)], seed, leaf, .6)
    if keep is not None: a = a * ~keep
    p.put(shifted(p.im, dx, dy)[0], a)


def v005(p):
    M = dil(poly(p.o, tank(1769, 1864, 1816, 322, 345, 377, 398)) | poly(p.o, [(1764, 392), (1870, 392), (1874, 440), (1878, 494), (1866, 502), (1845, 498), (1832, 486), (1824, 478), (1818, 466), (1812, 452), (1800, 446), (1790, 440), (1778, 436), (1764, 432)]), 4)
    k = dark(p, [(1700, 420), (1845, 420), (1845, 520), (1700, 520)], 62) | dark(p, [(1840, 466), (1900, 466), (1900, 520), (1840, 520)], 52)
    view(p, M, [(ALL, 124, 0)], k, rag=[(1700, 305), (1925, 305), (1925, 425), (1700, 425)], soft=k)
    f = (lum(p.o) < 122) & rect(p.o, 1300, 444, 1400, 480)
    sun(p, [(1332, 436), (1382, 436), (1382, 462), (1332, 462)], [(1318, 400), (1392, 400), (1388, 437), (1322, 437)], (80, 1356, -62), f)


def v006(p):
    M = dil(poly(p.o, tank(750, 809, 780, 368, 390, 413, 432)) | poly(p.o, [(746, 428), (815, 428), (816, 503), (806, 506), (800, 498), (793, 496), (786, 486), (778, 480), (770, 474), (762, 472), (750, 476), (745, 470)]), 4)
    k = dark(p, [(690, 452), (751, 452), (753, 466), (764, 466), (766, 470), (775, 470), (779, 476), (790, 478), (790, 490), (801, 490), (804, 500), (804, 520), (690, 520)], 66)
    k = behind(p, k, [(744, 440), (754, 440), (753, 480), (745, 480)])
    view(p, M, [(ALL, 82, 0), mir(p, [(700, 340), (840, 340), (840, 446), (700, 446)], 940)], k, rag=[(704, 355), (860, 355), (860, 456), (704, 440)], soft=k)


def v010(p):
    M = dil(poly(p.o, tank(1596, 1672, 1634, 315, 336, 365, 382)) | poly(p.o, [(1590, 378), (1674, 378), (1676, 474), (1662, 480), (1648, 484), (1640, 482), (1638, 460), (1628, 446), (1626, 436), (1612, 430), (1590, 432)]), 4)
    k = dark(p, [(1500, 405), (1650, 405), (1650, 500), (1500, 500)], 60) | dark(p, [(1660, 440), (1700, 440), (1700, 520), (1660, 520)], 55) | poly(p.o, [(1600, 484), (1700, 484), (1700, 520), (1600, 520)])
    post = poly(p.o, [(1691, 280), (1716, 280), (1712, 520), (1687, 520)])     # the lamp post: it stays, and no sky is taken from where it stands
    view(p, M, [(ALL, 134, 0)], k | post, dil(post, 4), rag=[(1545, 300), (1686, 300), (1682, 405), (1545, 405)], soft=k & ~rect(p.o, 1500, 484, 1700, 520))
    f = poly(p.o, [(1180, 424), (1200, 424), (1280, 436), (1280, 480), (1180, 480)])
    sun(p, [(1230, 410), (1272, 410), (1272, 440), (1230, 440)], [(1216, 380), (1286, 380), (1282, 408), (1222, 408)], 48, f)
    p.keep |= f; clump(p, [(1236, 427, 5, 3), (1245, 430, 5, 2), (1255, 431, 5, 2), (1264, 431, 4, 2)], (1212, 425), leaf=2.4)


def v011(p):
    M = dil(poly(p.o, tank(849, 905, 879, 342, 364, 390, 408)) | poly(p.o, [(844, 402), (910, 402), (910, 434), (900, 440), (892, 440), (892, 450), (886, 453), (878, 460), (864, 470), (842, 472)]), 4)
    k = dark(p, [(800, 415), (843, 415), (842, 470), (800, 470)], 60) | dark(p, [(866, 458), (871, 455), (874, 450), (884, 446), (892, 446), (891, 440), (900, 439), (908, 434), (913, 426), (930, 420), (930, 510), (840, 510), (840, 474), (858, 472)], 66, blue=5)
    view(p, M, [(ALL, 165, 0), mir(p, [(800, 320), (960, 320), (960, 418), (800, 418)], 960)], k, rag=[(806, 330), (950, 330), (950, 425), (806, 425)], soft=k)
    leaves(p, [(841, 438, 3, 5), (843, 449, 4, 5), (844, 460, 5, 5), (846, 468, 5, 4)], -15)


def clump(p, C, at, seed=7, leaf=3.4, soft=.9):
    """a crown in the haze, in the colour the haze has round the point `at`"""
    c = p.im[at[1] - 3:at[1] + 4, at[0] - 3:at[0] + 4].reshape(-1, 3).mean(0); p.put(np.ones_like(p.im) * c + grain(p.keep.shape, 1.5, 4, .9), crowns(p.keep.shape, C, [(0, 9999), (2048, 9999)], seed, leaf, soft))


def graft(p, pts, w, dx, seed=5):
    """a leg in front of a near tree: the tree's own leaves from dx away are laid over it, clump by clump"""
    q = np.array(pts, float); Y = np.arange(q[0, 1] + 3, q[-1, 1], 5); leaves(p, [(np.interp(y, q[:, 1], q[:, 0]), y, w / 2 - 1, 3.5) for y in Y], dx, seed=seed, leaf=2.6)


def v002(p):
    M = dil(poly(p.o, tank(1856, 1974, 1914, 292, 335, 368, 394)) | poly(p.o, [(1893, 288), (1909, 292), (1912, 283), (1917, 283), (1920, 292), (1934, 288), (1934, 314), (1893, 314)]) | poly(p.o, [(1850, 388), (1982, 388), (1978, 442), (1962, 446), (1950, 466), (1930, 468), (1918, 458), (1905, 464), (1885, 470), (1872, 476), (1850, 474)]), 4)
    d = dark(p, [(1866, 520), (1866, 480), (1882, 471), (1888, 462), (1892, 453), (1899, 452), (1902, 456), (1906, 450), (1914, 450), (1922, 453), (1930, 450), (1936, 463), (1944, 462), (1949, 458), (1954, 441), (1964, 434), (1969, 440), (1976, 440), (1977, 414), (1984, 412), (2047, 400), (2047, 520)], 66, blue=6)
    k = d | poly(p.o, [(1843, 473), (1864, 473), (1864, 520), (1800, 520), (1800, 494), (1843, 494)])
    view(p, M, [mir(p, ALL, 1806)], k, None, (crowns(M.shape, [(1860, 459, 8, 5), (1878, 462, 8, 5), (1899, 448, 10, 7), (1916, 440, 12, 8), (1936, 450, 8, 6), (1950, 452, 7, 5)], [(1840, 464), (1880, 466), (1920, 448), (1950, 456)], 2), hazecol(p, 1826, 1851, (458, 492))),
         rag=[(1826, 270), (2030, 270), (2030, 400), (1990, 408), (1990, 420), (1826, 440)], soft=d)


def v003(p):
    M = dil(poly(p.o, tank(1792, 1898, 1845, 256, 300, 332, 352)) | poly(p.o, [(1786, 346), (1904, 346), (1904, 400), (1890, 398), (1876, 396), (1858, 400), (1852, 412), (1850, 428), (1788, 428)]), 4)
    d = dark(p, [(1700, 372), (1812, 380), (1812, 420), (1788, 420), (1788, 432), (1700, 432)], 62) | dark(p, [(1848, 412), (1858, 394), (1880, 388), (1886, 390), (1892, 396), (1906, 386), (1940, 386), (1940, 440), (1848, 440)], 58)
    d |= dark(p, [(1806, 412), (1813, 408), (1826, 408), (1828, 399), (1836, 401), (1836, 429), (1804, 429)], 76, blue=16) | dark(p, [(1835, 404), (1848, 404), (1848, 420), (1835, 420)], 55, blue=14) | dark(p, [(1900, 366), (1945, 330), (1945, 440), (1900, 440)], 70)
    k = d | rect(p.o, 1700, 428, 2047, 600); b = dil(dark(p, [(1905, 330), (2047, 330), (2047, 440), (1905, 440)], 80, blue=60), 3) | rect(p.o, 1905, 337, 2048, 460)
    view(p, M, [(ALL, 138, 0), ([(1700, 336), (1920, 336), (1920, 440), (1700, 440)], 138, -48, .6 * p.o)], k, b, (crowns(M.shape, [(1790, 404, 6, 6), (1806, 408, 7, 6), (1846, 414, 6, 4)], [(1780, 412), (1810, 414), (1850, 420)], 3), hazecol(p, 1802, 1816, (400, 427))),
         rag=[(1774, 246), (1908, 246), (1908, 372), (1786, 372), (1774, 360)], soft=d)


def v007(p):
    M = dil(poly(p.o, [(-9, 300), (8, 300), (14, 289), (26, 289), (31, 300), (45, 303), (64, 314), (76, 328), (76, 360), (83, 364), (84, 382), (78, 392), (81, 496), (68, 502), (52, 500), (44, 486), (40, 470), (28, 450), (20, 442), (-9, 432)]), 4)
    d = dark(p, [(-9, 426), (14, 428), (20, 446), (36, 446), (44, 470), (46, 510), (-9, 510)], 66) | dark(p, [(72, 462), (110, 462), (110, 520), (72, 520)], 56)
    view(p, M, [mir(p, ALL, 122)], d | rect(p.o, 97, 0, 130, 700), soft=d)
    leaves(p, [(50, 500, 9, 6), (62, 497, 10, 8), (73, 491, 8, 9)], 112)


def v008(p):
    M = dil(poly(p.o, [(1368, 226), (1372, 214), (1395, 199), (1412, 190), (1424, 188), (1427, 172), (1437, 172), (1441, 180), (1448, 180), (1450, 193), (1470, 198), (1494, 208), (1494, 340), (1484, 366), (1464, 364), (1456, 382), (1436, 384), (1426, 394), (1412, 400), (1388, 402), (1372, 410), (1360, 412), (1340, 392), (1346, 340), (1352, 290), (1351, 246), (1360, 236), (1361, 232), (1366, 232)]), 4)
    d = dark(p, [(1340, 410), (1360, 400), (1420, 392), (1424, 382), (1452, 376), (1456, 358), (1484, 346), (1490, 430), (1340, 430)], 74)
    k = d | dark(p, [(1490, 150), (1560, 150), (1560, 430), (1462, 430), (1477, 350), (1487, 330)], 60, blue=14) | poly(p.o, [(1200, 366), (1309, 362), (1340, 390), (1362, 414), (1380, 430), (1200, 430)])
    b = dil(dark(p, [(1150, 150), (1322, 150), (1322, 420), (1150, 420)], 90, blue=60), 3) | rect(p.o, 1150, 324, 1350, 430) | dil(dark(p, [(1000, 140), (1200, 140), (1200, 230), (1000, 230)], 90, blue=60), 3)
    view(p, M, [(ALL, -148, 0), mir(p, [(1300, 214), (1560, 214), (1560, 276), (1300, 276)], 1275, -62), drawn(p, [(1300, 262), (1560, 262), (1560, 420), (1300, 420)], 1344, 4.2)], k, b,
         (crowns(M.shape, [(1350, 350, 8, 5), (1362, 345, 7, 6), (1376, 341, 9, 7), (1390, 339, 9, 8), (1404, 336, 10, 8), (1417, 333, 9, 8), (1430, 339, 10, 7), (1444, 336, 9, 8), (1458, 331, 10, 8), (1472, 329, 9, 8), (1486, 334, 9, 9)], [(1330, 352), (1365, 347), (1390, 341), (1412, 336), (1432, 341), (1450, 337), (1475, 331), (1490, 336)], 4, 3.6), hazecol(p, 1328, 1346, (346, 388), lum(p.o) < 100)),
         rag=[(1318, 192), (1420, 192), (1360, 300), (1356, 318), (1318, 318)], soft=d)


def v012(p):
    t = poly(p.o, [(1330, 300), (1368, 304), (1369, 330), (1330, 330)]) | poly(p.o, [(1479, 283), (1482, 282), (1540, 282), (1540, 330), (1479, 330)])
    M = dil(poly(p.o, tank(1372, 1474, 1422, 178, 215, 234, 266)) | poly(p.o, [(1364, 260), (1480, 260), (1480, 318), (1366, 318)]), 4)
    k = t | dark(p, [(1482, 150), (1540, 150), (1540, 290), (1482, 290)], 80, blue=14) | rect(p.o, 1300, 320, 1700, 400)
    b = dil(dark(p, [(1150, 150), (1300, 150), (1300, 340), (1150, 340)], 90, blue=60), 4) | ell(p.o, 1256, 304, 6, 6)
    view(p, M, [(ALL, -132, 0)], k, b, rag=[(1310, 170), (1470, 170), (1474, 236), (1366, 240), (1366, 300), (1310, 296)])
    p.keep |= rect(p.o, 1300, 320, 1700, 400)
    leaves(p, [(1373, 311, 4, 4), (1381, 313, 5, 3), (1390, 316, 4, 2), (1372, 318, 7, 2), (1386, 319, 7, 1)], -20)
    for x, dx, ys in ((1477, 8, (290, 297, 304, 311, 317)), (1471, 9, (293, 300, 307, 314)), (1464, 10, (297, 303, 310, 316)), (1457, 11, (302, 308, 315)), (1449, 14, (309, 315)), (1441, 16, (316,))):
        leaves(p, [(x + y % 3 - 1, y, 4, 4) for y in ys], dx, seed=x)              # the tree grows back leftwards, a clump at a time


def v013(p):
    t = poly(p.o, [(560, 300), (644, 300), (647, 304), (660, 304), (664, 306), (669, 313), (690, 317), (693, 326), (696, 336), (700, 332), (708, 333), (712, 325), (722, 321), (728, 317), (732, 307), (742, 305), (748, 307), (753, 301), (800, 299), (800, 400), (560, 400)])
    legs = [([(654, 260), (652, 300), (649, 355)], 11, 11), ([(680, 260), (680, 354)], 17, -18), ([(724, 260), (725, 320), (727, 360)], 12, 12), ([(744, 260), (747, 320), (749, 354)], 11, -11)]
    M = dil(poly(p.o, tank(655, 746, 700, 197, 230, 244, 280)) | poly(p.o, [(646, 274), (752, 274), (754, 352), (644, 352)]), 4)
    k = t | dark(p, [(752, 150), (800, 150), (800, 330), (757, 330), (757, 245), (750, 245), (750, 225), (752, 225)], 80, 1, blue=14)
    b = dil(dark(p, [(500, 180), (645, 180), (645, 360), (500, 360)], 90, blue=60), 4) | ell(p.o, 579, 291, 6, 6)
    view(p, M, [(ALL, -122, 0)], k, b, rag=[(596, 190), (745, 190), (745, 206), (650, 244), (640, 292), (600, 296)])
    for (q, w, dx), y in zip(legs, (301, 315, 316, 303)): graft(p, [(np.interp(y, [a[1] for a in q], [a[0] for a in q]), y), q[-1]], w, dx)
    strips(p, [([(707, 343), (708, 371)], 6, -7, 0), ([(750, 356), (751, 371)], 6, -8, 0)])
    clump(p, [(697, 337, 3, 3), (704, 333, 4, 3), (711, 337, 3, 3)], (704, 338))


def v014(p):
    t = poly(p.o, [(1300, 304), (1361, 304), (1364, 308), (1378, 308), (1384, 309), (1391, 313), (1402, 317), (1405, 325), (1411, 333), (1415, 328), (1426, 328), (1428, 319), (1434, 315), (1446, 313), (1451, 303), (1455, 295), (1462, 290), (1472, 290), (1480, 282), (1540, 283), (1540, 400), (1300, 400)])
    legs = [([(1374, 262), (1372, 290), (1368, 330), (1364, 358)], 11, 12), ([(1397, 262), (1398, 300), (1397, 352)], 16, -17), ([(1444, 262), (1444, 300), (1445, 349)], 16, 17), ([(1467, 262), (1468, 300), (1470, 338)], 11, 12)]
    M = dil(poly(p.o, tank(1372, 1470, 1421, 183, 215, 238, 268)) | poly(p.o, [(1364, 262), (1478, 262), (1476, 338), (1448, 350), (1360, 356)]), 4)
    k = t | dark(p, [(1480, 150), (1540, 150), (1540, 290), (1480, 290)], 80, blue=14)
    b = dil(dark(p, [(1150, 160), (1362, 160), (1362, 360), (1150, 360)], 90, blue=60), 4) | ell(p.o, 1302, 305, 7, 7)
    view(p, M, [(ALL, -128, 0)], k, b, rag=[(1310, 175), (1470, 175), (1474, 206), (1366, 240), (1360, 300), (1310, 300)])
    for (q, w, dx), y in zip(legs, (303, 313, 312, 288)): graft(p, [(np.interp(y, [a[1] for a in q], [a[0] for a in q]), y), q[-1]], w, dx)
    strips(p, [([(1425, 332), (1426, 362)], 6, -7, 0), ([(1471, 342), (1472, 364)], 6, -8, 0)])
    leaves(p, [(1446, 310, 3, 3), (1450, 304, 3, 4), (1454, 298, 3, 4), (1460, 293, 4, 3)], 14)
    clump(p, [(1409, 334, 3, 3), (1416, 329, 4, 3), (1424, 331, 4, 3), (1430, 334, 3, 3)], (1419, 334))


def sun(p, disc, glare, dx, front):
    """a disc of sun goes, and the glare over it is brought down to the light of the sky beside it (dx away). front = trees and roofs before it"""
    H = [(ALL, dx, 0)] if not isinstance(dx, tuple) else [(ALL, dx[0], 0), ([(dx[1], -9), (2057, -9), (2057, 1160), (dx[1], 1160)], dx[2], 0)]     # (left half's dx, where the halves meet, right half's dx)
    M = poly(p.o, glare); view(p, M, H, front, None, lam=.0004)
    M = poly(p.o, disc); view(p, M, H, front, np.ones_like(M), soft=front & dil(M, 3), lam=.0004)
