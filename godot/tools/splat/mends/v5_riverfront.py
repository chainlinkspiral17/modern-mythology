"""What the riverboat's set lacked or had wrong, made anew (draft 3, 2026-12-25): the two tall stacks that the paintings
show; the neon sign as a thing of its own, so that it can sputter. The open paddlewheel is the set's own now (land.py), and
only Andy's repainted angles 7, 10, 11 and 14, which know it, paint it."""
import numpy as np
import cv2
U = 170.                                                     # atlas pixels a metre


def flat(src, quad, size):
    """a slanted rectangle of a painting, seen straight on"""
    w, h = size; A, b = [], []
    for (x, y), (X, Y) in zip([(0, 0), (w, 0), (w, h), (0, h)], quad): A += [[x, y, 1, 0, 0, 0, -X * x, -X * y], [0, 0, 0, x, y, 1, -Y * x, -Y * y]]; b += [X, Y]
    c = np.linalg.solve(np.array(A, float), np.array(b, float)); return cv2.warpPerspective(src, np.append(c, 1.).reshape(3, 3), size, flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)


def atlas(P):
    """dark wet iron, from the beam that carries the wheel in Andy's angle 7"""
    im = np.ascontiguousarray(P[6]); d = np.asarray(flat(im, ((836, 676), (1128, 688), (1128, 716), (836, 700)), (512, 256))).astype(float); d = d.mean(2, keepdims=True) * .6 + d * .4; d = np.concatenate([d, d[:, ::-1]], 1); d = np.concatenate([d, d[::-1], d, d[::-1]], 0)
    out = np.zeros((1152, 2048, 3), np.uint8); out[:1024, :1024] = out[:1024, 1024:2048] = np.clip(d, 0, 255); return out


def neon(P):
    """the letters of angle 6, flat, on black: 7.8 by 2.66 m"""
    im = np.ascontiguousarray(P[5]); k = 450 / 1040; q = [(560 + x * k, 60 + y * k) for x, y in ((128, -22), (988, 308), (988, 560), (128, 400))]; a = np.asarray(flat(im, q, (1560, 532))).astype(float); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    on = np.clip((r - 1.12 * np.maximum(g, b) - 26) / 60, 0, 1) * np.clip((r - 70) / 80, 0, 1) + np.clip((r - 215) / 30, 0, 1) * (b > .3 * r); Y, X = np.mgrid[0:532, 0:1560]; on *= np.clip((X - 150) / 40, 0, 1) * np.clip((1470 - X) / 40, 0, 1) * np.clip((Y - 70) / 40, 0, 1) * np.clip((450 - Y) / 40, 0, 1); return np.clip(a * np.clip(on, 0, 1)[..., None] * 1.1, 0, 255).astype(np.uint8)


NEON = {'corner': [-5.99, 9.5, -1.5], 'across': [0, 0, 7.8], 'down': [0, -2.66, 0]}
LAMPS = [((-4.6, 3.6, 13.2), 2.6), ((0, 3.6, 13.2), 1.6), ((4.6, 3.6, 13.2), 2.0), ((-8.2, 1.6, 17.6), 1.5), ((-5.5, 6.2, 13.0), 1.6)]


