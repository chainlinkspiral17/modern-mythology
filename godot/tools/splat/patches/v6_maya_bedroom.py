"""v6_maya_bedroom — Maya's bedroom. The Galactus cloth hangs on the west wall only; the one on the east wall becomes a cloth of an eclipse with the
moon's phases over mountains (one design, laid on the four corners it has in each angle). No palms: live oaks and low roofs outside the window, and
night skies, clouds, a heron, an old truck in the small photographs."""
from touch import *
OF = {0: '3afecdd4addf379b3440ca47749a84e2', 1: '1ef5396ddc532755cc2bcec3de679720', 2: '922b8cb261cde77c5f1415adb9ac3ea4', 3: '0028fb41606f28ed2a6e8d1321512de3',
      4: '8a71695b0566f81067e96f1334145deb', 5: '2f7923d28a5833f83dc171ad7db1b965', 6: '5611cf947f90532f3fc4da94d59d79af', 7: '34e80cfd11993bd23ea77df7c8416253'}

# ---- the eclipse cloth, flat ---------------------------------------------------------------------------------------------------------------------
AW, AH = 1040, 1320
INK, INK2, VIO, MAG, MAG2, BLU, BLU2, PALE = [np.array(c, np.float32) for c in ((28, 16, 20), (37, 22, 28), (52, 30, 52), (64, 32, 73), (84, 52, 100), (62, 36, 29), (82, 51, 39), (100, 80, 112))]


def noise(shape, sx, sy=None, seed=0):
    n = np.random.default_rng(seed).normal(0, 1, (shape[0] // 2 + 1, shape[1] // 2 + 1)).astype(np.float32); sy = sx if sy is None else sy
    n = cv2.GaussianBlur(n, (0, 0), sigmaX=max(.3, sx / 2), sigmaY=max(.3, sy / 2)); n = cv2.resize(n, (shape[1], shape[0]), interpolation=cv2.INTER_LINEAR); return n / n.std()


def flow(shape, cx, cy, across, along, seed):
    """noise drawn out along the rays from cx,cy"""
    r = 900; n = noise((720, r), along, across, seed)                       # rows = angle, columns = distance
    Y, X = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32); d = np.hypot(X - cx, Y - cy) / 1.7; t = (np.arctan2(Y - cy, X - cx) + np.pi) / (2 * np.pi) * 719
    return cv2.remap(n, np.clip(d, 0, r - 1), t.astype(np.float32), cv2.INTER_LINEAR)


def ink(col, a, c):
    """lay colour c (one colour, or a picture) by the mask a, in place"""
    ys, xs = np.flatnonzero(a.max(1) > 0), np.flatnonzero(a.max(0) > 0)
    if len(ys):
        k = np.s_[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]; c = np.asarray(c, np.float32); b = col[k]; b += (np.asarray(c[k] if c.ndim == 3 else c) - b) * np.clip(a[k], 0, 1)[..., None].astype(np.float32)
    return col


def disc(shape, cx, cy, r, ss=4):
    Y, X = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32); return np.clip(r - np.hypot(X - cx, Y - cy) + .5, 0, 1)


def pline(shape, pts, w, closed=False):
    a = np.zeros(shape, np.uint8); cv2.polylines(a, [np.round(np.array(pts, np.float32) * 16).astype(np.int32)], closed, 255, max(1, int(round(w))), cv2.LINE_AA, 4); return a.astype(np.float32) / 255


