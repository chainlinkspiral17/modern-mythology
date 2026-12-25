"""v5_riverfront — a slab of planks, as big as a roof, hung in the open night sky (angles 5, 8, 9 and 12). Nothing stands there in the set.
It is taken out and the sky is given back: brightness from the sky round it (dark at the top, paler to the horizon), clouds from the same picture's
own open sky, turned or mirrored and a little enlarged so that no cloud is met twice."""
from touch import *

OF = {4: '5f4781350a277e65697a9c45df6d7cdc', 7: 'b0bbcf1e819bcd2f1f9cc6d7b69842a6', 8: '51b15e4ff53531ffbda25fafde3e3cfe', 11: 'd4fbc7c71d6fc201b8d82439ea71ba1d',
      16: 'f124717aa8f500427f654297993747be'}


def noise(shape, sig, seed):
    s = max(1, int(sig / 4)); h, w = shape[0] // s + 2, shape[1] // s + 2
    n = cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, (h, w)).astype(np.float32), (0, 0), sig / s, borderType=cv2.BORDER_REFLECT)
    return cv2.resize(n / n.std(), (w * s, h * s), interpolation=cv2.INTER_CUBIC)[:shape[0], :shape[1]]


def tone(p, M, V, x0, x1):
    """the sky's slow brightness and colour inside M: the row by row tone of the open sky between x0 and x1, corrected by what the rim of M asks for
    (nothing asked for at the top edge of the picture)"""
    T = rowtone(p.o, x0, x1, V, 14); q = np.nonzero(V[:, x0:x1].mean(1) > .4)[0].max() - 12; T[q:] = T[q]; S, W = smooth(p.o, V, 16); R = np.where((W > .02)[..., None], S - T, 0); k = 8
    bl = ~(W > .15); r = cv2.resize(R, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA); m = cv2.resize(M.astype(np.uint8), (r.shape[1], r.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
    b = cv2.resize(bl.astype(np.uint8), (r.shape[1], r.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
    r = np.vstack([np.zeros_like(r[:1]), r]) + 100; m = np.vstack([np.zeros_like(m[:1]), m]); b = np.vstack([np.zeros_like(b[:1]), b])
    r = fill(r, [(m, 0, 0)], b & ~m, src=np.zeros_like(r))[1:] - 100
    return T + cv2.GaussianBlur(cv2.resize(r, (T.shape[1], T.shape[0]), interpolation=cv2.INTER_CUBIC), (0, 0), 6)


def cloud(D, V, c, at, s=1.2, sy=None, rot=0, flip=False):
    """the clouds round the point c of the open sky, enlarged s times (sy = upright), turned, mirrored, set down round the point `at`"""
    sy = s if sy is None else sy; a = np.deg2rad(rot); f = -1 if flip else 1
    A = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]) @ np.diag([f * s, sy]); t = np.array(at, float) - A @ np.array(c, float)
    A = np.hstack([A, t[:, None]]).astype(np.float32); z = (D.shape[1], D.shape[0])
    v = cv2.warpAffine(V.astype(np.float32), A, z, flags=cv2.INTER_LINEAR); return cv2.warpAffine(D, A, z, flags=cv2.INTER_CUBIC), v


def slab(p, pts, vpts, notsky, row, lay, slow=130, amp=1., seed=1, lam=.0006):
    """pts = the slab(s), vpts = open sky to learn from, notsky = things in it, lay = [(cloud piece, soft region of it), ...] later ones on top"""
    M = np.zeros(p.keep.shape, bool)
    for q in pts: M |= poly(p.o, q)
    M = dil(M, 5) & ~p.keep; V = np.zeros_like(M)
    for q in vpts: V |= poly(p.o, q)
    for q in notsky: V &= ~q
    V &= ~dil(M, 6); B = tone(p, M, V, *row); S, _ = smooth(p.o, V, slow); D = np.where(V[..., None], p.o - S, 0); Ve = ero(V, 3)
    n = noise(M.shape, 26, seed) + .6 * noise(M.shape, 9, seed + 1); X, Y = np.meshgrid(np.arange(M.shape[1], dtype=np.float32), np.arange(M.shape[0], dtype=np.float32))
    C = np.zeros_like(D); A = np.zeros(M.shape, np.float32)
    for (k, (cx, cy, rx, ry)) in lay:
        d, v = cloud(D, Ve, **k); r = np.sqrt(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2); v = np.where(v > .98, cv2.GaussianBlur((cv2.erode(v, np.ones((41, 41), np.uint8)) > .98).astype(np.float32), (0, 0), 9), 0)
        w = np.clip((1.02 - r) * min(rx, ry) / 34 + .55 * n, 0, 1) * v; w = w * w * (3 - 2 * w)
        C = C * (1 - w[..., None]) + d * w[..., None]; A = A * (1 - w) + w
    G = B + amp * C + grain(M.shape, .55, seed + 5, .8) * (.6 + .4 * (1 - A[..., None]))
    p.im = fill(p.im, [(M, 0, 0)], p.keep, None, G, tgt=G, lam=lam); p.T |= M


def v007(p):
    S = [[(-9, -9), (650, -9), (706, 0), (1088, 188), (1090, 300), (1040, 306), (948, 312), (925, 283), (850, 262), (806, 284), (762, 282), (660, 258), (678, 350), (664, 356), (616, 352), (616, 364), (576, 368), (236, 328), (240, 366), (226, 376), (200, 373), (-9, 340)]]
    V = [[(640, 0), (2047, 0), (2047, 218), (1360, 312), (1110, 320), (1095, 330), (1040, 330), (930, 370), (700, 392), (640, 392), (0, 392), (0, 340)]]
    no = [rect(p.o, 1700, 148, 1818, 400), ell(p.o, 905, 412, 40, 40), ell(p.o, 85, 402, 26, 26), ell(p.o, 275, 412, 24, 24)]
    slab(p, S, V, no, (1120, 1700), [
        (dict(c=(1480, 130), at=(180, 180), s=1.35, rot=172), (120, 180, 430, 330)),
        (dict(c=(1400, 140), at=(660, 170), s=1.45, flip=True, rot=8), (640, 160, 330, 280)),
        (dict(c=(1880, 110), at=(980, 150), s=1.25, flip=True), (1000, 170, 190, 210)),
    ])


def v008(p):
    S = [[(955, 192), (1120, 116), (1384, -2), (1384, -9), (2057, -9), (2057, 30), (2012, 32), (1981, 380), (1862, 396), (1859, 338), (1808, 342), (1799, 283), (1605, 317), (1601, 360), (1570, 378), (1528, 380), (1500, 374), (1425, 352), (1395, 358), (1240, 327), (1000, 287), (955, 270)],
         [(-9, -9), (150, -9), (247, 60), (260, 186), (250, 194), (206, 182), (201, 199), (101, 162), (76, 74), (-9, 40)], [(1180, 96), (1250, -9), (1400, -9)]]
    V = [[(0, 0), (1384, 0), (957, 192), (957, 270), (1000, 285), (1240, 325), (1395, 356), (1600, 376), (1600, 300), (1800, 280), (1812, 340), (1860, 338), (1865, 394), (1980, 380), (2012, 30), (2047, 30), (2047, 412), (1000, 392), (840, 336), (540, 318), (330, 232), (60, 160), (0, 145)]]
    no = [rect(p.o, 0, 120, 50, 300), rect(p.o, 1630, 385, 1668, 430), ell(p.o, 875, 362, 45, 45), rect(p.o, 955, 370, 1290, 430)]
    slab(p, S, V, no, (300, 930), [
        (dict(c=(700, 160), at=(1800, 170), s=1.35, rot=170), (1850, 170, 330, 330)),
        (dict(c=(700, 130), at=(1300, 190), s=1.3, flip=True, rot=-14), (1230, 180, 330, 260)),
        (dict(c=(420, 110), at=(1590, 150), s=1.35, rot=-8), (1580, 140, 210, 250)),
        (dict(c=(560, 110), at=(130, 90), s=1.1, flip=True), (130, 90, 170, 160)),
    ])


def v011(p):
    S = [[(953, 188), (1384, -2), (1384, -9), (2057, -9), (2057, 392), (1990, 392), (1983, 388), (1982, 368), (1912, 387), (1905, 396), (1866, 396), (1858, 340), (1815, 344), (1799, 284), (1605, 317), (1600, 357), (1583, 378), (1545, 382), (1523, 374), (1500, 374), (1410, 364), (1409, 350), (1385, 357), (1223, 340), (1219, 324), (1180, 330), (970, 304), (953, 297)]]
    V = [[(0, 0), (1384, 0), (955, 188), (955, 297), (1220, 338), (1600, 380), (1605, 315), (1800, 283), (1815, 342), (1860, 340), (1866, 394), (2047, 380), (2047, 425), (1450, 425), (1450, 385), (1300, 385), (950, 318), (700, 268), (400, 206), (300, 180), (60, 128), (0, 128)]]
    no = [rect(p.o, 0, 20, 90, 200), rect(p.o, 200, 98, 300, 300), rect(p.o, 1750, 392, 1790, 440), rect(p.o, 1840, 425, 2048, 460), rect(p.o, 1270, 365, 1300, 430), ell(p.o, 1465, 415, 60, 34)]
    slab(p, S, V, no, (300, 930), [
        (dict(c=(640, 130), at=(1830, 170), s=1.45, rot=176), (1850, 170, 340, 330)),
        (dict(c=(700, 120), at=(1250, 190), s=1.45, flip=True, rot=-10), (1230, 180, 340, 270)),
        (dict(c=(420, 90), at=(1590, 150), s=1.4, rot=-6), (1590, 150, 200, 260)),
    ])


def v004(p):
    S = [[(-9, -9), (62, -9), (284, 136), (290, 252), (265, 252), (237, 241), (197, 243), (125, 224), (-9, 222)],
         [(1757, 146), (1996, -9), (2057, -9), (2057, 220), (1905, 224), (1826, 242), (1790, 243), (1757, 234)]]
    V = [[(0, 0), (2047, 0), (2047, 255), (1700, 285), (1000, 235), (840, 235), (780, 325), (0, 325)]]
    slab(p, S, V, [rect(p.o, 850, 225, 1000, 400)], (320, 1720), [
        (dict(c=(1500, 170), at=(140, 120), s=1.2, rot=175), (140, 120, 260, 230)),
        (dict(c=(640, 120), at=(1910, 120), s=1.2, flip=True), (1910, 120, 260, 230)),
    ])


def v016(p):
    """a second paddlewheel stood on the bow, where the set has none (its one wheel is at the far end). The bow is built back from the storey above it"""
    im = p.o; P = lambda *q: poly(im, q); wheel = P((1106, 650), (1118, 644), (1127, 640), (1160, 632), (1176, 636), (1192, 652), (1202, 672), (1203, 698), (1192, 714), (1160, 722), (1130, 716), (1108, 704))
    line = [(1074, 654), (1186, 616)]; under = P((1040, 667), (1186, 618.5), (1230, 603), (1230, 760), (1040, 760))      # all that lies below the edge of the upper deck
    # river first: where the wheel stood out past the boat, and under the bow
    p.fill([(dil(wheel, 3) & under & ~rect(im, 1000, 600, 1105, 800), 60, 34)], bad=dil(wheel, 3))
    # the storey: wall, rail and deck edge from the one above
    src = np.array([(1092, 594), (1180, 566), (1186, 617), (1092, 647)], np.float32); dst = np.array([(1090, 648), (1181, 618), (1190, 662), (1088, 699)], np.float32)
    M = cv2.getPerspectiveTransform(src, dst); w = cv2.warpPerspective(im.astype(np.float32), M, (im.shape[1], im.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    a = P((1105, 645), (1160, 626), (1181, 619.5), (1190, 662.5), (1105, 694)); a = cv2.GaussianBlur((a & under).astype(np.float32), (0, 0), .8)
    shade = np.clip(.62 + .3 * (np.mgrid[0:im.shape[0], 0:im.shape[1]][0] - 618 + .335 * (np.mgrid[0:im.shape[0], 0:im.shape[1]][1] - 1181)) / 44, .55, .95)[..., None]
    p.put(np.clip(w * shade, 0, 255), a)
    # the hull below it, dark wet timber as on the long side
    X = np.mgrid[0:im.shape[0], 0:im.shape[1]]; Y = X[0]; X = X[1]; edge = 699 - (X - 1088) * .363; d = Y - edge
    hull = P((1063, 709), (1088, 700), (1190, 663), (1181, 688), (1158, 708), (1112, 719), (1078, 721), (1062, 717)); c = np.stack([8 + 0 * d, 13 - .25 * d, 22 - .6 * d], -1) * (1.2 - .5 * (np.abs((d % 5) - 2.5) > 1.7))[..., None] * (1 + .5 * cv2.resize(np.random.default_rng(5).normal(0, 1, (232, 60)).astype(np.float32), (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC))[..., None]
    p.put(np.clip(c, 0, 255), cv2.GaussianBlur((hull & (d > 1)).astype(np.float32), (0, 0), .8))