def add():
    T, C, W, names, UV = [], [], [], [], []; Q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; rng = np.random.default_rng(3)

    def box(name, o, a, b, c, kind=0):
        """middle, half sides a (the long way), b, c"""
        o, a, b, c = (np.array(v, float) for v in (o, a, b, c)); P = np.array([o + i * a + j * b + k * c for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]); la, lb, lc = (np.linalg.norm(v) for v in (a, b, c)); u0, v0 = rng.uniform(40, 500), rng.uniform(20, 700); i = np.array([[i, j, k] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)])
        for n, q in enumerate(Q):
            ax = [(1, 2), (1, 2), (0, 2), (0, 2), (0, 1), (0, 1)][n]; L = (la, lb, lc); f = np.array([[(i[m][ax[0]] + 1) * L[ax[0]] * U, (i[m][ax[1]] + 1) * L[ax[1]] * U] for m in q]); f[:, 0] = u0 * .3 + f[:, 0] * min(1, 940 / max(1, np.ptp(f[:, 0]) + u0 * .3)); f[:, 1] = v0 * .4 + f[:, 1]
            if ax == (1, 2): f = f[:, ::-1]
            f = np.stack([np.clip(f[:, 0], 2, 1020) + 1024 * kind, np.clip(f[:, 1], 2, 1020)], 1)
            for t in ((0, 1, 2), (0, 2, 3)): T.append(P[[q[m] for m in t]]); UV.append(f[list(t)]); W.append(len(names)); C.append([.3, .05, .04])
        names.append(name)

    def rod(name, a, b, r, kind=1, seg=14, r2=None):
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); e = np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0]); e /= np.linalg.norm(e); f = np.cross(d, e); g = np.linspace(0, 2 * np.pi, seg + 1); r2 = r if r2 is None else r2; A = a + r * (np.cos(g)[:, None] * e + np.sin(g)[:, None] * f); B = b + r2 * (np.cos(g)[:, None] * e + np.sin(g)[:, None] * f); l = np.linalg.norm(b - a) * U; m = (500, 420); k = lambda i, r: (500 + np.cos(g[i]) * r * U, 420 + np.sin(g[i]) * r * U)
        for i in range(seg):
            u = [i / seg * 900 + 40, (i + 1) / seg * 900 + 40]; v = [20, min(20 + l, 1000)]
            for t, w in (((A[i], B[i], B[i + 1]), ((u[0], v[0]), (u[0], v[1]), (u[1], v[1]))), ((A[i], B[i + 1], A[i + 1]), ((u[0], v[0]), (u[1], v[1]), (u[1], v[0]))), ((a, A[i + 1], A[i]), (m, k(i + 1, r), k(i, r))), ((b, B[i], B[i + 1]), (m, k(i, r2), k(i + 1, r2)))): T.append(np.array(t)); UV.append(np.array(w) + [1024 * kind, 0]); W.append(len(names)); C.append([.2, .16, .12])
        names.append(name)

    for z in (2.45, 6.6): rod('Tall_Stack_%d' % z, (0, 6.8, z), (0, 13.6, z), .44, seg=28); rod('Tall_Ring_%d' % z, (0, 13.1, z), (0, 13.22, z), .5, seg=28); rod('Tall_Crown_%d' % z, (0, 13.6, z), (0, 14.2, z), .44, seg=28, r2=.68)
    for z in (-1.4, 6.2): box('Neon_Post_%d' % z, (-5.93, 8.17, z), (0, 1.35, 0), (.05, 0, 0), (0, 0, .05), 1)
    box('Neon_Top', (-5.93, 9.5, 2.4), (0, 0, 3.85), (.04, 0, 0), (0, .04, 0), 1)
    for i, (x0, z0, x1, z1) in enumerate(((-60, -420, 420, -100), (-60, 100, 420, 420), (55, -100, 420, 100))):      # the river had an end
        for t in (((x0, z0), (x0, z1), (x1, z1)), ((x0, z0), (x1, z1), (x1, z0))): T.append(np.array([[x, -2.6, z] for x, z in t])); UV.append(np.zeros((3, 2))); W.append(len(names)); C.append([.05, .09, .16])
        names.append('River_Far_%d' % i)
    return np.array(T, np.float32), np.array(C, np.float32), np.array(W), names, np.array(UV, np.float32)


def light(P, N):
    """how bright the wheel stands there: the stern's lamps, the lantern by the dock, a little sky; the stacks: night, and the neon"""
    l = .34 + .2 * np.clip(N[:, 1], 0, 1) + .07 * np.clip(-N[:, 0], 0, 1); high = P[:, 1] > 6.7
    for at, e in LAMPS: d = np.array(at) - P; r = np.linalg.norm(d, axis=1); l += e * np.clip((d * N).sum(1) / r, 0, 1) / (1 + .22 * r * r)
    l = .85 * (1 - np.exp(-l / .85)) * np.clip((P[:, 1] + 2.9) / 1.6, .25, 1); return np.where(high & (abs(P[:, 0]) < 2), .24 + .3 * np.clip(-N[:, 0], 0, 1) * np.clip((11.5 - P[:, 1]) / 3, 0, 1) + .06 * np.clip(N[:, 2], 0, 1), l)