def pfill(shape, pts):
    a = np.zeros(shape, np.uint8); cv2.fillPoly(a, [np.round(np.array(pts, np.float32) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return a.astype(np.float32) / 255


_art = {}
def eclipse():
    """(picture, mask of the ground, mask of the things) of the cloth, unlit, AH x AW"""
    if 'e' in _art: return _art['e']
    S = (AH, AW); Y, X = np.mgrid[0:AH, 0:AW].astype(np.float32); FX, FY = 600., 1010.; CX, CY, R = 585., 520., 158.
    f1, f2, f3 = noise(S, 1.6, seed=1), noise(S, 4, seed=2), noise(S, 11, seed=3); brk = .55 * f1 + .8 * f2 + .5 * f3
    # ground: ink, brushed violet, shafts of blue out of the valley
    g = np.ones(S + (3,), np.float32) * INK2; g = ink(g, np.clip(noise(S, 60, seed=4) * .5 + .3, 0, 1), INK)
    fl = flow(S, FX, FY, 9, 90, 5); fine = flow(S, FX, FY, 2.2, 26, 6)
    g = ink(g, np.clip((fl + .55 * fine + .25 * brk - 1.05) * 3, 0, 1) * .9, VIO)
    ang = np.degrees(np.arctan2(FY - Y, X - FX)); rad = np.hypot(X - FX, Y - FY)
    for a0, w0, r0, r1, c in ((99, 3.4, 150, 1100, BLU), (117.5, 3.6, 400, 1200, BLU2), (66, 3.3, 250, 1200, BLU2), (52.5, 2.6, 330, 1200, BLU), (81, 2.2, 300, 1200, BLU), (134, 2.4, 380, 900, BLU)):
        e = (w0 * (1 + .3 * np.sign(ang - a0)) - np.abs(ang - a0)) * rad * .0175 + 2.2 * f1 * (fl > .4); m = np.clip(e + .5, 0, 1) * np.clip((rad - r0) / 60 + .4 * f3, 0, 1) * np.clip((r1 - rad) / 60, 0, 1)
        k = np.clip((1.15 - brk * .8 - .5 * fine) * 3, 0, 1); g = ink(g, m * k, c + 5 * (fine[..., None] > .6))
        g = ink(g, np.clip(1.6 - np.abs(e), 0, 1) * np.clip((rad - r0) / 60, 0, 1) * .7, INK * .8)
    # the sun behind the moon: straight and flaming rays, a pale rim
    th = np.arctan2(Y - CY, X - CX); d = np.hypot(X - CX, Y - CY); n = 12; wob = .05 * np.sin((d - R) / 15.)
    t1 = (th / (2 * np.pi) * n) % 1 - .5; t2 = ((th + wob) / (2 * np.pi) * n + .5) % 1 - .5; ray = np.zeros(S, np.float32); rim = np.zeros(S, np.float32)
    for t, L, w in ((t1, 128., .20), (t2, 92., .25)):
        h = np.clip((d - R) / L, 0, 1); e = (w * (1 - h) - np.abs(t)) * 2 * np.pi / n * d; m = np.clip(e + .5, 0, 1) * (d > R - 3) * (d < R + L)
        ray = np.maximum(ray, m); rim = np.maximum(rim, np.clip(2.1 - np.abs(e), 0, 1) * (d > R - 3) * (d < R + L + 2))
    th_ = np.zeros(S, np.float32); th_ = np.maximum(ray, rim)
    fleck = np.clip((1.45 - brk) * 3, 0, 1); shade = np.clip((((th / (2 * np.pi) * n * 2) % 1) - .5) * 14 + .5, 0, 1)
    g = ink(g, rim, INK * .75); g = ink(g, ray * fleck, MAG); g = ink(g, ray * fleck * shade * .75, MAG2)
    g = ink(g, disc(S, CX, CY, R + 9) * np.clip((1.9 - brk) * 3, 0, 1), PALE + 6); g = ink(g, disc(S, CX, CY, R + 2.5), INK * .7); g = ink(g, disc(S, CX, CY, R - 1), INK * .85)
    cres = disc(S, CX, CY, R - 4) * (1 - disc(S, CX - 15, CY - 12, R - 6)); g = ink(g, cres * np.clip((1.2 - brk) * 2.5, 0, 1) * .85, VIO + 8)
    things = np.maximum(th_, disc(S, CX, CY, R + 10))
    # star chart rings and the moon's phases
    up = np.clip((760 - Y) / 40, 0, 1)
    for r_, w, a in ((302, 1.3, .8), (312, 2.4, .8), (384, 1.3, .7)):
        m = np.clip(w - np.abs(d - r_) + .3, 0, 1) * a * np.clip((1.9 - brk) * 2, 0, 1) * up; g = ink(g, m, PALE * .82); things = np.maximum(things, m)
    tk = np.abs(((th / (2 * np.pi) * 120) % 1) - .5) * 2 * np.pi * d / 120; big = (np.floor(th / (2 * np.pi) * 120) % 10) == 0
    m = np.clip(1.3 - tk, 0, 1) * (d > 314) * (d < np.where(big, 338, 324)) * up * .75; g = ink(g, m, PALE * .8); things = np.maximum(things, m)
    for i, deg in enumerate((-78, -52, -26, 0, 26, 52, 78)):
        a = np.radians(deg - 90); px, py = CX + 384 * np.cos(a), CY + 384 * np.sin(a); r_ = 40 if deg == 0 else 33
        D = disc(S, px, py, r_); g = ink(g, disc(S, px, py, r_ + 5), INK * .8); things = np.maximum(things, disc(S, px, py, r_ + 5)); g = ink(g, D, VIO * .92)
        x = (X - px) / r_; y = np.clip((Y - py) / r_, -1, 1); k = (0., .02, .5, 1, .5, .02, 0.)[i]; k = (-.55, 0., .55, 2, .55, 0., -.55)[i]
        lit = np.clip((x * (1 if i < 3 else -1) + k * np.sqrt(1 - y * y)) * r_ + .5, 0, 1); g = ink(g, D * lit * np.clip((1.25 - .7 * f2 - .5 * f1) * 3, 0, 1), PALE)
        g = ink(g, np.clip(1.5 - np.abs(d * 0 + np.hypot(X - px, Y - py) - r_), 0, 1) * .9, PALE * .8)
    # constellations
    for pts in ([(92, 128), (150, 196), (228, 182), (262, 262), (196, 330), (96, 300), (150, 196)], [(196, 330), (150, 420), (208, 498)], [(842, 60), (900, 120), (968, 104)], [(900, 120), (880, 204)],
                [(985, 330), (930, 404), (962, 498), (900, 560), (846, 520), (930, 404)], [(962, 498), (1000, 590)]):
        m = pline(S, pts, 1) * .6; g = ink(g, m, PALE * .8); things = np.maximum(things, m)
        for q in pts:
            s = 3.2 + (q[0] * 7 + q[1]) % 3; m = np.clip(1.2 - (np.abs(X - q[0]) * np.abs(Y - q[1])) / 2.2, 0, 1) * np.clip(1 - np.hypot(X - q[0], Y - q[1]) / (3.6 * s), 0, 1); m = np.maximum(m, disc(S, q[0], q[1], s))
            g = ink(g, m, (150, 128, 168)); things = np.maximum(things, m)
    # three ranges of mountains
    def range_(g, peaks, slope, low, lit, dark, seed, gully=1.):
        nz = noise((1, AW), 26, 1, seed)[0] * 5 + noise((1, AW), 7, 1, seed + 1)[0] * 3 + noise((1, AW), 2.5, 1, seed + 2)[0] * 1.6
        xs = np.arange(AW, dtype=np.float32); H_ = np.stack([py + np.abs(xs - px) * slope * (1 + .22 * np.sin(px)) for px, py in peaks]); own = H_.argmin(0); top = np.minimum(H_.min(0), low) + nz
        m = np.clip(Y - top[None] + .5, 0, 1); col = np.ones(S + (3,), np.float32) * dark; wander = noise((AH, 1), 1, 26, seed + 3)[:, 0] * 22 + noise((AH, 1), 1, 6, seed + 4)[:, 0] * 7
        sh = np.clip((Y - top[None]) / 60, 0, 1.6); own = own[np.clip(X - wander[:, None] * sh - 14 * sh * np.sin(X / 47. + seed), 0, AW - 1).astype(int)]          # valleys wander as they come down
        px = np.array([p[0] for p in peaks], np.float32)[own]; py = np.array([p[1] for p in peaks], np.float32)[own]; dep = Y - py
        dx = X - px - wander[:, None] * np.clip(dep / 70, 0, 1.6) - 10 * np.clip(dep / 40, 0, 1)
        rib = cv2.remap(noise((1500, 1500), 6, 40, seed + 5), (X * .86 + (Y - 900) * .34).astype(np.float32), (Y * .9 + 60).astype(np.float32), cv2.INTER_LINEAR)
        rib2 = cv2.remap(noise((1500, 1500), 7, 44, seed + 6), (X * .86 - (Y - 900) * .34 + 400).astype(np.float32), (Y * .9 + 60).astype(np.float32), cv2.INTER_LINEAR)
        s = np.clip(dx / 9, -1.15, 1.05) + gully * .9 * np.where(dx > 0, rib, rib2) + .28 * brk; a = np.clip(s * 4, 0, 1)
        c = lit + (noise(S, 30, seed=seed + 7)[..., None] * 4); col = ink(col, a, 0) + c * a[..., None]; hi = np.clip((s - 2.1) * 4, 0, 1) * (dx > 0); col = col + hi[..., None] * 16
        g = over(g, col, m); g = ink(g, np.clip(2.2 - np.abs(Y - top[None]), 0, 1), INK * .7); return g, m
    g, m1 = range_(g, [(30, 880), (142, 836), (268, 796), (392, 850), (508, 790), (640, 834), (770, 776), (905, 846), (1010, 800)], .74, 960, BLU + (6, 4, 6), INK, 20, .9)
    g, m2 = range_(g, [(-10, 1010), (120, 948), (300, 1012), (452, 920), (600, 1004), (742, 946), (880, 1034), (1030, 936)], .72, 1100, MAG + 2, INK2, 40)
    haze = np.clip(1 - np.abs(Y - 1085 + 14 * f3) / 34, 0, 1) * m2 * .0; g = ink(g, haze, VIO)
    g, m3 = range_(g, [(60, 1130), (250, 1190), (400, 1118), (560, 1196), (690, 1150), (860, 1205), (985, 1128)], .5, 1230, VIO + (10, 2, 14), INK, 60)
    mt = np.maximum(m1, np.maximum(m2, m3))
    # the painter's speckle: black flecks in the colour, small stars over all
    r = np.random.default_rng(8); fl_ = np.zeros(S, np.float32); st = np.zeros(S + (3,), np.float32); sa = np.zeros(S, np.float32)
    for _ in range(2600):
        x, y, s = r.uniform(0, AW), r.uniform(0, AH), r.uniform(.8, 3.6); cv2.ellipse(fl_, (int(x), int(y)), (int(np.ceil(s)), max(1, int(s * .6))), r.uniform(0, 180), 0, 360, 1., -1)
    g = ink(g, cv2.GaussianBlur(fl_, (0, 0), .6) * .85, INK * .8)
    for _ in range(3400):
        x, y, s = r.uniform(0, AW), r.uniform(0, AH), abs(r.normal(0, 1.2)) + .4; c = [(120, 88, 150), (96, 96, 178), (150, 120, 130), (170, 150, 180), (130, 74, 96)][r.integers(5)]
        q = np.zeros((9, 9), np.float32); cv2.circle(q, (4, 4), int(s), 1., -1); q = cv2.GaussianBlur(q, (0, 0), .55); x, y = int(x), int(y)
        if 4 <= x < AW - 5 and 4 <= y < AH - 5: w = sa[y - 4:y + 5, x - 4:x + 5]; b = q > w; w[b] = q[b]; st[y - 4:y + 5, x - 4:x + 5][b] = c
    on = 1 - .75 * disc(S, CX, CY, R + 6); g = over(g, st, sa * .8 * on)
    _art['e'] = (np.clip(g, 0, 255), things, mt); return _art['e']


# the four corners of the cloth in each angle: top left, top right, bottom right, bottom left (some lie outside the picture)
CLOTH = {1: [(1522, 225), (1953, 99), (1908, 667), (1487, 607)], 2: [(105, -215), (795, -140), (802, 537), (204, 653)], 3: [(1845, -194), (2337, -63), (2248, 600), (1821, 553)],
         4: [(-306, -285), (167, 50), (200, 683), (-263, 1065)], 7: [(601, 70), (846, 74), (853, 409), (650, 468)]}
# where the morning sun lies on it in each painting
SUN = {1: [[(350, 1322), (375, 1270), (520, 1195), (520, 1322)], [(557, 1232), (557, 1172), (601, 1148), (745, 1110), (739, 1322), (589, 1322)], [(752, 1132), (777, 1076), (946, 989), (930, 1120), (890, 1182), (758, 1251)], [(783, 1301), (852, 1232), (952, 1182), (940, 1295), (902, 1322), (783, 1322)], [(984, 1020), (1040, 972), (1040, 1120), (978, 1132)]],
       2: [[(382, 1322), (413, 1301), (501, 1245), (614, 1176), (708, 1132), (710, 1322)], [(748, 1120), (809, 1076), (804, 1272), (752, 1258)], [(858, 1089), (984, 1001), (978, 1132), (858, 1208)], [(852, 1295), (965, 1208), (962, 1314), (852, 1322)], [(1003, 995), (1047, 970), (1047, 1108), (996, 1145)], [(990, 1195), (1015, 1158), (1021, 1258), (990, 1282)]],
       4: [[(463, 1322), (589, 1214), (733, 1135), (737, 1322)], [(783, 1120), (846, 1110), (852, 1195), (833, 1270), (783, 1295), (774, 1182)], [(890, 1082), (996, 1032), (996, 1170), (896, 1220)], [(877, 1322), (902, 1258), (1003, 1214), (996, 1282), (952, 1322)], [(1018, 1032), (1047, 1022), (1047, 1132), (1018, 1145)]],
       7: [[(338, 1322), (375, 1282), (438, 1276), (438, 1322)], [(466, 1322), (482, 1245), (563, 1182), (670, 1120), (674, 1232), (664, 1322)], [(712, 1120), (779, 1070), (779, 1258), (720, 1270)], [(842, 1070), (865, 1032), (971, 982), (971, 1120), (842, 1182)], [(852, 1282), (952, 1182), (934, 1232), (890, 1308), (852, 1322)], [(1003, 995), (1047, 945), (1047, 1120), (1003, 1120)]]}
FIG = [[(256, 0), (940, 0), (1000, 200), (870, 500), (790, 700), (760, 900), (225, 900), (288, 850), (300, 760), (262, 680), (240, 600), (240, 470), (256, 300)], [(40, 0), (185, 0), (180, 130), (110, 275), (58, 275)]]


# its edge as painted, and how wide a hem stays
OUT = {1: [(1522, 225), (1593, 210), (1740, 170), (1833, 140), (1927, 110), (1952, 99), (1950, 160), (1935, 293), (1920, 433), (1913, 580), (1908, 667), (1833, 657), (1740, 650), (1627, 635), (1553, 621), (1490, 605), (1500, 520), (1513, 407), (1520, 313)],
       2: [(134, -6), (148, 106), (167, 206), (182, 350), (195, 500), (201, 656), (276, 645), (395, 628), (558, 600), (682, 572), (802, 539), (798, 375), (794, 188), (797, -6)],
       3: [(1839, -6), (1838, 125), (1833, 262), (1825, 400), (1821, 553), (1874, 559), (1952, 569), (2068, 584), (2068, -6)],
       4: [(83, -8), (100, 8), (133, 32), (167, 50), (175, 125), (185, 292), (196, 467), (202, 583), (198, 683), (150, 727), (83, 779), (33, 825), (-8, 854), (-8, -8)],
       7: [(602, 72), (612, 150), (626, 220), (640, 300), (645, 380), (650, 465), (700, 452), (780, 430), (852, 405), (850, 330), (850, 200), (846, 110), (843, 75), (800, 82), (720, 82), (660, 78)]}
HEM = {1: 6, 2: 9, 3: 8, 4: 8, 7: 4}
FIT = {2: [(126, -73), (796, -127), (802, 537), (204, 653)]}                    # where the painted figure itself lies, if not on the same four corners
MOON = {1: ((1551, 451), (44, 48), 12), 2: ((279, 361), (81, 86), -12), 3: ((1911, 297), (57, 73), 0), 7: ((674, 338), (27, 36), -10)}
quad = lambda q: cv2.getPerspectiveTransform(np.array([[0, 0], [AW, 0], [AW, AH], [0, AH]], np.float32), np.array(q, np.float32))


def cloth(p, k, front, gain=1., fig=FIG, lit=1., sharp=0.):
    """the eclipse cloth over the painted one: its star ground, its moon, its hem and the sun that falls on it stay"""
    art, things, mt = eclipse(); S = p.o.shape; q = CLOTH[k]; F = quad(FIT.get(k, q)); Y, X = np.mgrid[0:AH, 0:AW].astype(np.float32); f = np.zeros((AH, AW), np.float32)
    n = noise((AH, AW), 7, seed=77) * 7 + noise((AH, AW), 2, seed=78) * 3
    for P in fig: d = cv2.distanceTransform((pfill((AH, AW), P) < .5).astype(np.uint8), cv2.DIST_L2, 5); f = np.maximum(f, np.clip((9 - d + n) / 5, 0, 1))
    # the sun on the painted cloth: its patches, and how bright the paint is there
    see = cv2.warpPerspective(((~dil(front, 3)) * 1).astype(np.uint8), np.linalg.inv(F), (AW, AH), flags=cv2.INTER_NEAREST) > 0
    r = cv2.warpPerspective(p.o, np.linalg.inv(F), (AW, AH), flags=cv2.INTER_LINEAR); s = cv2.resize(np.where(see, r[..., 2], 0), (AW // 4, AH // 4), interpolation=cv2.INTER_AREA)
    t = cv2.dilate(cv2.medianBlur(s.astype(np.uint8), 3), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))); t = cv2.GaussianBlur(cv2.erode(t, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.8); t = cv2.resize(t, (AW, AH), interpolation=cv2.INTER_CUBIC)
    h = np.zeros((AH, AW), np.float32)
    for P in SUN.get(k, []): h = np.maximum(h, pfill((AH, AW), P))
    L = cv2.GaussianBlur(h, (0, 0), 7) * (.62 + .45 * np.clip((t - 90) / 110, 0, 1)) * lit
    W_ = lambda a, q_: warp_to(np.dstack([a] * 3), q_, S, ss=1.35)[0][..., 0]; Lp = W_(L, FIT.get(k, q))[..., None]; fp = W_(f, FIT.get(k, q))
    lay, m = warp_to(art, q, S, ss=1.35); lay = lay * gain; mtp = W_(mt, q); a = np.maximum(np.maximum(fp, W_(things, q)), mtp)
    if k in MOON: c, ax, an = MOON[k]; a = a * (1 - cv2.GaussianBlur(ell(p.o, *c, *ax, an).astype(np.float32), (0, 0), .8) * (1 - mtp))
    e = cv2.distanceTransform(poly(p.o, OUT[k]).astype(np.uint8), cv2.DIST_L2, 5); a = a * np.clip((e - HEM[k] + .16 * W_(n, q)) / 2.5, 0, 1)
    if sharp: lay = np.clip(lay + sharp * (lay - cv2.GaussianBlur(lay, (0, 0), 1.)), 0, 255)
    lay = lay * (1 + Lp * np.array([.62, 1.25, 1.45], np.float32)) + Lp * np.array([20, 15, 27], np.float32); lay = np.clip(lay + grain(S, 2.2, seed=k), 0, 255)
    p.keep |= front; p.put(lay, a * m * np.clip(cv2.GaussianBlur((~front).astype(np.float32), (0, 0), .7) * 2 - 1, 0, 1))


def phases(p, q, out, front, hem=4):
    """the narrow strip beside the plant: plain indigo with the moon's phases one under the other"""
    w, h = 300, 1240; S = (h, w); Y, X = np.mgrid[0:h, 0:w].astype(np.float32); f1, f2, f3 = noise(S, 1.6, seed=31), noise(S, 5, 9, seed=32), noise(S, 30, 60, seed=33); g = np.ones(S + (3,), np.float32) * np.array((52, 31, 29), np.float32)
    g = ink(g, np.clip(f3 * .5 + .3, 0, 1) * .8, (40, 24, 27)); g = ink(g, np.clip((f2 + .4 * f1 - 1.1) * 3, 0, 1) * .7, (70, 42, 36)); g = ink(g, np.clip((-f2 - .5 * f1 - 1.5) * 3, 0, 1) * .8, INK); c = PALE * .92; e = np.minimum(X, w - 1 - X)
    for a, b, k in ((26, 1.2, .55), (33, 2.4, .7)): g = ink(g, np.clip(b - abs(e - a) + .3, 0, 1) * k * np.clip((1.7 - f1) * 2, 0, 1), c)
    g = ink(g, np.clip(1.6 - abs(X - w / 2), 0, 1) * ((Y % 16) < 8) * .6, c)
    for i, k in enumerate((-.55, 0., .55, 2., .55, 0., -.55)):
        cy = 120 + i * 166; R = 50 if i == 3 else 42; D = disc(S, w / 2, cy, R); d = np.hypot(X - w / 2, Y - cy); g = ink(g, disc(S, w / 2, cy, R + 9), (34, 20, 23)); g = ink(g, D, (58, 38, 44)); y = np.clip((Y - cy) / R, -1, 1); lit = np.clip(((X - w / 2) / R * (1 if i < 3 else -1) + k * np.sqrt(1 - y * y)) * R + .5, 0, 1)
        g = ink(g, D * lit * np.clip((1.35 - .6 * noise(S, 9, seed=40 + i) - .4 * f1) * 3, 0, 1), PALE); g = ink(g, np.clip(1.8 - abs(d - R), 0, 1) * .9, c); g = ink(g, np.clip(1.1 - abs(d - R - 9), 0, 1) * .5, c)
        for s_ in (-1, 1): x0, y0 = w / 2 + s_ * 82, cy + 83; g = ink(g, np.clip(1.3 - abs(X - x0) * abs(Y - y0) / 3., 0, 1) * np.clip(1.2 - np.hypot(X - x0, Y - y0) / 13., 0, 1), c)
    r = np.random.default_rng(12)
    for _ in range(420): x, y, s = r.uniform(0, w), r.uniform(0, h), abs(r.normal(0, .8)) + .5; x0, y0 = int(x), int(y); g[max(0, y0 - 1):y0 + 1 + int(s), max(0, x0 - 1):x0 + 1 + int(s)] = (112, 88, 120) if r.random() < .6 else (92, 92, 160)
    lay, m = warp_to(np.clip(g, 0, 255), q, p.o.shape, ss=1.3); d = cv2.distanceTransform(poly(p.o, out).astype(np.uint8), cv2.DIST_L2, 5); n = noise(p.o.shape[:2], 3, seed=34)
    lay = np.clip(lay * 1.02 + grain(p.o.shape, 2.0, seed=9), 0, 255); p.put(lay, m * np.clip((d - hem + .7 * n) / 2.2, 0, 1) * np.clip(1 - cv2.GaussianBlur(front.astype(np.float32), (0, 0), .7) * 1.2, 0, 1))


# ---- outside the window --------------------------------------------------------------------------------------------------------------------------------
HAZE = ((140, 120, 130), (143, 131, 146), (134, 152, 184), (140, 178, 218), (172, 206, 238))          # the painted trees out there: lilac shade to gold


def liveoak(w, h, seed=1, leaf=1.35, pal=HAZE, sun=(.5, -.85), trunk=True, ss=3, n=44, gold=1.):
    """a broad live oak in morning haze, built of leaf clumps with their sunny side gold: colour, alpha"""
    r = np.random.default_rng(seed); W, H = int(w * ss), int(h * ss); a = np.zeros((H, W), np.float32); sh = np.zeros((H, W), np.float32); ch = H * (.84 if trunk else 1.); C = []
    if trunk:
        cv2.line(a, (int(W * .5), H - 1), (int(W * .49), int(ch * .92)), 1., max(2, int(W * .034)))
        for k in (-1.2, -.3, .8): cv2.line(a, (int(W * .49), int(ch * .94)), (int(W * (.49 + .16 * k)), int(ch * .62)), 1., max(2, int(W * .018)))
        sh[a > 0] = .1
    lob = [(np.pi * (i + .5) / 9 + r.normal(0, .08), r.uniform(.84, 1.06)) for i in range(9)]                    # the outline: nine boughs
    top = lambda t: np.interp(t, [q[0] for q in lob], [q[1] for q in lob])
    for i in range(n):
        t = np.pi * r.uniform(-.06, 1.06); q = np.sqrt(r.uniform(.0, 1.)); R = top(np.clip(t, 0, np.pi)); C.append((W / 2 + np.cos(t) * W * .43 * q * R, ch * .74 - np.sin(t) * ch * .62 * q * R + ch * .07 * r.random(), W * r.uniform(.055, .1), ch * r.uniform(.075, .135)))
    def dab(x, y, v, s): c = (int(x), int(y)); ax = (max(1, int(s)), max(1, int(s * r.uniform(.45, .85)))); e = r.uniform(0, 180); cv2.ellipse(a, c, ax, e, 0, 360, 1., -1); cv2.ellipse(sh, c, ax, e, 0, 360, float(np.clip(v, 0, 1)), -1)
    for _ in range(int(2.2 * W * ch * .45 / (leaf * ss) ** 2)):                # the shade within
        t = np.pi * r.uniform(-.05, 1.05); q = np.sqrt(r.random()) * r.uniform(.8, 1.0); R = top(np.clip(t, 0, np.pi)); dab(W / 2 + np.cos(t) * W * .45 * q * R, ch * .76 - np.sin(t) * ch * .66 * q * R, .2 + r.normal(0, .07), leaf * ss * r.uniform(.5, 1.2))
    for x, y, rx, ry in sorted(C, key=lambda c: c[1]):
        m = int(4.2 * rx * ry / (leaf * ss) ** 2)
        for part, c_ in ((0, .55), (1, .75)):
            for _ in range(int(m * c_)):
                t = r.uniform(0, 2 * np.pi); q = np.sqrt(r.random()) * r.uniform(.6, 1.3); dx, dy = np.cos(t) * q, np.sin(t) * q
                if part: dx = dx * .8 + sun[0] * .35; dy = dy * .62 + sun[1] * .4
                f = dx * sun[0] + dy * sun[1]; v = .22 + .12 * f + r.normal(0, .07) if part == 0 else gold * (.54 + .32 * f + r.normal(0, .2)) - .22 * (y / ch - .4)
                dab(x + dx * rx, y + dy * ry, v, leaf * ss * r.uniform(.4, 1.15))
    pm = cv2.resize(cv2.GaussianBlur(np.dstack([sh * a, a]), (0, 0), ss * .3), (int(w), int(h)), interpolation=cv2.INTER_AREA); al = np.clip(pm[..., 1], 0, 1); s = np.clip(pm[..., 0] / np.maximum(al, 1e-3), 0, 1)
    col = np.dstack([np.interp(s, np.linspace(.14, .82, len(pal)), [c[i] for c in pal]) for i in range(3)]).astype(np.float32); return col, al


def oaks(p, L, clip=None, pal=HAZE, blur=.55, leaf=1.5, alpha=.96, amp=2.):
    """stand live oaks: L = [(x, y, w, h, seed[, options])]"""
    for i, q in enumerate(L):
        k = dict(pal=pal, leaf=leaf); k.update(q[5] if len(q) > 5 else {}); al = k.pop('alpha', alpha); c, a = liveoak(q[2], q[3], q[4], **k); c = c + grain(c.shape, amp, seed=q[4])
        p.place(c, a, q[0], q[1], q[2], q[3], blur=blur, clip=clip, alpha=al)


def through(p, panes, dark=134, front=None, tick=30):
    """from here on only the glass may be touched: panes = their outlines; what is darker than `dark` in them is frame, cord or blind"""
    g = np.zeros(p.o.shape[:2], bool)
    for q in panes: g |= poly(p.o, q)
    n, lab, st, _ = cv2.connectedComponentsWithStats(((lum(p.o) < dark) & dil(g, 4)).astype(np.uint8), connectivity=8); f = (st[lab][..., 4] >= tick) & (lab > 0)
    f = dil(f, 1)
    if front is not None: f |= front
    was = p.keep.copy(); p.keep = ~(g & ~f) | was; return was


def soften(p, was, box):
    """the new view meets the window's woodwork without a hard step; then all but the glass is free again"""
    m = rect(p.o, *box); t = (p.T & m); w = np.clip(cv2.GaussianBlur(t.astype(np.float32), (0, 0), .9) * 2 - .92, 0, 1)[..., None]; p.im = np.where(m[..., None], p.o * (1 - w) + p.im * w, p.im); p.keep = was


def clearsky(p, M, good, tex, deg=2, amp=1.):
    """clean morning sky in M: its own colours fitted over the good sky round about, its own texture"""
    I = p.o; v = good & ~p.keep & ~dil(M, 4); Y, X = np.nonzero(v); X = X / 1000.; Y = Y / 1000.; B = lambda x, y: np.stack([x ** i * y ** j for i in range(deg + 1) for j in range(deg + 1 - i)], -1)
    P = B(X, Y); c = I[v]; w = np.ones(len(c), bool)
    for _ in range(5): K = np.linalg.lstsq(P[w], c[w], rcond=None)[0]; e = lum(c - P @ K); w = (e > -8) & (e < 12)
    ys, xs = np.nonzero(dil(M, 2)); t = p.im.copy(); t[ys, xs] = np.clip(B(xs / 1000., ys / 1000.) @ K, 0, 255); off = np.abs(lum(p.im - t)) > 13; p.fill([(M, 0, 0)], src=tex * amp, block=~good | off, tgt=t, lam=.012)


def wires(p, L, col=(206, 182, 172), w=1.3, alpha=.6):
    for q in L: p.wire(q, col, w, alpha)


# ---- small photographs --------------------------------------------------------------------------------------------------------------------------------
DUSK = ((86, 60, 56), (90, 67, 72), (92, 72, 92), (76, 84, 126), (66, 92, 146)); PLUM = ((72, 38, 60), (76, 42, 80), (66, 48, 106), (54, 62, 134), (52, 74, 156)); NIGHT = ((66, 44, 38), (80, 57, 50), (92, 70, 64), (104, 84, 82), (112, 98, 104)); ROSE = ((82, 56, 66), (84, 58, 82), (86, 62, 104), (84, 72, 128), (74, 88, 146)); INKP = np.array((33, 24, 29), np.float32)
_snap = {}


def snap(kind, w, h, seed=0):
    """a made-up photograph in the painting's hand, w x h: oak, heron, truck, tower, road, windmill, moon, storm, wires, bridge, house, hills"""
    K = (kind, w, h, seed)
    if K in _snap: return _snap[K]
    S = (h, w); r = np.random.default_rng(seed + 11 * len(kind)); Y, X = np.mgrid[0:h, 0:w].astype(np.float32); u, v = X / w, Y / h; m = min(w, h * .8); n1, n2, n3 = noise(S, m * .012, seed=seed + 1), noise(S, m * .04, m * .02, seed=seed + 2), noise(S, m * .16, m * .05, seed=seed + 3)
    pal = {'heron': NIGHT, 'moon': NIGHT, 'storm': ROSE, 'house': NIGHT, 'hills': NIGHT, 'wires': ROSE, 'tower': ROSE, 'grove': PLUM, 'boat': ROSE, 'church': NIGHT, 'light': ROSE}.get(kind, DUSK); hz = {'oak': .72, 'heron': .56, 'truck': .70, 'tower': .80, 'road': .60, 'windmill': .80, 'moon': .84, 'storm': .80, 'wires': .90, 'bridge': .55, 'house': .72, 'hills': .66, 'grove': .60, 'boat': .62, 'rail': .60, 'church': .80, 'light': .66}[kind]
    t = np.clip(v / hz + .05 * n2 + .03 * n3, 0, 1); g = np.dstack([np.interp(t, np.linspace(0, 1, len(pal)), [c[i] for c in pal]) for i in range(3)]).astype(np.float32)
    band = np.clip((n3 + .5 * n2 - .9) * 2, 0, 1) * np.clip(1.4 - abs(v - hz * .6) * 3.2, 0, 1); g = ink(g, band * .45, np.array(pal[3], np.float32) + 14); P = lambda q: [(a * w, b * h) for a, b in q]
    def ridge(y, amp, c, sd, rough=1.):
        nonlocal g; q = noise((1, w), m * .11, 1, sd)[0] * amp * h + noise((1, w), m * .015, 1, sd + 1)[0] * amp * h * .35 * rough; g = ink(g, np.clip(Y - (y * h + q)[None] + .5, 0, 1), c)
    def stars(k, c=(150, 130, 140)):
        nonlocal g
        for _ in range(k): x, y = r.uniform(0, w), r.uniform(0, h * hz * .7); g = ink(g, disc(S, x, y, m * r.uniform(.002, .007)), c)
    far, mid, gr = (np.array(pal[2], np.float32) * .72, np.array(pal[2], np.float32) * .52, np.array((50, 35, 50) if pal is not NIGHT else (44, 32, 31), np.float32))
    L = lambda q, k, c=INKP, a=1.: ink(g, pline(S, P(q), max(1, k * m)) * a, c); F = lambda q, c=INKP: ink(g, pfill(S, P(q)), c)
    def pole(x, y0, y1, k): return [[(x, y0), (x, y1)], [(x - .16 * (y1 - y0) * h / w, y0 + .10 * (y1 - y0)), (x + .16 * (y1 - y0) * h / w, y0 + .10 * (y1 - y0))]]
    if kind == 'oak':
        g = ink(g, disc(S, .80 * w, .60 * h, .055 * m), (112, 150, 205)); ridge(.68, .012, far, seed + 4); ridge(.735, .010, gr, seed + 5); ow, oh = int(w * .92), int(min(h * .56, w * .74)); c, a = liveoak(ow, oh, seed + 3, leaf=m * .009, ss=2, gold=.6, pal=((30, 22, 27), (32, 24, 30), (38, 30, 40), (54, 48, 74), (70, 72, 112)))
        x0, y0 = int(w * .0), int(h * .775) - oh; A = np.zeros(S, np.float32); C = np.zeros(S + (3,), np.float32); A[max(0, y0):y0 + oh, x0:x0 + ow] = a[max(0, -y0):]; C[max(0, y0):y0 + oh, x0:x0 + ow] = c[max(0, -y0):]; g = over(g, C, A)
        ridge(.80, .012, INKP * 1.15, seed + 6); g = ink(g, pfill(S, P([(.30, 1), (.52, .80), (.60, .80), (.72, 1)])) * .8, (70, 58, 84))
    elif kind == 'heron':
        stars(26); mx, my = .72 * w, .17 * h; g = ink(g, disc(S, mx, my, .085 * m), (128, 122, 128)); ridge(.54, .012, far, seed + 4); ridge(.575, .006, mid, seed + 7); W_ = np.clip((v - hz) * 60, 0, 1); g = ink(g, W_, (84, 62, 58)); g = ink(g, W_ * np.clip(n2 * 1.6 - .7, 0, 1), (56, 40, 38)); g = ink(g, W_ * np.clip(1.2 - abs(X - mx - n2 * 5) / (.05 * m), 0, 1) * (n2 > -.2) * .8, (122, 112, 116))
        for i in range(30): x = r.choice([r.uniform(-.02, .24), r.uniform(.84, 1.02)]); y = r.uniform(.80, 1.02); q = r.uniform(.16, .34); b_ = r.normal(0, .03); g = L([(x, y), (x + b_ * .4, y - q * .6), (x + b_, y - q)], .010)
        g = ink(g, cv2.GaussianBlur(np.zeros(S, np.float32), (0, 0), 1) + pfill(S, P([(.36, .56), (.44, .515), (.56, .53), (.66, .60), (.70, .645), (.58, .615), (.46, .61)])), INKP)
        g = L([(.40, .55), (.345, .50), (.375, .455), (.405, .425), (.385, .385), (.35, .378)], .022); g = F([(.36, .366), (.385, .378), (.36, .39), (.20, .398)]); g = L([(.38, .372), (.46, .392)], .008); g = L([(.50, .60), (.50, .74), (.505, .84)], .012); g = L([(.55, .60), (.565, .73), (.555, .84)], .012); g = L([(.44, .845), (.62, .845)], .008, (104, 86, 84), .8)
    elif kind == 'truck':
        g = ink(g, disc(S, .24 * w, .64 * h, .07 * m), (108, 148, 204)); ridge(.665, .010, far, seed + 4); ridge(.71, .006, gr, seed + 5)
        for q in pole(.86, .22, .74, 0) + pole(.62, .42, .72, 0): g = L(q, .016)
        g = L([(.86, .27), (.62, .45), (.40, .57), (0, .63)], .006); g = L([(1, .20), (.86, .27)], .006); y0 = .86; g = ink(g, np.clip((v - .80) * 90, 0, 1), (48, 36, 46)); g = L([(0, .925), (1, .925)], .010, (92, 98, 122), .7)
        g = F([(.12, y0), (.12, y0 - .085), (.30, y0 - .095), (.36, y0 - .165), (.56, y0 - .165), (.60, y0 - .09), (.92, y0 - .09), (.92, y0)], (44, 36, 62)); g = F([(.34, y0 - .10), (.385, y0 - .15), (.45, y0 - .15), (.45, y0 - .10)], (108, 128, 172)); g = F([(.47, y0 - .10), (.47, y0 - .15), (.54, y0 - .15), (.565, y0 - .10)], (92, 104, 140)); g = L([(.12, y0 - .055), (.92, y0 - .055)], .010, (76, 72, 116)); g = L([(.12, y0 - .09), (.30, y0 - .098), (.36, y0 - .168), (.56, y0 - .168)], .008, (104, 112, 158))
        for x in (.27, .77): g = ink(g, disc(S, x * w, y0 * h, .068 * m), INKP * .8); g = ink(g, disc(S, x * w, y0 * h, .028 * m), (74, 64, 72))
        g = ink(g, disc(S, .13 * w, (y0 - .065) * h, .016 * m), (150, 190, 225))
    elif kind == 'tower':
        ridge(.76, .016, far, seed + 4); ridge(.80, .012, mid, seed + 5); cy = .34 * h; rx = .25 * w; ry = min(.11 * h, .20 * w)
        for a_, b_ in ((-.20, -.27), (.20, .27), (-.07, -.09), (.07, .09)): g = L([(.5 + a_, (cy + ry * .5) / h), (.5 + b_, .86)], .018)
        for y in (.54, .68): k = .20 + .07 * (y - .4) / .46; g = L([(.5 - k, y), (.5 + k, y)], .009)
        g = L([(.29, .54), (.74, .68)], .006); g = L([(.71, .54), (.26, .68)], .006); g = L([(.5, .4), (.5, .86)], .014)
        g = F([(.5 - .25, cy / h), (.5, (cy - ry * 1.5) / h), (.5 + .25, cy / h)]); e = np.clip((1 - np.hypot((X - .5 * w) / rx, (Y - cy) / ry)) * ry + .5, 0, 1); e = np.maximum(e, ((abs(X - .5 * w) < rx) & (abs(Y - cy - .2 * ry) < ry * .45)) * 1.); g = ink(g, e, INKP * 1.1); g = ink(g, e * np.clip((X - .56 * w) / (.06 * w), 0, 1) * np.clip((.70 * w - X) / (.03 * w), 0, 1) * .8, (74, 70, 112)); ridge(.87, .012, INKP, seed + 6)
    elif kind == 'road':
        g = ink(g, disc(S, .5 * w, .555 * h, .12 * m), (100, 150, 214)); ridge(.60, .006, far, seed + 4, .5); g = ink(g, np.clip((v - .615) * 90, 0, 1), gr); g = ink(g, np.clip((v - .615) * 90, 0, 1) * np.clip(n2 - .4, 0, 1), (66, 58, 92)); g = F([(.49, .615), (.51, .615), (1.06, 1.0), (-.06, 1.0)], (44, 34, 42))
        for y0, y1 in ((.64, .66), (.69, .725), (.77, .83), (.89, .99)): k = lambda y: (y - .615) * .03; g = F([(.5 - k(y0), y0), (.5 + k(y0), y0), (.5 + k(y1), y1), (.5 - k(y1), y1)], (112, 132, 176))
        q0 = None
        for i, z in enumerate((1., .55, .32, .19, .11)):
            for q in pole(.52 + .40 * z, .615 - .50 * z, .615 + .10 * z, 0): g = L(q, .022 * z ** .6)
            q1 = (.52 + .40 * z, .615 - .43 * z); g = g if q0 is None else L([q0, ((q0[0] + q1[0]) / 2, (q0[1] + q1[1]) / 2 + .03 * z), q1], .005); q0 = q1
        g = L([(1.02, .16), (.92, .185)], .005)
    elif kind == 'windmill':
        g = ink(g, disc(S, .80 * w, .73 * h, .06 * m), (108, 150, 206)); ridge(.775, .012, far, seed + 4); ridge(.82, .008, gr, seed + 5); cx, cy, R = .43, .27, min(.25 * w, .19 * h)
        for a_, b_ in ((-.02, -.17), (.02, .17), (0, .05)): g = L([(cx + a_, cy), (cx + b_, .90)], .014)
        for i, y in enumerate((.42, .54, .66, .78)): k = .02 + .15 * (y - cy) / (.90 - cy); k2 = .02 + .15 * (y + .12 - cy) / (.90 - cy); g = L([(cx - k, y), (cx + k, y)], .007); g = L([(cx - k, y), (cx + k2, y + .12)], .005); g = L([(cx + k, y), (cx - k2, y + .12)], .005)
        for i in range(14): a_ = i * 2 * np.pi / 14 + .1; q = [(cx + np.cos(a_ + d_) * R * f_ / w, cy + np.sin(a_ + d_) * R * f_ / h) for d_, f_ in ((-.05, .28), (.05, .28), (.15, 1), (-.09, 1))]; g = F(q, INKP if i % 3 else INKP * 1.7)
        g = ink(g, disc(S, cx * w, cy * h, R * .16), INKP); g = L([(cx, cy), (cx + R * 1.5 / w, cy + .012)], .012); g = F([(cx + R * 1.3 / w, cy - .03), (cx + R * 1.85 / w, cy - .045), (cx + R * 1.85 / w, cy + .06), (cx + R * 1.3 / w, cy + .04)]); g = F([(.66, .865), (.94, .865), (.93, .905), (.67, .905)], (62, 48, 58)); g = L([(.66, .865), (.94, .865)], .010, (112, 118, 150)); ridge(.905, .006, INKP * 1.2, seed + 6)
    elif kind == 'moon':
        stars(50); cx, cy, R = .54 * w, .36 * h, .27 * m; D = disc(S, cx, cy, R); g = ink(g, np.clip(1.5 - np.hypot(X - cx, Y - cy) / R / 1.3, 0, 1) * .35, (118, 104, 108)); g = ink(g, D, (136, 126, 136)); g = ink(g, D * np.clip(noise(S, m * .09, seed=seed + 8) * 1.4 - .2, 0, 1) * .7, (104, 86, 92)); g = ink(g, D * np.clip((np.hypot(X - cx + R * .5, Y - cy + R * .35) - R * 1.02) / (R * .25), 0, 1) * .75, (78, 58, 58))
        for y, k in ((.45, .035), (.56, .05), (.25, .02)): g = ink(g, np.clip((1 - abs(v - y - .012 * n3) / k) * 1.6 + n2 * .5 - .3, 0, 1) * .8, np.array(pal[1], np.float32) * .88)
        ridge(.80, .02, mid * .9, seed + 4, 2.); ridge(.88, .016, INKP * .9, seed + 5, 2.)
    elif kind == 'storm':
        blob = np.zeros(S, np.float32); lit = np.zeros(S, np.float32)
        for i in range(110):                                                    # a thunderhead: wide head, narrow waist, dark flat foot
            q = i / 110.; x = .5 + r.normal(0, .5) * (.38 - .22 * np.sin(np.pi * min(1, q * 1.15)) + .14 * (q > .75)); y = .15 + .52 * q; rr = m * r.uniform(.035, .085); d_ = np.clip(rr - np.hypot(X - x * w, (Y - y * h) * 1.15) + 1.6 * n1 + .5, 0, 1); blob = np.maximum(blob, d_)
            sh_ = np.clip(.62 - .25 * q + (-(X - x * w) * .55 - (Y - y * h) * .75) / rr * .45, 0, 1); lit = lit * (1 - d_) + sh_ * d_
        e = np.clip((lit + .06 * n1 - .30) * 2.2, 0, 1); g = over(g, np.array((86, 62, 90), np.float32) * (1 - e[..., None]) + np.array((112, 100, 150), np.float32) * e[..., None], blob * .92); g = ink(g, blob * np.clip((v - .56) * 9, 0, 1) * .8, (66, 46, 62))
        g = L([(.50, .68), (.47, .72), (.52, .745), (.49, .80)], .008, (190, 180, 200)); ridge(.79, .008, gr * .9, seed + 4); ridge(.86, .010, INKP, seed + 5); g = L([(.18, .80), (.18, .87)], .02); g = F([(.10, .80), (.18, .765), (.26, .80), (.26, .85), (.10, .85)])
    elif kind == 'wires':
        g = ink(g, disc(S, .30 * w, .70 * h, .09 * m), (112, 146, 204)); ridge(.86, .02, mid, seed + 4, 2.); ridge(.92, .012, INKP, seed + 5)
        for i, y in enumerate((.26, .36, .47)):
            f = lambda x: y + .06 * np.sin(np.pi * x) + (.02 * i - .02) * x; g = L([(x, f(x)) for x in np.linspace(-.05, 1.05, 12)], .009)
            for _ in range(4 - i): x = r.uniform(.08, .92); yy = f(x); s_ = .036; g = F([(x - s_ * .5, yy), (x - s_ * .8, yy - s_ * .9 * w / h), (x - s_ * .2, yy - s_ * 2.0 * w / h), (x + s_ * .5, yy - s_ * 2.1 * w / h), (x + s_ * .7, yy - s_ * .8 * w / h), (x + s_ * 1.6, yy + s_ * .9 * w / h), (x + s_ * .5, yy + .002)])
    elif kind == 'bridge':
        g = ink(g, disc(S, .66 * w, .47 * h, .07 * m), (108, 148, 206)); ridge(.525, .014, mid, seed + 4, 1.6); W_ = np.clip((v - hz) * 60, 0, 1); g = ink(g, W_, (82, 64, 82)); g = ink(g, W_ * np.clip(n2 * 1.4 - .3, 0, 1), (50, 36, 50)); g = ink(g, W_ * np.clip(1.2 - abs(X - .66 * w - n2 * 5) / (.05 * m), 0, 1) * (n2 > -.2), (100, 122, 172)); T, B = .36, .50
        g = L([(-.05, B), (1.05, B)], .028); g = L([(.12, B), (.24, T), (.76, T), (.88, B)], .016)
        for i in range(5): x = .24 + .13 * i; g = L([(x, T), (x, B)], .010); g = g if i > 3 else L([(x, T) if i < 2 else (x, B), (x + .13, B) if i < 2 else (x + .13, T)], .008)
        for x in (.20, .80): g = L([(x, B), (x, .60)], .035)
        for i in range(16): x = r.uniform(-.02, .30); g = L([(x, 1.02), (x + r.normal(0, .03), r.uniform(.74, .86))], .010)
    elif kind == 'house':
        stars(40); ridge(.70, .010, mid, seed + 4); ridge(.75, .006, gr * .85, seed + 5); g = F([(.26, .77), (.26, .60), (.70, .60), (.70, .77)], (40, 29, 30)); g = F([(.20, .61), (.34, .49), (.62, .49), (.76, .61)], INKP * .85)
        for x in (.34, .56): g = F([(x, .65), (x + .07, .65), (x + .07, .71), (x, .71)], (112, 178, 226))
        g = F([(.46, .77), (.46, .655), (.52, .655), (.52, .77)], (58, 62, 82)); g = F([(.40, 1), (.47, .77), (.52, .77), (.66, 1)], (62, 50, 56)); c, a = liveoak(int(w * .5), int(h * .32), seed + 5, leaf=m * .009, ss=2, gold=.35, pal=((26, 19, 20), (30, 22, 23), (36, 27, 28), (44, 34, 36), (56, 44, 46))); A = np.zeros(S, np.float32); C = np.zeros(S + (3,), np.float32); x0, y0 = w - int(w * .5), int(h * .47); A[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a; C[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = c; g = over(g, C, A)
    elif kind == 'grove':                                                       # a record sleeve: live oaks and roofs before a plum and orange evening
        ridge(.62, .012, (46, 34, 66), seed + 4); dk = ((22, 15, 22), (25, 18, 27), (30, 20, 34), (44, 24, 52), (58, 30, 74))
        for x, y, q, sd in ((-.16, .40, .62, 1), (.60, .34, .70, 2), (.24, .50, .44, 3)):
            ow, oh = int(q * w), int(q * w * .62); c, a = liveoak(ow, oh, seed + sd, leaf=m * .011, ss=2, gold=.75, pal=dk); x0, y0 = int(x * w), int(y * h); A = np.zeros(S, np.float32); C = np.zeros(S + (3,), np.float32); xa, xb = max(0, x0), min(w, x0 + ow); yb = min(h, y0 + oh); A[y0:yb, xa:xb] = a[:yb - y0, xa - x0:xb - x0]; C[y0:yb, xa:xb] = c[:yb - y0, xa - x0:xb - x0]; g = over(g, C, A)
        ridge(.74, .02, (22, 15, 22), seed + 6); g = F([(.30, .78), (.30, .69), (.40, .62), (.50, .69), (.50, .78)], (24, 17, 25)); g = F([(.35, .70), (.39, .70), (.39, .745), (.35, .745)], (70, 130, 200)); g = ink(g, np.clip((v - .80) * 8, 0, 1) * np.clip((n2 + .6 * n1 - 1.) * 3, 0, 1), (70, 34, 92))
    elif kind == 'boat':
        g = ink(g, disc(S, .26 * w, .58 * h, .08 * m), (108, 144, 204)); ridge(.60, .006, far, seed + 4); W_ = np.clip((v - hz) * 60, 0, 1); g = ink(g, W_, (92, 66, 92)); g = ink(g, W_ * np.clip(n2 * 1.4 - .4, 0, 1), (60, 42, 62)); g = ink(g, W_ * np.clip(1.2 - abs(X - .26 * w - n2 * 5) / (.05 * m), 0, 1) * (n2 > -.2), (104, 122, 176))
        g = F([(.36, .72), (.84, .72), (.76, .785), (.42, .785)]); g = L([(.60, .20), (.60, .72)], .014); g = F([(.585, .22), (.585, .68), (.34, .68)], (106, 96, 140)); g = F([(.62, .27), (.62, .68), (.80, .68)], (84, 70, 106)); g = ink(g, pfill(S, P([(.42, .80), (.78, .80), (.66, .92), (.52, .90)])) * np.clip(n2 + .6, 0, 1), (48, 34, 48))
    elif kind == 'rail':
        ridge(.585, .012, mid, seed + 4, 1.8); g = ink(g, np.clip((v - .60) * 90, 0, 1), gr); g = F([(.485, .60), (.515, .60), (.98, 1.), (.02, 1.)], (58, 46, 60))
        for z in (.03, .06, .10, .15, .21, .28, .36): y = .60 + z * 1.05; g = L([(.5 - .47 * z / .4 - .05 * z, y), (.5 + .47 * z / .4 + .05 * z, y)], .010 + .05 * z, INKP * 1.1)
        for e_ in (-1, 1): g = L([(.5 + e_ * .008, .60), (.5 + e_ * .36, 1.02)], .014, (118, 126, 168))
        g = L([(.80, .30), (.80, .80)], .024); g = L([(.68, .30), (.92, .42)], .034, (104, 92, 110)); g = L([(.92, .30), (.68, .42)], .034, (104, 92, 110)); g = ink(g, disc(S, .74 * w, .50 * h, .034 * m), (72, 60, 190)); g = ink(g, disc(S, .86 * w, .50 * h, .034 * m), (44, 34, 84)); g = L([(.74, .50), (.86, .50)], .014)
    elif kind == 'light':
        ridge(.655, .004, (92, 66, 92), seed + 4, .3); g = ink(g, np.clip((v - hz) * 60, 0, 1) * np.clip(n2 * 1.4 - .3, 0, 1), (60, 42, 62)); g = ink(g, pfill(S, P([(.56, .235), (1.1, .10), (1.1, .34)])) * .4, (140, 150, 186)); g = F([(.42, .30), (.58, .30), (.64, .84), (.36, .84)], (96, 84, 116)); g = F([(.405, .44), (.595, .44), (.606, .56), (.394, .56)], (50, 38, 62)); g = F([(.385, .68), (.615, .68), (.63, .78), (.37, .78)], (50, 38, 62))
        g = F([(.38, .305), (.62, .305), (.62, .285), (.38, .285)]); g = F([(.44, .285), (.56, .285), (.56, .20), (.44, .20)], (126, 176, 214)); g = F([(.41, .205), (.59, .205), (.50, .14)]); ridge(.83, .012, INKP, seed + 5)
    elif kind == 'church':
        stars(40); ridge(.78, .010, mid, seed + 4); g = F([(.30, .84), (.30, .60), (.50, .48), (.70, .60), (.70, .84)], (62, 46, 48)); g = F([(.42, .56), (.42, .36), (.50, .16), (.58, .36), (.58, .56)], (54, 40, 42)); g = F([(.46, .84), (.46, .72), (.50, .69), (.54, .72), (.54, .84)], (96, 156, 210)); g = L([(.50, .10), (.50, .18)], .012); g = L([(.47, .125), (.53, .125)], .010); ridge(.84, .008, INKP, seed + 5)
    elif kind == 'hills':
        stars(44); mw = np.clip(1.3 - abs((u - .15) * h * .55 - (hz * .9 - v) * h * .75 + n3 * m * .05) / (.10 * m), 0, 1); g = ink(g, mw * np.clip(.7 + .5 * n1, 0, 1) * .7, (126, 100, 116)); ridge(.60, .035, far, seed + 4); ridge(.70, .03, mid, seed + 7); ridge(.82, .02, INKP, seed + 9); g = L([(.30, 1.), (.46, .90), (.40, .83), (.55, .76), (.50, .72)], .016, (108, 92, 96))
    fl = np.clip((n1 - 2.0) * 2, 0, 1); g = ink(g, fl * .35, (110, 96, 120)); g = ink(g, np.clip((-n1 - 1.9) * 2, 0, 1) * .5, INKP); g = np.clip(g, 0, 255); _snap[K] = g; return g


def photo(p, kind, quad_, seed=0, front=None, match=.8, sharp=.5, soft=0):
    """lay another small picture over the picture part of a photo on the wall: its white border, tape and caption stay, and the light of the old one"""
    q = np.array(quad_, np.float32); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 14, 0); x1, y1 = np.ceil(q.max(0)).astype(int) + 14; o = p.o[y0:y1, x0:x1]; z = np.s_[y0:y1, x0:x1]; q = q - (x0, y0)      # only that corner of the painting
    w = np.hypot(*(q[1] - q[0])); h = np.hypot(*(q[3] - q[0])); k = max(1., 170 / w); art = snap(kind, int(w * k), int(h * k), seed); lay, m = warp_to(art, q, o.shape, ss=1.2)
    e = cv2.GaussianBlur(m, (0, 0), .6); f = m > .6; Lo, La = lum(o)[f], lum(lay)[f]; a0, a1 = np.percentile(La, (12, 90)); o0, o1 = np.percentile(Lo, (12, 90)); s = np.clip((o1 - o0) / max(a1 - a0, 4), .5, 1.6); s = 1 + match * (s - 1); c = lum(lay); t = (c - a0) * s + a0 + match * (o0 - a0)
    lay = lay * (np.clip(t, 4, 255) / np.maximum(c, 4))[..., None]; lay = lay + sharp * (lay - cv2.GaussianBlur(lay, (0, 0), 1.)); lay = np.clip(lay + grain(o.shape, 1.6, seed=seed + 40), 0, 255); keep = p.keep[z]
    if soft: e = e * np.clip(1 - 1.15 * cv2.GaussianBlur(front.astype(np.float32), (0, 0), soft)[z], 0, 1)
    elif front is not None: keep = keep | front[z]
    e = np.minimum(e * 1.02, 1) * (e > .04) * ~keep; p.im[z] = over(p.im[z], lay, e); p.T[z] |= e > 0


def v000(p):
    I = p.o
    was = through(p, [[(1060, 202), (1107, 200), (1107, 314), (1060, 315)], [(1059, 325), (1107, 325), (1107, 450), (1059, 450)], [(1124, 198), (1136, 197), (1136, 313), (1124, 313)], [(1123, 325), (1135, 325), (1134, 450), (1123, 450)],
        [(1143, 197), (1155, 196), (1155, 313), (1142, 313)], [(1142, 325), (1153, 325), (1151, 448), (1139, 449)], [(1164, 195), (1307, 186), (1303, 312), (1164, 312)], [(1160, 325), (1300, 324), (1291, 460), (1158, 452)],
        [(1333, 184), (1446, 176), (1436, 309), (1331, 310)], [(1325, 324), (1434, 323), (1422, 467), (1310, 461)]], dark=126)
    roof = poly(I, [(1250, 350), (1300, 326), (1335, 310), (1335, 306), (1352, 291), (1395, 290), (1446, 286), (1446, 470), (1250, 470)])
    M = rect(I, 1056, 250, 1160, 318) | rect(I, 1156, 246, 1309, 326) | rect(I, 1238, 202, 1286, 260) | rect(I, 1364, 206, 1410, 260) | rect(I, 1330, 250, 1396, 313); good = rect(I, 1050, 170, 1450, 300) & ~roof
    clearsky(p, M & ~roof, good, grain(I.shape, 1.3, 5, 1.1) * np.ones(3, np.float32))
    trunk = poly(I, [(1375, 286), (1392, 286), (1389, 324), (1386, 350), (1378, 462), (1361, 462), (1367, 400), (1371, 350)]) & roof
    p.fill([(trunk & rect(I, 1340, 280, 1400, 354), -17, 0)]); p.fill([(trunk & rect(I, 1340, 354, 1400, 470), 0, 0)], src=grain(I.shape, 3, 6, 1.) * np.ones(3, np.float32))
    wires(p, [[(1232, 220), (1262, 213), (1307, 199)], [(1236, 233), (1262, 227), (1307, 211)], [(1366, 232), (1410, 224), (1430, 219)]])
    oaks(p, [(1130, 250, 122, 96, 4), (1226, 278, 92, 76, 7), (1030, 256, 92, 86, 2), (1322, 280, 52, 44, 6)], clip=(~roof).astype(np.float32) * (np.arange(1152)[:, None] < 319), leaf=1.25, alpha=.86)
    soften(p, was, (1040, 160, 1450, 480))


def window1(p):
    I = p.o; cord = line(I, [(661, 250), (664, 330), (666, 400)], 6); knob = rect(I, 591, 379, 606, 390) | rect(I, 733, 384, 749, 392)
    was = through(p, [[(561, 250), (619, 255), (622, 383), (563, 382)], [(652, 264), (815, 279), (815, 390), (653, 386)], [(827, 281), (886, 284), (886, 392), (828, 391)]], dark=0, front=cord | (dil(lum(I) < 138, 1) & knob))
    M = rect(I, 556, 290, 626, 392) | rect(I, 650, 348, 702, 395) | rect(I, 711, 320, 768, 395) | rect(I, 768, 366, 818, 395) | rect(I, 760, 336, 804, 358) | rect(I, 826, 328, 890, 395); good = rect(I, 556, 250, 890, 368) & ~line(I, [(706, 260), (706, 395)], 12) & ~rect(I, 690, 285, 726, 322)
    clearsky(p, M, good, grain(I.shape, 1.6, 5, 1.) * np.ones(3, np.float32)); pal = ((118, 106, 118), (126, 116, 130), (128, 134, 158), (130, 152, 188), (160, 180, 212)); pole = ~line(I, [(706, 260), (706, 400)], 9)
    oaks(p, [(640, 362, 74, 44, 11, {'alpha': .7}), (770, 360, 86, 50, 12, {'alpha': .75}), (536, 318, 108, 92, 9), (704, 328, 104, 82, 10), (816, 342, 90, 70, 13)], clip=pole.astype(np.float32), pal=pal, leaf=1.25, alpha=.95)
    soften(p, was, (540, 240, 900, 400)); p.fill([(rect(I, 580, 398, 590, 434), -9, 0)])


def window3(p):
    I = p.o; knob = rect(I, 443, 199, 461, 208) | rect(I, 584, 203, 604, 211) | rect(I, 641, 203, 659, 212) | rect(I, 735, 205, 756, 215) | rect(I, 865, 211, 881, 218)
    was = through(p, [[(399, 53), (494, 61), (495, 206), (400, 204)], [(555, 65), (619, 70), (620, 208), (556, 206)], [(630, 72), (831, 88), (833, 213), (630, 209)], [(845, 91), (901, 94), (903, 216), (845, 214)]], dark=0, front=dil(lum(I) < 125, 1) & knob)
    M = rect(I, 396, 80, 498, 210) | rect(I, 553, 150, 624, 212) | rect(I, 698, 124, 764, 214) | rect(I, 764, 176, 836, 218) | rect(I, 796, 150, 836, 218) | rect(I, 842, 122, 906, 220)
    good = rect(I, 396, 50, 906, 168) & ~rect(I, 650, 90, 708, 212); clearsky(p, M, good, grain(I.shape, 1.6, 5, 1.) * np.ones(3, np.float32), deg=2)
    pal = ((98, 90, 100), (106, 102, 118), (112, 124, 150), (118, 142, 180), (150, 176, 212)); far = {'alpha': .62}
    wires(p, [[(756, 158), (836, 163)], [(756, 161), (836, 167)]], col=(196, 176, 176), alpha=.5)
    oaks(p, [(470, 172, 70, 48, 22, far), (536, 160, 104, 66, 23), (690, 176, 90, 46, 24, far), (380, 108, 122, 128, 21), (700, 138, 122, 96, 25), (806, 152, 110, 82, 26)], pal=pal, leaf=1.6, alpha=.95)
    soften(p, was, (390, 45, 912, 222))


def v001(p):
    lamp = poly(p.o, [(1697, 545), (1712, 542), (1735, 543), (1758, 552), (1757, 561), (1738, 588), (1728, 591), (1721, 595), (1711, 589), (1705, 584), (1701, 575), (1698, 556)]) | line(p.o, [(1709, 585), (1701, 612), (1698, 640), (1694, 690)], 7)
    cloth(p, 1, lamp | poly(p.o, [(1865, 700), (1879, 600), (1886, 581), (1896, 578), (2048, 581), (2048, 700)]), gain=.95)
    window1(p); I = p.o; hand = poly(I, [(948, 300), (956, 309), (961, 312), (964, 320), (966.5, 322), (966, 331), (961, 337), (960, 347), (948, 347)])
    photo(p, 'oak', [(1455.7, 373.5), (1487, 371.2), (1483, 432.5), (1452.5, 433)]); photo(p, 'heron', [(1450, 449.2), (1486, 447.5), (1480, 512), (1446.2, 510.2)]); photo(p, 'truck', [(1970.3, 204.3), (2051, 188), (2040, 306.5), (1958, 317.7)])
    photo(p, 'tower', [(1948, 373.3), (1996.7, 369.3), (1987.3, 456), (1940.3, 457.3)]); photo(p, 'road', [(960.3, 277.2), (1003.7, 280), (1005, 336.7), (960, 334.7)], front=hand); photo(p, 'wires', [(1223, 295.8), (1247.4, 291), (1245, 382), (1221, 384.7)])
    photo(p, 'rail', [(478.5, 444), (508.2, 444.2), (508.2, 485.4), (479.4, 485.4)], front=dil((I[..., 1] - I[..., 0] > 8) & (lum(I) > 55), 1) & rect(I, 470, 430, 500, 480)); photo(p, 'grove', [(250, 722), (306.5, 732), (305.5, 830), (250.7, 814.5)])


def v002(p):
    cloth(p, 2, np.zeros(p.o.shape[:2], bool)); I = p.o
    photo(p, 'oak', [(30, 262), (110, 262), (119, 368.5), (47, 372)]); photo(p, 'hills', [(-52, 352.5), (32.7, 352.7), (40.8, 408.5), (-48, 412)], front=ell(I, 43, 453, 34, 29)); photo(p, 'heron', [(89, 396), (131, 396), (134.2, 447), (91.5, 450)])
    photo(p, 'truck', [(826.5, 141.5), (878.8, 142.3), (880, 243), (830.4, 244.2)]); photo(p, 'tower', [(811.5, 280), (849.6, 277.7), (851.2, 352), (814.6, 353.8)])
    photo(p, 'road', [(1113.8, 230.8), (1220.8, 230), (1216.5, 362.3), (1110.4, 373)], front=poly(I, [(1097, 363), (1130, 361), (1130, 428), (1095, 432)]))
    photo(p, 'windmill', [(1450.4, 197.7), (1514, 198.5), (1503.5, 338), (1442, 332)]); photo(p, 'storm', [(1358, 294), (1381, 294), (1379, 347), (1357, 346)], front=poly(I, [(1300, 280), (1358, 280), (1358, 370), (1300, 370)]) | poly(I, [(1385, 240), (1380, 356), (1420, 356), (1420, 240)])); photo(p, 'moon', [(1326, 295), (1355.4, 296), (1354, 363), (1322.7, 359)])


def v003(p):
    lamp = poly(p.o, [(1914, 465), (1920, 460), (1942, 449), (1965, 449), (1986, 456), (2002, 470), (2002, 474), (1985, 489), (1955, 509), (1924, 526), (1918, 522), (1911, 505), (1910, 488)]) | poly(p.o, [(1907, 423), (1916, 422), (1923, 431), (1936, 430), (1943, 431), (1949, 449), (1935, 459), (1918, 464), (1904, 447), (1911, 440)])
    lamp |= line(p.o, [(1916, 461), (1893, 464), (1852, 508), (1824, 536)], 8) | ell(p.o, 1852, 512, 9, 13) | line(p.o, [(1852, 515), (1849, 620)], 9)
    cloth(p, 3, lamp | poly(p.o, [(1945, 620), (1951, 534), (1957, 527), (2048, 540), (2048, 620)]), gain=.95)
    window3(p); I = p.o; green = lambda *b: dil(I[..., 1] - I[..., 0] > 1, 1) & rect(I, *b)
    photo(p, 'oak', [(1743.3, 170), (1798, 165.4), (1795, 258.8), (1743.3, 262)]); photo(p, 'heron', [(1728.3, 281.7), (1797.5, 279.2), (1795.8, 386.7), (1727.5, 381.7)]); photo(p, 'wires', [(1350.8, 103), (1378, 96), (1378, 206.7), (1350, 211.7)])
    photo(p, 'church', [(1280.4, 311.7), (1321, 312.5), (1320, 391), (1281, 388)]); photo(p, 'rail', [(172.3, 276), (236.3, 276), (237.5, 376), (176.5, 378)]); photo(p, 'storm', [(186, 392), (251, 389.5), (253.2, 459), (188.5, 463)])
    photo(p, 'road', [(1041.4, -14), (1100.4, -14), (1100.4, 66), (1041.4, 66)], front=green(1030, 40, 1050, 70)); photo(p, 'grove', [(117, 700), (193, 715.7), (178.6, 858), (116, 837)])


def v004(p):
    cloth(p, 4, np.zeros(p.o.shape[:2], bool), gain=1.03); I = p.o; plant = dil((I[..., 1] - I[..., 0] > 2) | ((I[..., 2] - I[..., 0] > 26) & (lum(I) > 60)), 1) & ~rect(I, 564, 455, 612, 505)
    photo(p, 'truck', [(196.3, 295.6), (220, 301.3), (224.4, 381.9), (203, 380)]); photo(p, 'tower', [(202.5, 420.6), (219.4, 421.3), (225.6, 492.5), (206.3, 495.6)]); gold = dil(I[..., 2] - I[..., 0] > 30, 1)
    photo(p, 'road', [(322.5, 398), (349, 397), (351.3, 498), (329.5, 502)], front=gold & rect(I, 300, 380, 330, 510)); photo(p, 'hills', [(331.3, 316), (341, 315), (343.8, 369), (333.8, 367)], front=gold & rect(I, 320, 300, 334, 380))
    photo(p, 'moon', [(425, 410), (467, 409.5), (470, 469), (430, 469.5)]); photo(p, 'storm', [(468, 409.5), (494.5, 409.5), (498, 452.5), (471, 453)], front=poly(I, [(491, 376), (497.5, 455), (560, 455), (560, 376)]) | poly(I, [(420, 400), (467.5, 400), (472, 480), (420, 480)]) | rect(I, 460, 452, 520, 480))
    photo(p, 'wires', [(378.7, 440.3), (418.7, 440), (424, 533.4), (384.4, 535.7)]); photo(p, 'windmill', [(553, 337), (614.5, 339.4), (617.6, 432.7), (560, 434)]); photo(p, 'house', [(544.3, 467.2), (603.4, 469.4), (598, 554), (544.3, 554)], front=plant & rect(I, 520, 455, 610, 570))
    photo(p, 'boat', [(1361.3, 345.6), (1398, 342.5), (1392, 464), (1357.5, 462.5)]); photo(p, 'light', [(1363.8, 486.3), (1390.6, 486.3), (1384.4, 567.5), (1360, 563.8)]); photo(p, 'bridge', [(1281.5, 442), (1304.5, 442), (1300, 499.5), (1281, 499.5)], front=poly(I, [(1299.5, 474.5), (1322, 474.5), (1322, 530), (1297, 530)]))
    photo(p, 'grove', [(-58, 988), (93, 968), (83, 1165), (-66, 1190)])
    # the burning desk lamp on the coat hooks: wall
    lamp = poly(I, [(1436, 538), (1446, 538), (1451, 552), (1454, 580), (1460, 612), (1468, 638), (1466, 650), (1446, 672), (1426, 672), (1414, 652), (1396, 634), (1403, 602), (1400, 590), (1402, 566), (1412, 550), (1428, 550)]); scarf = poly(I, [(1486, 528), (1476, 575), (1467, 612), (1461, 645), (1453, 690), (1520, 690), (1520, 528)])
    p.fill([(lamp & ~scarf, 0, 0)], src=tile(I, 1346, 604, 1396, 688, 7), block=dil(scarf, 1))


def noghost(p):
    """angle 6: the hollow white box in the middle of the floor goes: crate, looking glass and boards behind it are carried on"""
    I = p.o; box = poly(I, [(1416, 902), (1424, 884), (1440, 876), (1482, 859), (1500, 859), (1600, 882), (1616, 892), (1625, 910), (1627, 1045), (1614, 1068), (1582, 1082), (1560, 1078), (1424, 1036), (1414, 1000)])
    floor = poly(I, [(1413, 950), (1502, 907), (1626, 945), (1636, 960), (1636, 1050), (1618, 1078), (1588, 1096), (1540, 1104), (1440, 1078), (1408, 1050), (1408, 1000)]); crate = poly(I, [(1410, 840), (1503, 840), (1503, 907), (1410, 951)]); rail = poly(I, [(1500, 893), (1630, 934), (1630, 947), (1500, 906)])
    glass = poly(I, [(1503, 840), (1630, 840), (1630, 935), (1503, 894)]); d = box & ~crate & ~rail & ~glass | floor
    box = dil(box, 3); pink = poly(I, [(1503, 830), (1574, 830), (1590, 930), (1503, 900)]); every = crate | rail | glass; left = box | floor
    def carry(parts, lam):                                                       # parts = (mask, dx, dy); the rim takes nothing from what of the box is still there
        nonlocal left
        T = p.im.copy(); M = np.zeros_like(left)
        for m, dx, dy in parts: T[m] = shifted(p.im, dx, dy)[0][m]; M |= m
        p.fill(parts, block=left & ~M, tgt=T, lam=lam); left = left & ~M
    g = floor & ~every | box & ~every
    carry([(box & crate, 0, -62)], .004); carry([(box & glass & pink, 14, -56), (box & glass & ~pink, 56, 12)], .004); carry([(box & rail & rect(I, 0, 0, 1574, 1152), 116, 37), (box & rail & rect(I, 1574, 0, 2048, 1152), 58, 18)], .006)
    # the boards: the sunny ones on the left carried on in two steps, then over into the paler ones on the right
    X = np.arange(2048)[None, :, None].astype(np.float32); Y = np.arange(1152)[:, None, None].astype(np.float32); ramp = lambda x0, k, w: np.clip((X - x0 - k * (Y - 1000)) / w, 0, 1); low = np.clip((Y - 940 - .32 * (X - 1500)) / 12, 0, 1); T = shifted(I, -164, -4)[0] * low + shifted(I, -188, 4)[0] * (1 - low)
    sh = np.clip((150 - lum(cv2.GaussianBlur(T, (0, 0), 3))[..., None]) / 60, 0, 1); T = T * (1 + np.clip((X - 1470) / 130, 0, 1) * sh * np.array([.55, .30, .16], np.float32))      # the shade is paler over there
    for dx, dy, q in ((78, -24, ramp(1562, -.12, 14)), (39, -12, ramp(1600, -.05, 5))): T = T * (1 - q) + (shifted(I, dx, dy)[0] * low + shifted(I, dx + 16, int(.32 * (dx + 16)))[0] * (1 - low)) * q
    p.fill([(g, 0, 0)], src=T, tgt=T, lam=.0008, block=dil(every, 1)); m = g & (lum(p.im) > 196); p.im[m] *= (196 + .35 * (lum(p.im)[m] - 196))[:, None] / lum(p.im)[m][:, None]
    L = lum(p.im)[..., None]; v = lum(I) > 150; near = rect(I, 1636, 960, 1700, 1080) & v | rect(I, 1300, 960, 1412, 1130) & v; sun = I[near].mean(0) / lum(I[near]).mean(); w = np.clip((L - 120) / 50, 0, 1) * g[..., None] * .75; p.im = p.im * (1 - w) + np.clip(L * sun, 0, 255) * w      # sunlight of one colour
    p.wire([(1500, 905.5), (1630, 947)], (30, 24, 36), 3, .85, blur=.6); p.wire([(1415, 950), (1503, 906.5)], (26, 20, 26), 4, .85, blur=.7)


def v005(p):
    I = p.o; leaf = dil((I[..., 1] - I[..., 0] > 22) & (lum(I) < 205), 1) & rect(I, 1900, 556, 2048, 640); knob = dil(lum(I) < 150, 1) & (rect(I, 1945, 443, 1962, 460) | rect(I, 1964, 440, 1978, 458) | rect(I, 2022, 440, 2034, 452))
    was = through(p, [[(1924, 299), (2033, 276), (2034, 446), (1924, 456)], [(1924, 477), (2034, 467), (2034, 640), (1924, 640)]], dark=0, front=leaf | knob)
    roof = poly(I, [(1920, 556), (1950, 546), (1962, 548), (1977, 534), (2040, 533), (2040, 640), (1920, 640)])
    M = rect(I, 1920, 330, 2040, 556); good = rect(I, 1920, 290, 2036, 420) & ~rect(I, 1940, 334, 2020, 420)
    clearsky(p, M & ~roof, good, grain(I.shape, 1.6, 5, 1.) * np.ones(3, np.float32), deg=1)
    p.fill([(rect(I, 1979, 530, 1994, 575) & roof, 15, 0)]); p.fill([(rect(I, 1980, 575, 1995, 625) & roof, 14, 0)]); p.fill([(rect(I, 1937, 546, 1947, 580) & roof, 9, 0)])
    pal = tuple(tuple(c * .9 + k * .1 - 4 for c, k in zip(q, (228, 214, 216))) for q in HAZE); wires(p, [[(1922, 374), (1975, 368), (2036, 352)], [(1922, 383), (1975, 378), (2036, 364)]], col=(214, 198, 192), alpha=.55)
    oaks(p, [(1876, 436, 100, 120, 33), (1936, 392, 156, 176, 31)], clip=(~roof).astype(np.float32), pal=pal, leaf=1.5, alpha=.95); soften(p, was, (1915, 270, 2040, 640))
    noghost(p)


def v006(p):
    I = p.o
    was = through(p, [[(1309, 243), (1352, 235), (1352, 358), (1309, 367)], [(1310, 381), (1352, 374), (1352, 530), (1310, 530)], [(1387, 228), (1399, 226), (1399, 351), (1387, 353)], [(1387, 373), (1400, 370), (1400, 528), (1387, 529)],
        [(1407, 224), (1419, 222), (1419, 348), (1407, 350)], [(1407, 369), (1419, 367), (1419, 528), (1407, 528)], [(1429, 219), (1617, 184), (1617, 327), (1429, 352)], [(1429, 365), (1618, 341), (1618, 523), (1429, 527)],
        [(1651, 176), (1764, 154), (1765, 307), (1651, 322)], [(1652, 337), (1766, 321), (1766, 500), (1652, 500)]], dark=126, front=line(I, [(1727, 100), (1729, 310), (1731, 366)], 1) | line(I, [(1750, 105), (1752, 330), (1753, 520)], 3))
    M = rect(I, 1305, 322, 1424, 452) | rect(I, 1428, 362, 1464, 456) | rect(I, 1528, 264, 1602, 340) | rect(I, 1557, 338, 1573, 470) | rect(I, 1600, 408, 1618, 458) | rect(I, 1650, 316, 1766, 452) | rect(I, 1700, 270, 1766, 322)
    tree_ = poly(I, [(1444, 455), (1444, 430), (1462, 405), (1486, 385), (1500, 400), (1530, 440), (1530, 470)]); roof = poly(I, [(1650, 458), (1700, 452), (1731, 431), (1766, 424), (1766, 520), (1650, 520)])
    good = rect(I, 1300, 180, 1770, 415) & ~tree_ & ~roof & ~rect(I, 1300, 180, 1424, 520)
    clearsky(p, M & ~tree_ & ~roof, good, tile(I, 1450, 225, 1600, 262))
    wires(p, [[(1525, 281), (1565, 287), (1604, 290)], [(1525, 292), (1565, 298), (1604, 299)], [(1525, 307), (1565, 305), (1604, 306)], [(1698, 290), (1732, 285), (1766, 282)], [(1698, 296), (1732, 293), (1766, 291)]])
    # the palms' trunks before roof and wall
    p.fill([(rect(I, 1723, 434, 1735, 480) & roof, 12, 0)])
    p.fill([(rect(I, 1690, 440, 1703, 506) & roof, 14, 0)]); p.fill([(rect(I, 1557, 455, 1573, 486), -16, 0)])
    house = poly(I, [(1500, 530), (1552, 491), (1617, 459), (1618, 530)]); up = (~roof & ~house).astype(np.float32)
    oaks(p, [(1520, 398, 175, 100, 3), (1300, 372, 170, 110, 5), (1640, 362, 150, 104, 8)], clip=up)
    soften(p, was, (1290, 140, 1780, 540))


def v007(p):
    cloth(p, 7, poly(p.o, [(843, 372), (870, 372), (870, 412), (852, 406), (849, 388)]))
    p.fill([(poly(p.o, [(89, 387), (100, 386), (117, 405), (114, 421), (105, 421), (96, 403)]), 0, 0)], src=grain(p.o.shape, 1.5, 6, 1.) * np.ones(3, np.float32), block=poly(p.o, [(60, 368), (81, 368), (112, 432), (60, 432)]))        # the palm in the round mirror
    I = p.o; B, G, R = I[..., 0], I[..., 1], I[..., 2]; leaf = ((G - B > -3) | ((R - B > 14) & (G - B > -14))) & rect(I, 330, 60, 610, 610) & ~poly(I, [(330, 60), (470, 60), (476, 215), (478, 240), (496, 300), (500, 420), (470, 495), (425, 495), (330, 440)])
    leaf &= ~(rect(I, 476, 440, 600, 562) & (G - B < 4)) & ~(rect(I, 476, 200, 516, 250) & (G - B < -3)); n, lab, st, _ = cv2.connectedComponentsWithStats(leaf.astype(np.uint8), connectivity=8); leaf = (st[lab][..., 4] >= 14) & (lab > 0)
    leaf |= poly(I, [(543, 480), (546, 468), (556, 461), (572, 462), (590, 471), (590, 480), (562, 512), (548, 500)]) | line(I, [(545, 474), (532, 460), (526, 480), (527, 530), (534, 590)], 5) | poly(I, [(523, 452), (540, 456), (548, 470), (536, 474), (522, 462)]) | poly(I, [(330, 536), (424, 528), (450, 536), (448, 610), (330, 610)])
    phases(p, [(344, 80), (452, 81), (584, 553), (433, 592)], [(344, 79), (452, 82), (461, 130), (469, 180), (476, 203), (493, 232), (513, 300), (541, 380), (574, 432), (587, 500), (586, 552), (540, 567), (500, 579), (470, 586), (440, 590), (430, 560), (420, 503), (412, 470), (402, 420), (394, 380), (384, 320), (376, 260), (364, 200), (354, 140)], leaf)
    three = poly(I, [(225, 455), (317.6, 449.7), (332, 508), (230, 530)]); photo(p, 'oak', [(265.8, 261.7), (328.3, 255.3), (352.8, 353.9), (295, 362.8)]); photo(p, 'heron', [(299.7, 388.9), (366.1, 379.2), (385, 466.1), (325, 480)], front=three); photo(p, 'rail', [(290.8, 456.7), (316.1, 453.3), (327.8, 505.6), (306, 512)])
    photo(p, 'boat', [(574.5, 270.5), (615.4, 265.5), (625, 314), (582, 322)], front=poly(I, [(600.4, 308.2), (623.4, 303.4), (629, 351), (604.4, 358)])); photo(p, 'hills', [(603, 311.5), (621, 307), (626, 347), (605.4, 352)]); photo(p, 'church', [(585.4, 336.5), (599.2, 333.8), (603.8, 359), (589, 362)]); photo(p, 'moon', [(616, 361.5), (627, 359), (629, 381.5), (618.5, 384.6)], 5)
    photo(p, 'truck', [(865.6, 214.4), (886, 212.5), (885.6, 256.6), (867.2, 259.4)]); photo(p, 'tower', [(860, 280), (874.4, 278.8), (874.4, 311), (861, 313.8)]); photo(p, 'road', [(984.4, 240), (1033, 234.4), (1033, 298.8), (986, 306.6)], front=poly(I, [(979.7, 304.4), (996, 302), (997, 336), (980.6, 338.8)]))
    photo(p, 'windmill', [(1161.8, 191.8), (1200.6, 193.2), (1197.4, 278), (1158.5, 273.5)]); photo(p, 'moon', [(1080.3, 240.3), (1104.4, 243), (1102.7, 285.9), (1079.7, 283.5)], front=poly(I, [(1099, 279), (1126, 282), (1124, 352), (1095, 345)])); photo(p, 'storm', [(1105.4, 243.8), (1121.5, 244.7), (1119.8, 280), (1104.4, 280)])
    photo(p, 'wires', [(1054.7, 258.2), (1075.9, 259.4), (1074.1, 325.6), (1054.7, 322.4)]); photo(p, 'house', [(1145, 298.8), (1183.8, 304.1), (1178.8, 371.8), (1142, 364.7)]); photo(p, 'bridge', [(1731.7, 396), (1785.7, 402.3), (1770.7, 494), (1715.3, 483.3)]); photo(p, 'light', [(1791.7, 383.3), (1813.5, 386.5), (1806.5, 437.5), (1781, 434.3)], front=dil(((G - B > 0) | (R - B > 34)), 1) & rect(I, 1804, 370, 1830, 445))
    photo(p, 'grove', [(59.4, 998.4), (214, 944.7), (236, 1110), (74, 1160)], front=poly(I, [(68, 1152), (70, 1133), (81, 1113), (103, 1100), (125, 1088), (144, 1075), (162, 1057), (181, 1048), (200, 1041), (224, 1038), (260, 1030), (260, 1152)]), soft=2.2)