def tree(p):
    """the cypress in the right of angle 1, cut out along its moss"""
    import cv2
    a = p[:960, 1640:2048].astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]; l = a @ np.array([.3, .5, .2], np.float32); Y, X = np.mgrid[0:960, 0:408]; local = cv2.blur(l, (61, 61)); warm = r - b
    m = ((l < 26) | ((warm > 3) & (l < 62))) & ((X > 110) | (Y > 160)); m = np.where(Y < 610, m, m & (l < 34) & (warm > 0)); m &= ~((Y > 480) & (Y < 610) & (X < 60)); m &= ~((X < 145) & (Y > 560)); m &= ~((X > 205) & (Y > 735)); m[Y > 905] = False; m |= (X > 150 + (Y - 560) * .0) & (X < 198) & (Y > 440) & (Y < 900) & (X > 152 - np.clip(Y - 820, 0, 90) * .25)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8); keep = np.isin(lab, 1 + np.where(st[1:, 4] > 1500)[0]); inv, lb2, s2, _ = cv2.connectedComponentsWithStats((~keep).astype(np.uint8)); keep |= np.isin(lb2, 1 + np.where(s2[1:, 4] < 60)[0]); out = np.zeros(p.shape[:2], np.float32); out[:960, 1640:2048] = keep; return cv2.GaussianBlur(out, (0, 0), 1.0)


def lined_up(P):
    """a painting that is right in everything but sits a little off the set, put back over it (mends/v5_riverfront.fit.json)"""
    import cv2, json, os
    P = np.array(P); h, w = P.shape[1:3]
    for k, f in json.load(open(os.path.splitext(__file__)[0] + '.fit.json')).items():
        if k[0] == '_' or int(k) >= len(P) or abs(cv2.resize(P[int(k)], (8, 4), interpolation=cv2.INTER_AREA).mean(-1) - np.array(f['looks'])).max() > 3: continue      # another painting by now
        G = np.dstack([f['across'], f['down']]).astype(np.float32); X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); D = cv2.remap(G, X * (G.shape[1] - 1) / (w - 1), Y * (G.shape[0] - 1) / (h - 1), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) * (w / 2048); P[int(k)] = cv2.remap(P[int(k)], X + D[..., 0], Y + D[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return P


def better(P):
    """angle 17's first painting showed a paddlewheel at both ends of the boat. The near one goes: the lower deck there is made of the deck above it, the hull of
    the hull along her side, and the water of the water beside it"""
    import cv2
    P = lined_up(P)
    if len(P) < 17: return P
    a = np.asarray(P[16]).astype(np.float32); bow = a[640:725, 1090:1205]; o = a.copy(); h, w = a.shape[:2]
    if ((bow[..., 0] > 55) & (bow[..., 0] > 2.2 * bow[..., 1:].max(-1))).mean() < .06: return P      # painted again, or already mended in the tool: no red wheel there

    def poly(pts, soft): m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(np.array(pts, float) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), soft)[..., None]

    def quad(s, d): return cv2.warpPerspective(a, cv2.getPerspectiveTransform(np.float32(s), np.float32(d)), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    storey = quad([(1066, 600), (1160, 574), (1180, 618), (1062, 653)], [(1066, 655), (1163, 622), (1185, 665), (1062, 706)])
    for t, k, pts, soft in ((cv2.warpAffine(a, np.float32([[1, 0, -150], [0, 1, -52]]), (w, h)), 1, [(1088, 690), (1150, 625), (1172, 628), (1206, 650), (1212, 700), (1200, 726), (1150, 732), (1088, 716)], 3),
                            (quad([(900, 652), (1056, 703), (1056, 717), (900, 664)], [(1188, 665), (1062, 707), (1063, 725), (1176, 690)]), .92, [(1084, 699), (1188, 664), (1176, 684), (1152, 713), (1084, 723)], .7),
                            (storey, .9, [(1099, 646), (1166, 622), (1170, 670), (1099, 695)], .7), (storey, .75, [(1164, 622), (1184, 617), (1188, 664), (1164, 672)], .8),
                            (quad([(1062, 650), (1184, 612), (1186, 620), (1062, 658)], [(1062, 703), (1187, 661), (1189, 669), (1062, 711)]), 1, [(1090, 695), (1187, 661.5), (1189, 668), (1090, 702)], .6)):
        m = poly(pts, soft); o = o * (1 - m) + t * k * m
    P = np.array(P); P[16] = np.clip(o, 0, 255).astype(np.uint8); return P


GROVE = {}                                                   # the cypresses close by in the two high views: angle -> how much of each pixel is tree, which tree, where each stands


def grove(P, k, cam, L, T, W, names):
    """what is cypress in a high view: near one of the set's own, and green or brown where the water is blue or alight"""
    import cv2, ctypes
    F = lambda a: a.ctypes.data_as(ctypes.c_void_p); h, w = P.shape[1] // 2, P.shape[2] // 2; t = np.ascontiguousarray(T, np.float32); Z, I = np.empty((h, w), np.float32), np.empty((h, w), np.int32); L.see(F(t), len(t), F(cam), w, h, F(Z), F(I))
    no = np.array([int(n.split('_')[1]) if n.startswith('BayouTree_') else -1 for n in names]); one = np.where(I >= 0, no[W[np.maximum(I, 0)]], -1); is_ = cv2.morphologyEx((one >= 0).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    f = cv2.GaussianBlur(cv2.resize(np.asarray(P[k]), (w, h), interpolation=cv2.INTER_AREA).astype(np.float32), (0, 0), 1.1); r, g, b = f[..., 0], f[..., 1], f[..., 2]; d, l = cv2.distanceTransformWithLabels(1 - is_, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); inn = cv2.distanceTransform(is_, cv2.DIST_L2, 5)
    e = np.clip((g - b + 4) / 9, 0, 1) * (1 - np.clip((r - g * 1.55 - 18) / 22, 0, 1)); e = cv2.GaussianBlur(np.where(inn > 0, np.maximum(e, np.clip(inn / 3.5, 0, 1)), e * np.clip((13 - d) / 5, 0, 1)), (0, 0), .9)
    c, parts, st, _ = cv2.connectedComponentsWithStats((e > .5).astype(np.uint8)); e = np.where(st[parts, 4] < 70, 0, e).astype(np.float32); of = np.zeros(l.max() + 1, int); of[l[is_ > 0]] = one[is_ > 0]; stand = {}
    for i in np.unique(no[no >= 0]):
        v = T[no[W] == i].reshape(-1, 3); q = v[v[:, 1] < v[:, 1].min() + 1.2]; stand[int(i)] = (q[:, 0].mean(), q[:, 2].mean())
    who = of[l]
    if k == 17:                                              # and the two smokestacks as angle 18 has them, behind the pilot house: the set's own stand somewhere else
        for i, z, pts in ((900, -2.2, [(1151, 430), (1180, 430), (1174, 447), (1174, 484), (1162, 482.5), (1161, 447)]), (901, -5.6, [(1200, 431), (1231, 431), (1222, 449), (1222, 492), (1209, 487), (1209, 449)])):
            m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round((np.array(pts, float) + .5) * w / 2048 * 16 - 8).astype(np.int32)], 255, cv2.LINE_AA, 4); m = m / np.float32(255)
            if (f.mean(-1) * m).sum() / m.sum() < 45: e = np.maximum(e, m); who = np.where(m > .02, i, who); stand[i] = (0., z)
    if k == 16:                                              # the sign on the pilot house's roof, with the pots behind it, as angle 17 has it: one thing, where the pilot house stands
        pts = [(1005, 515), (1019, 509), (1021, 500), (1030, 493), (1037, 483), (1048, 479), (1054, 485), (1058, 490), (1070, 491), (1074, 500), (1078, 510), (1088, 517), (1094, 521), (1091, 538), (1080, 542), (1060, 543), (1044, 546), (1028, 542), (1004, 536)]; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round((np.array(pts, float) + .5) * w / 2048 * 16 - 8).astype(np.int32)], 255, cv2.LINE_AA, 4); m = m / np.float32(255)
        if (((r > 90) & (r > 2 * b)) * m).sum() / m.sum() > .2: e = np.maximum(e, m); who = np.where(m > .02, 902, who); stand[902] = (1.9, -5.4)
    GROVE[k] = (e.astype(np.float32), who, stand)


def plates(P, cams, L, T, W, names):
    """angles 1 and 2 without what stands in front (the tree, the truck, the lamp post, the stacks, the sign, the old wheel), for whatever lies behind it"""
    import cv2, fnmatch, ctypes
    F = lambda a: a.ctypes.data_as(ctypes.c_void_p); h, w = P.shape[1:3]; Y, X = np.mgrid[0:h, 0:w]; t = np.ascontiguousarray(T, np.float32); soft = lambda a, s: cv2.blur(cv2.blur(a, (s, s)), (s, s)); b = lambda x0, y0, x1, y1: (X > x0 * w) & (X < x1 * w) & (Y > y0 * h) & (Y < y1 * h); out = []

    def stands(k, pats, r):
        Z, I = np.empty((h, w), np.float32), np.empty((h, w), np.int32); hit = np.array([any(fnmatch.fnmatchcase(n, q) for q in pats) for n in names]); L.see(F(t), len(t), F(cams[k]), w, h, F(Z), F(I)); return cv2.dilate(((I >= 0) & hit[W[np.maximum(I, 0)]]).astype(np.uint8), np.ones((r, r), np.uint8)) > 0

    def without(src, m, zones, never):
        k = (~m).astype(np.float32); todo = m.copy(); fine = np.clip((src + 5) / (soft(src * k[..., None], 91) / np.maximum(soft(k, 91), 1e-3)[..., None] + 5), 0, 7); det = np.ones_like(src)      # what is small in it: clouds, ripples, lights
        for zone, way in zones:
            for v in way:
                dx, dy = v if isinstance(v, tuple) else (v, 0); g = todo & zone & (X + dx >= 0) & (X + dx < w) & (Y + dy >= 0) & (Y + dy < h); x2 = np.clip(X + dx, 0, w - 1); y2 = np.clip(Y + dy, 0, h - 1); g &= ~(m | never)[y2, x2]; f = np.minimum(cv2.distanceTransform(g.astype(np.uint8), cv2.DIST_L2, 3) / 16, 1)[..., None]; det *= np.where(g[..., None], fine[y2, x2] ** f, 1); todo &= ~g
        a = src * k[..., None]; low = np.zeros_like(src); have = np.zeros((h, w), np.float32)                      # and what is broad: its light carried in from round the hole
        for s in (9, 21, 45, 91, 181, 361, 721): e = soft(k, s); g = np.clip(e * 4, 0, 1) * (1 - have); low += (soft(a, s) / np.maximum(e, 1e-3)[..., None]) * g[..., None]; have += g
        low = np.where(m[..., None], cv2.GaussianBlur(np.where(m[..., None], low, src), (0, 0), 7), src); return np.clip((low + 5) * det - 5, 0, 255).astype(np.uint8)
    m = stands(0, ('Veh_1_*', 'Sodium_*'), 23) | (cv2.dilate((tree(P[0]) > .1).astype(np.uint8), np.ones((23, 23), np.uint8)) > 0) | stands(0, ('PW_*', 'PaddleWheel_*'), 19) | b(.495, .33, .578, .415) | b(.52, .265, .543, .42) | b(.57, .255, .594, .42) | b(0, .76, .29, 1) | b(.685, .235, .80, .30)
    moon = b(.6, -1, .77, .24) | b(.842, .54, .88, .72); rest = [100, -100, 150, -150, 210, -210, 280, -280, 360, -360, 470, 590, -470]; wheel = b(.64, .45, .75, .8)
    out.append((0, without(P[0].astype(np.float32), m, [((X > 1600) & (Y < 430), [-1240, -1200]), ((X > 1600) & (Y < 600), [-1290, -1200]), ((X < 430) & (Y > 870), [560]), ((X < 640) & (Y > 870), [740, 700]), (b(.49, .3, .60, .42), [370, 420, 330]), ((X > 1380) & (X < 1660) & (Y < 480), [-230, 130, -250, 140]), (wheel, [130, 190, 240, 290, 340, 400, 450]), (X >= 0, rest)], moon)))
    m = stands(1, ('PW_*', 'PaddleWheel_*'), 21) | b(.915, .47, 1, .96); out.append((1, without(P[1].astype(np.float32), m, [(Y < 620, [-1640, -1560]), (Y < 800, [(-560, 350), (-620, 345)]), (Y < 962, [(-560, 188), (-620, 185)]), (X >= 0, [-430, -500, -560])], b(0, .56, .3, 1))))
    for k in range(16, min(18, len(P))):                     # the two high views without the cypresses close by
        grove(P, k, cams[k], L, T, W, names); m = cv2.dilate((cv2.resize(GROVE[k][0], (w, h)) > .12).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0; m |= (k == 16) & ((X - 295) ** 2 + (Y - 830) ** 2 < 324); out.append((k, without(P[k].astype(np.float32), m, [(X >= 0, [70, -70, 110, -110, 160, -160, 230, -230, 320, -320, 430, -430])], b(.47, .68, .61, .85) | b(.395, .60, .48, .68) if k == 16 else b(.0, .77, .21, 1) | b(.38, .70, .60, .90) | b(.84, .57, .95, .71))))
    return out


def cards(P, cams, just=('Card_*',)):
    """trees as flat cut-outs: the cypress where angle 1 sees it, or the grove of a high view, each tree where it stands"""
    T, names, W = [], [], []
    for k, name in ((0, 'Card_Cypress'), (16, 'Card_High'), (17, 'Card_Across')):
        if name not in just or k and k not in GROVE: continue
        t = cut_out(P, cams, tree(P[0])) if not k else cut_out(P, cams, GROVE[k][0], k, 2, 2, GROVE[k][1:]); T.append(t); W.append(np.full(len(t), len(names))); names.append(name)
    return np.concatenate(T), names, np.concatenate(W)


def cut_out(P, cams, a, of=0, step=3, scale=1, stand=None, far=8.2):
    a = a[::step // scale, ::step // scale]; h, w = P.shape[1:3]; ys, xs = np.where(np.maximum.reduce([a[:-1, :-1], a[1:, :-1], a[:-1, 1:], a[1:, 1:]]) > .5); c = cams[of]; R = c[3:12].reshape(3, 3); out = []

    def cut(p, v):                                           # keep the part of a triangle where the matte is over a half
        o = [];
        for i in range(3):
            j = (i + 1) % 3; vi, vj = v[:, i:i + 1], v[:, j:j + 1]; o.append((p[:, i], vi[:, 0] > .5)); q = p[:, i] + (p[:, j] - p[:, i]) * np.clip((.5 - vi) / np.where(abs(vj - vi) < 1e-6, 1, vj - vi), 0, 1); o.append((q, (vi[:, 0] > .5) != (vj[:, 0] > .5)))
        return o
    for q in (((0, 0), (1, 0), (1, 1)), ((0, 0), (1, 1), (0, 1))):
        p = np.stack([np.stack([xs + dx, ys + dy], 1) for dy, dx in q], 1).astype(float); v = np.stack([a[ys + dy, xs + dx] for dy, dx in q], 1); o = cut(p, v); pts = np.stack([x for x, _ in o], 1); ok = np.stack([k for _, k in o], 1)
        for i in range(len(p)):
            r = pts[i][ok[i]]
            for j in range(1, len(r) - 1): out.append([r[0], r[j], r[j + 1]])
    t = np.array(out) * step; x = (t[..., 0] + .5) / w * 2 - 1; y = 1 - (t[..., 1] + .5) / h * 2; D = np.stack([x * c[12], y * c[13], -np.ones_like(x)], -1) @ R.T
    if stand is not None:                                    # each piece on the upright sheet through the foot of its tree
        m = np.clip(t.mean(1) / scale, 0, [[w // scale - 1, h // scale - 1]]).astype(int); i = stand[0][m[:, 1], m[:, 0]]; foot = np.array([stand[1].get(int(j), (c[0], c[2])) for j in i]) - c[[0, 2]]; far = ((foot ** 2).sum(1)[:, None] / np.maximum((D[..., [0, 2]] * foot[:, None]).sum(-1), 1e-3))[..., None]
    return (c[:3] + D * far).astype(np.float32)
