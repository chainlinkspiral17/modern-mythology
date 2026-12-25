"""Diego's bedroom (volume 6). The periodic table and the calendar hang on the desk wall only: over the bed there is a map of rivers now, beside the window a night
print. Palms, outside and in the photos, are live oaks or other plain things."""
from touch import *
import heapq
OF = {0: '3c409b6111059c0249c921c72520f601', 1: 'c3e9e0ef44d98b94a1912f43bec4341f', 2: '894b7bb680d0070100ad70b60ef0d6bb', 3: 'b89bf0feded057e066611bba56d1aa1a',
      4: '2c4454ac50c5fe31e1bb7d01da24fdd2', 5: '6cf8149abcea733ea3db6c7810c5be61', 6: '117ab213683ff853fdeaaa1e50d10437', 7: '44da95d70839437c71d1bdb3d6dcae96'}


# ---- helpers --------------------------------------------------------------------------------------------------------------------------------------
def noise(h, w, seed, sx, sy=None):
    n = cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, (h, w)).astype(np.float32), (0, 0), sx, sigmaY=sy or sx); return n / n.std()
def soft(m, s): return cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)
def warp_to(art, quad, shape, ss=4):
    """touch.warp_to with cleaner thin lines: warped ss times too big, then brought down"""
    h, w = art.shape[:2]; H, W = shape[:2]; q = np.array(quad, np.float32); x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 4, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 4, (W, H)); size = ((x1 - x0) * ss, (y1 - y0) * ss)
    k = max(np.hypot(*(q[1] - q[0])), np.hypot(*(q[2] - q[3]))) * ss / w
    if k < 1: art = cv2.resize(art.astype(np.float32), (max(2, int(w * k)), max(2, int(h * k))), interpolation=cv2.INTER_AREA); h, w = art.shape[:2]
    M = cv2.getPerspectiveTransform(np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32), (q - np.array([x0, y0], np.float32)) * ss); lay = np.zeros(tuple(shape[:2]) + (3,), np.float32); a = np.zeros(shape[:2], np.float32)
    lay[y0:y1, x0:x1] = cv2.resize(cv2.warpPerspective(art.astype(np.float32), M, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    a[y0:y1, x0:x1] = cv2.resize(cv2.warpPerspective(np.ones((h, w), np.float32), M, size, flags=cv2.INTER_NEAREST), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA); return lay, a
def cut(n, quad, w, h):
    """a picture out of a title picture, its four corners made square"""
    im = load('chapter_v6_ch%s.jpg' % n); M = cv2.getPerspectiveTransform(np.array(quad, np.float32), np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32))
    return np.clip(cv2.warpPerspective(im, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0, 255)
def tone(a, mean, spread, sat=1.):
    """bring a picture to a mean colour and a spread of light and dark"""
    g = lum(a)[..., None]; a = g + (a - g) * sat; return np.clip((a - a.reshape(-1, 3).mean(0)) * spread / max(float(lum(a).std()), 1.) + np.array(mean, np.float32), 0, 255)
def hang(p, art, quad, mean, spread, sat=1., over_=None, blur=.45, g=1.6, rim=0):
    """a picture laid on its four corners in the light the old one had. over_: what stands in front of it"""
    lay, a = warp_to(tone(art, mean, spread, sat), quad, p.o.shape); lay = cv2.GaussianBlur(lay, (0, 0), blur) + grain(p.o.shape, g, 8)
    if over_ is not None: a = a * (1 - soft(over_, .7))
    p.put(lay, a)
def paper(p, art, quad, white, valid, sig=26, over_=None, blur=.4, g=1.6, edge=.8):
    """a whole sheet over an old one: art is drawn on paper of the brightness `white`; the light on it is that of the old paper, measured where valid"""
    lay, a = warp_to(art, quad, p.o.shape); V = valid & ero(a > .99, 2); S, w = smooth(p.o, V, sig); S2, _ = smooth(p.o, V, sig * 4); k = np.clip(w * 12, 0, 1)[..., None]
    lay = cv2.GaussianBlur(lay, (0, 0), blur) / np.array(white, np.float32) * (S * k + S2 * (1 - k)) + grain(p.o.shape, g, 8); a = cv2.GaussianBlur(a, (0, 0), edge)
    if over_ is not None: a = a * (1 - soft(over_, .8))
    p.put(lay, a)
def across(p, y0, y1, xl, xr):
    """rows y0..y1 between two leaning columns: carried over from the left side to the right (soft things only)"""
    a = np.zeros(p.o.shape[:2], np.float32); lay = p.im.copy()
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - 1 - y0); l = xl[0] + (xl[1] - xl[0]) * t; r = xr[0] + (xr[1] - xr[0]) * t; l, r = int(round(l)), int(round(r)); A = p.im[y, l - 2:l].mean(0); B = p.im[y, r + 1:r + 3].mean(0)
        u = np.linspace(0, 1, r - l + 1)[:, None]; lay[y, l:r + 1] = A * (1 - u) + B * u; a[y, l:r + 1] = 1
    p.put(cv2.GaussianBlur(lay, (0, 0), .6) + grain(p.o.shape, 1., 9), a)


# ---- the pictures ---------------------------------------------------------------------------------------------------------------------------------
WHITE = (206, 214, 224)
def rivers(W=1500, H=1060, seed=11):
    """a printed map of rivers: the water finds its own way down a made-up country to the sea. No lettering"""
    k = 5; h, w = H // k, W // k; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); x, y = X / w, Y / h
    z = 1.5 * (1 - (x * .62 + y * .55)) + .115 * noise(h, w, seed, 34) + .055 * noise(h, w, seed + 1, 13) + .022 * noise(h, w, seed + 2, 4)
    coast = x * .62 + y * .55 + .028 * noise(h, w, seed + 3, 9) + .012 * noise(h, w, seed + 4, 3); sea = coast > .965; tie = np.random.default_rng(seed + 5).random((h, w)) + .02
    e = np.minimum(np.minimum(X, w - 1 - X), np.minimum(Y, h - 1 - Y)); z = np.where(sea, -1, z + .5 * np.exp(-(e / 7.) ** 2))                        # the rim stands higher: nothing runs along it
    # every cell drains (priority flood), then count what comes down
    done = np.zeros((h, w), bool); down = -np.ones(h * w, np.int64); Q = []; F = z.copy(); order = []
    for i in range(h):
        for j in range(w):
            if sea[i, j] and (i in (0, h - 1) or j in (0, w - 1) or not sea[max(0, i - 1):i + 2, max(0, j - 1):j + 2].all()): heapq.heappush(Q, (float(F[i, j]), i * w + j)); done[i, j] = True
    done |= sea
    while Q:
        f, c = heapq.heappop(Q); order.append(c); i, j = divmod(c, w)
        for di, dj in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            a, b = i + di, j + dj
            if 0 <= a < h and 0 <= b < w and not done[a, b]: done[a, b] = True; down[a * w + b] = c; heapq.heappush(Q, (max(f + 2e-3 * tie[a, b], float(F[a, b])), a * w + b))
    acc = np.ones(h * w)
    for c in order[::-1]:
        if down[c] >= 0: acc[down[c]] += acc[c]
    thick = cv2.boxFilter((acc > 34).reshape(h, w).astype(np.float32), -1, (9, 9)).ravel() > .34; R = np.nonzero((acc > np.where(thick, 260, 34)) & ~sea.ravel() & (down >= 0))[0]; ok = sea.ravel().copy(); isR = np.zeros(h * w, bool); isR[R] = True
    for c in order: ok[c] = ok[c] or (down[c] < 0) or (isR[c] and ok[down[c]])                                # no loose ends
    R = R[ok[R]]; pos = np.stack([X.ravel(), Y.ravel()], 1).astype(np.float64); big = -np.ones(h * w, np.int64)
    for c in R[np.argsort(acc[R])]: big[down[c]] = c
    inn = R[(big[R] >= 0)]
    for _ in range(5): q = pos.copy(); q[inn] = .4 * pos[inn] + .3 * pos[down[inn]] + .3 * pos[big[inn]]; pos = q
    pos[inn] += np.stack([noise(h, w, 21, 1.6).ravel(), noise(h, w, 22, 1.6).ravel()], 1)[inn] * .22; P = ((pos + .5) * k * 8).round().astype(int)
    # paper, washes of green, ochre and brown by height, sea
    up = lambda a, i=cv2.INTER_CUBIC: cv2.resize(a.astype(np.float32), (W, H), interpolation=i); zz = up(cv2.GaussianBlur(np.where(sea, 0, z), (0, 0), 2.2)); A = np.ones((H, W, 3), np.float32) * np.array(WHITE, np.float32)
    ramp = np.array([[0, 176, 204, 190], [.3, 172, 208, 206], [.6, 164, 200, 222], [.95, 146, 180, 214], [1.4, 134, 164, 198], [2., 156, 176, 200]], np.float32); T = zz + .05 * noise(H, W, 5, 30)
    wash = np.stack([np.interp(T, ramp[:, 0], ramp[:, c]) for c in (1, 2, 3)], 2).astype(np.float32); A = A * .32 + wash * .68
    gx = cv2.Sobel(cv2.GaussianBlur(zz, (0, 0), 5), cv2.CV_32F, 1, 0); gy = cv2.Sobel(cv2.GaussianBlur(zz, (0, 0), 5), cv2.CV_32F, 0, 1); hill = gx * .8 + gy * .6; A *= 1 - np.clip(hill / hill.std() * .035, -.07, .11)[..., None]      # soft relief
    s = np.clip(up(sea) * 6 - 2.5, 0, 1); D = up(cv2.distanceTransform(sea.astype(np.uint8), cv2.DIST_L2, 5)); water = np.array([196, 176, 142], np.float32) + np.clip(D - 1, 0, 20)[..., None] * np.array([-1.3, -1.9, -2.2], np.float32); A = A * (1 - s[..., None]) + water * s[..., None]
    for d in (1.6, 3.2, 5.2, 7.8, 11): A[(np.abs(D - d) < .16) & (s > .9)] *= .86                                                                                                   # water lining along the shore
    # contour lines, then the rivers
    lay = np.zeros((H, W), np.float32)
    for i, v in enumerate(np.arange(.12, 1.7, .11)):
        c, _ = cv2.findContours(((zz > v) & (s < .5)).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        for q in c:
            if len(q) > 90: cv2.polylines(lay, [q], True, .75 if i % 4 == 0 else .42, 2 if i % 4 == 0 else 1, cv2.LINE_AA)
    lay[(s > .3)] = 0; lay[:12] = lay[-12:] = 0; lay[:, :12] = lay[:, -12:] = 0; A = over(A, np.ones_like(A) * np.array([92, 118, 156], np.float32), lay * .55)
    lay = np.zeros((H, W), np.float32)
    for c in R: cv2.line(lay, tuple(P[c]), tuple(P[down[c]]), 1., max(1, int(round(.62 * np.log2(acc[c] / 26.) ** 1.18))), cv2.LINE_AA, 3)
    A = over(A, np.ones_like(A) * np.array([142, 98, 48], np.float32), lay * .95)
    # small round towns, grid, neat line, a wind rose and a scale without a word
    r = np.random.default_rng(seed)
    for c in r.choice(R[acc[R] > 500], 17, replace=False):
        q = (int(pos[c][0] * k + r.uniform(8, 16)), int(pos[c][1] * k + r.uniform(-12, 12))); cv2.circle(A, q, 5, (70, 74, 92), -1, cv2.LINE_AA); cv2.circle(A, q, 8, (70, 74, 92), 1, cv2.LINE_AA)
    for i in range(1, 6): cv2.line(A, (W * i // 6 + 12, 0), (W * i // 6 - 12, H), (150, 154, 160), 1, cv2.LINE_AA)
    for i in range(1, 4): cv2.line(A, (0, H * i // 4 - 6), (W, H * i // 4 + 6), (150, 154, 160), 1, cv2.LINE_AA)
    cx, cy = int(W * .925), int(H * .845)
    for n, L in ((4, 62), (4, 36)):
        for i in range(n):
            t = np.pi / 2 * i + (0 if L > 50 else np.pi / 4); u = np.array([np.sin(t), -np.cos(t)]); v = np.array([-u[1], u[0]])
            for sgn, col in ((1, (74, 72, 84)), (-1, (196, 200, 204))): cv2.fillPoly(A, [np.array([[cx, cy], np.array([cx, cy]) + u * L * .22 + v * sgn * L * .16, np.array([cx, cy]) + u * L]).round().astype(np.int32)], col, cv2.LINE_AA)
    cv2.circle(A, (cx, cy), 44, (74, 72, 84), 2, cv2.LINE_AA)
    for i in range(6): cv2.rectangle(A, (int(W * .80) + i * 34, H - 44), (int(W * .80) + i * 34 + 34, H - 34), [(74, 72, 84), (206, 208, 210)][i % 2], -1)
    m = 62; B = np.ones((H + 2 * m, W + 2 * m, 3), np.float32) * np.array(WHITE, np.float32); B[m:-m, m:-m] = A
    cv2.rectangle(B, (m, m), (W + m, H + m), (70, 74, 92), 3); cv2.rectangle(B, (m - 13, m - 13), (W + m + 13, H + m + 13), (90, 94, 110), 2)
    h, w = B.shape[:2]; f = np.zeros((h, w), np.float32)                                                                                    # folds in the sheet
    for q in (w // 4, w // 2, 3 * w // 4): f += np.exp(-((np.arange(w) - q) / 3.) ** 2)[None, :] * .09 - np.exp(-((np.arange(w) - q - 7) / 4.) ** 2)[None, :] * .05
    f += np.exp(-((np.arange(h) - h // 2) / 3.) ** 2)[:, None] * .09 - np.exp(-((np.arange(h) - h // 2 - 7) / 4.) ** 2)[:, None] * .05
    B *= (1 - f + .016 * noise(h, w, 31, 34) + .010 * noise(h, w, 32, 5) + .012 * noise(h, w, 33, 1.1))[..., None]; return np.clip(B, 0, 255)


def night(W=640, H=930):
    """moon over the trees of a street, from chapter 23, printed with a white rim"""
    a = load('chapter_v6_ch23.jpg')[4:266, 1034:1202]; a = cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC); a = np.clip(a * 1.55 + 8, 0, 240); m = 30
    B = np.ones((H + 2 * m, W + 2 * m, 3), np.float32) * np.array(WHITE, np.float32); B[m:-m, m:-m] = a; return B
def stadium(): return cut('13', [(1032, 92), (1202, 92), (1202, 318), (1032, 318)], 300, 400)
def heron(): return cut('03', [(166.9, 85), (233.4, 85), (233.4, 176), (164.6, 175.4)], 300, 400)
def bicycle(W=400, H=620, seed=4):
    """a bicycle against a field fence, early"""
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32); r = np.random.default_rng(seed); hz = 330; t = np.clip(Y / hz, 0, 1)[..., None]
    A = np.array([186, 164, 150], np.float32) * (1 - t) + np.array([140, 190, 228], np.float32) * t; cl = np.clip(noise(H, W, seed, 70, 13) - .3, 0, 2)[..., None] * (1 - t * .6); A = A + cl * np.array([-6, 6, 20], np.float32)
    for y0, amp, c in ((hz - 34, 16, (150, 158, 166)), (hz - 14, 9, (112, 124, 128))):                      # hills in the haze
        e = y0 + amp * noise(1, W, seed + y0, 60)[0]; A = np.where(Y[..., None] > e[None, :, None], np.array(c, np.float32), A)
    g = np.clip((Y - hz) / (H - hz), 0, 1)[..., None]; fld = np.array([92, 158, 168], np.float32) * (1 - g) + np.array([44, 78, 74], np.float32) * g; A = np.where(Y[..., None] > hz, fld, A)
    for _ in range(5200):
        v = r.random() ** .7; y = hz + 3 + v * (H - hz); x = r.uniform(0, W); c = (fld[min(H - 1, int(y)), int(x)] * r.uniform(.55, 1.4)).tolist(); cv2.line(A, (int(x), int(y)), (int(x + r.normal(0, 4 * v)), int(y - 3 - 16 * v)), c, 1 + int(v > .5), cv2.LINE_AA)
    c = (72, 82, 92)
    for x in (18, 200, 384): cv2.line(A, (x, 300), (x + 3, 486), c, 13, cv2.LINE_AA); cv2.line(A, (x - 5, 300), (x - 3, 486), (120, 150, 170), 3, cv2.LINE_AA)
    for y in (328, 388): cv2.line(A, (0, y), (W, y + 5), c, 10, cv2.LINE_AA); cv2.line(A, (0, y - 5), (W, y), (128, 160, 180), 3, cv2.LINE_AA)
    k = (34, 30, 34); a, b, bb, st, hd = (108, 496), (298, 496), (188, 494), (164, 392), (262, 388)
    cv2.ellipse(A, (206, 566), (150, 9), 0, 0, 360, (34, 56, 52), -1, cv2.LINE_AA)
    for q in (a, b):
        cv2.circle(A, q, 66, k, 8, cv2.LINE_AA)
        for i in range(9): u = np.pi * i / 9; d = np.array([np.cos(u), np.sin(u)]) * 62; cv2.line(A, tuple((q - d).astype(int)), tuple((q + d).astype(int)), (70, 76, 82), 1, cv2.LINE_AA)
    for u, v, w in ((a, st, 7), (a, bb, 7), (bb, st, 9), (st, hd, 9), (bb, hd, 9), (hd, b, 7), (hd, (254, 360), 7), (st, (159, 368), 6)): cv2.line(A, u, v, (46, 52, 110) if w == 9 else k, w, cv2.LINE_AA)
    cv2.line(A, (136, 366), (184, 366), k, 11, cv2.LINE_AA); cv2.polylines(A, [np.array([[254, 360], [282, 350], [292, 364]], np.int32)], False, k, 7, cv2.LINE_AA); cv2.circle(A, bb, 15, k, 4, cv2.LINE_AA)
    return cv2.GaussianBlur(A.astype(np.float32), (0, 0), 1.) + noise(H, W, 8, 1.5)[..., None] * 3


# ---- the angles -----------------------------------------------------------------------------------------------------------------------------------
def crown(p, x, y, w, h, col, seed=2, contrast=.9, flip=False, clip=None, blur=.6, lit=None, trunk=False, **k):
    """a broad live oak; lit = (colour, cut): low sun caught on the edge of the leaves"""
    c, a = fulloak(trunk=trunk, seed=seed); a = a.copy()
    if not trunk: c, a = c[:232], a[:232]
    if lit is not None: H_, W_ = a.shape; r = np.clip(1.15 - np.arange(H_)[:, None] / (H_ * .7), .1, 1) * np.ones((1, W_)); c = rimlight(c, a, lit[0], r.astype(np.float32), seed=seed + 3, leaf=2.4, cut=lit[1])
    p.tree(c, a, x, y, w, h, col=col, contrast=contrast, flip=flip, blur=blur, clip=clip, **k)


def v000(p):
    im = p.im; o = p.o; L = lum(o); sat = o.max(2) - o.min(2)
    # the window: sky where the two palms stood, live oaks behind the roofs
    cur = poly(im, [(1240, 280), (1273.5, 280), (1269, 480), (1240, 480)]); frame = poly(im, [(1369, 280), (1391.5, 280), (1388, 480), (1363, 480)]); curr = poly(im, [(1470, 280), (1520, 280), (1520, 480), (1458, 480)])
    s = rowtone(o, 1318, 1342, sig=2) + tile(o, 1316, 303, 1342, 334, 4) * .8; dark = L < 158
    p.keep = cur | frame | curr; m = poly(im, [(1270, 328), (1318, 328), (1318, 372), (1306, 378), (1303, 392), (1270, 376)]) | poly(im, [(1390, 300), (1452, 300), (1452, 384), (1390, 384)])
    p.fill([(m, 0, 0)], src=s, block=dark & ~m)
    p.fill([(poly(im, [(1290, 380), (1299, 380), (1299, 421), (1290, 421)]), 9, 0), (poly(im, [(1414, 380), (1424.5, 380), (1424.5, 405), (1414, 405)]), 11, 0)])
    roofl = poly(im, [(1240, 250), (1372, 250), (1372, 382), (1352, 385), (1338, 390), (1312, 398), (1286, 407), (1240, 414)]); roofr = poly(im, [(1385, 250), (1500, 250), (1500, 385), (1385, 385)])
    crown(p, 1246, 350, 78, 64, (88, 90, 100), seed=2, contrast=.9, clip=soft(roofl, .6), blur=.65, lit=((20, 50, 92), .7)); crown(p, 1376, 336, 88, 64, (84, 86, 98), seed=4, contrast=.9, flip=True, clip=soft(roofr, .6), blur=.65, lit=((24, 60, 110), .6))
    p.keep[:] = False
    # over the bed: a map of rivers for the second periodic table, other subjects for the palm photos
    q = [(682.6, 219.6), (904.3, 256.2), (904.4, 438.8), (685.8, 445.8)]; pins = ell(im, 685.5, 221, 3, 4) | ell(im, 902.3, 258.5, 3, 4) | ell(im, 690, 443, 3, 3) | ell(im, 903.5, 435.8, 3, 3)
    table = poly(im, [(697, 248), (728, 272), (728, 308), (836, 320), (836, 288), (886, 292), (886, 278), (900, 278), (900, 390), (891, 392), (891, 428), (727, 430), (727, 390), (697, 386)])
    paper(p, rivers(), q, WHITE, ~dil(table, 3) & (L > 48), sig=16, over_=pins)
    hang(p, stadium(), [(492, 386.2), (542.4, 382.6), (546, 440.2), (498.6, 446.2)], (62, 52, 60), 21, 1.0, over_=ell(im, 517.5, 382, 3, 4))
    hang(p, heron(), [(550.2, 414), (595.3, 411.8), (599.2, 465.2), (554.6, 468.4)], (56, 52, 50), 24, 1.1)
    # beside the window: a night print for the second calendar
    q = [(1836.6, 284.6), (2000.2, 275.4), (1985.6, 518.6), (1826.2, 508.4)]; pic = poly(im, [(1843, 294), (1991, 288), (1984, 402), (1839, 401)])
    paper(p, night(), q, WHITE, ~dil(pic, 3) & (L > 56), sig=14, over_=ell(im, 1921, 282.5, 7, 7))
    # the photo by the mirror: a live oak on the shore for the two palms
    pic = poly(im, [(44, 837), (158.5, 807.5), (184, 933), (150, 944), (140, 941), (124, 943), (67, 958)]); palm = poly(im, [(40, 838), (74, 832), (92, 845), (106, 862), (104, 878), (93, 892), (60, 900), (45, 900)])
    p.fill([(palm & pic, 48, -12)], hp=3, block=~pic); p.fill([(poly(im, [(62, 890), (73, 888), (86, 928), (70, 931)]), 52, -14), (poly(im, [(84, 890), (93, 888), (98, 926), (89, 928)]), 52, -14)], hp=5, block=~pic)
    crown(p, 30, 851, 92, 86, (17, 18, 25), seed=2, contrast=.7, rot=10, clip=soft(ero(pic, 1), .6), blur=.7, trunk=True, lit=((8, 18, 40), 1.2))


def v001(p):
    im = p.im; o = p.o; L = lum(o)
    # the window: two palms over the neighbour's roof
    s = rowtone(o, 140, 160, sig=2) + tile(o, 138, 112, 184, 160, 4) * .8; m = poly(im, [(16, 112), (142, 112), (142, 216.5), (42, 216.5)])
    p.keep = poly(im, [(0, 60), (4, 60), (15.8, 110), (41.2, 217), (51, 260), (0, 260)]); p.fill([(m, 0, 0)], src=s, block=(L < 165) & ~m)
    top = poly(im, [(0, 60), (200, 60), (200, 217), (0, 216)])
    crown(p, 22, 146, 112, 86, (76, 94, 108), seed=2, contrast=1.15, clip=soft(top, .6), blur=.7, lit=((6, 74, 116), .55))
    p.keep[:] = False
    # beside it: the night print for the second calendar
    q = [(585.9, 165), (677.2, 170.6), (707.8, 356.6), (624.9, 366)]; pic = poly(im, [(593, 174), (674, 179), (689, 269), (610, 277)])
    paper(p, night(), q, WHITE, ~dil(pic, 3) & (L > 60), sig=14, over_=ell(im, 634.5, 169, 6, 6))
    # half a lamp and a scrap of something that stuck out of the corner: bare wall
    corner = poly(im, [(728, 200), (738, 290), (743, 330), (746.5, 370), (750.5, 400), (757.5, 440), (763.6, 480), (765, 500), (800, 500), (800, 200)])
    p.keep = corner; p.fill([(poly(im, [(712, 292), (750, 292), (750, 376), (712, 376)]), -8, 92), (poly(im, [(736, 375), (766, 375), (770, 494), (740, 494)]), -26, 0)]); p.keep[:] = False


def v002(p):
    im = p.im; o = p.o; L = lum(o)
    # the window: two palms between the house and the wall
    house = poly(im, [(443, 236), (428, 304), (427.5, 309), (431, 316), (434, 318), (441, 360), (455, 365), (455, 420), (500, 420), (500, 236)]); p.keep = house | rect(im, 370, 230, 383, 420)
    m = poly(im, [(387, 254), (440, 254), (427, 305), (430, 317), (433.5, 318), (440, 345), (441, 362), (430, 361), (425, 357), (420, 350), (404, 354), (404, 349), (410, 343), (403, 341), (401, 334), (396, 324), (387, 324)])
    p.fill([(m, 0, 0)], src=tile(o, 312, 120, 346, 190, 4) * .8, block=(L < 198) & ~m)
    low = poly(im, [(380, 230), (460, 230), (460, 364.5), (431, 366), (423, 361), (414, 356), (402, 358), (398, 340), (380, 330)])
    crown(p, 396, 312, 56, 60, (84, 90, 98), seed=4, contrast=1.1, clip=soft(low, .8), blur=.65, lit=((14, 66, 120), .7))
    p.keep[:] = False
    q = [(796, 216.4), (893.4, 226.4), (901.6, 407.2), (804.4, 404.4)]; pic = poly(im, [(801, 226), (888, 235), (892, 318), (804, 312)])
    paper(p, night(), q, WHITE, ~dil(pic, 3) & (L > 56), sig=14, over_=ell(im, 846.5, 223.5, 5, 5))


def desert(p, pic, sky_, trunk, third, oak, col=(30, 32, 34)):
    """the calendar's own picture: a live oak in the scrub for its palms. sky_, trunk, third = (mask, dx, dy)"""
    p.fill([(m & pic, dx, dy) for m, dx, dy in sky_ + trunk + third], block=~pic, hp=5); x, y, w, h, k = oak; crown(p, x, y, w, h, col, seed=2, contrast=.8, clip=soft(ero(pic, 1), .6), blur=.6, trunk=True, lit=((4, 14, 32), 1.1), **k)


def v003(p):
    im = p.im
    pic = poly(im, [(420, 302), (482, 317.5), (487, 407), (428, 403)])
    desert(p, pic, [(poly(im, [(453, 318), (478, 322), (478, 360), (474, 366), (455, 354)]), -24, -4)], [(poly(im, [(462, 348), (476, 352), (477, 400), (464, 400)]), -14, -2)], [(poly(im, [(476, 344), (490, 344), (490, 376), (477, 373)]), -35, -8)], (441, 356, 45, 44, {}))
    # the small photo in the mirror's corner, and the one on the floor
    pic = rect(im, 1332, 466, 1359, 501); p.fill([(poly(im, [(1332, 466), (1341, 467), (1342, 480), (1338, 494), (1332, 494)]), 10, 0)], block=~pic, hp=2)
    crown(p, 1323, 475, 25, 22, (20, 22, 30), seed=2, contrast=.6, clip=soft(pic, .5), blur=.6, trunk=True)
    hang(p, bicycle(), [(1712, 714), (1759.8, 739), (1742, 850), (1696.5, 819)], (43, 50, 59), 20, .95, blur=.45)


def v004(p):
    im = p.im; o = p.o; L = lum(o); X = 1440; k = 1.9; t = lambda q: [(X + x / k, y / k) for x, y in q]
    cells = poly(im, t([(84, -4), (60, 382), (1160, 340), (1160, -4)])) | poly(im, t([(172, 392), (160, 518), (1160, 536), (1160, 364)]))
    paper(p, rivers(), [(1491, -118), (2411.7, -324.4), (2169.5, 321.5), (1450.3, 292.4)], WHITE, ~dil(cells, 3) & (L > 42), sig=30, over_=ell(im, 1454.2, 285.8, 5, 5))
    hang(p, stadium(), [(1135.2, 218.8), (1184.4, 214.8), (1176.2, 292.6), (1129.2, 292.4)], (62, 52, 60), 21, 1.0, over_=rect(im, 1155, 208, 1164, 221))
    hang(p, heron(), [(1186.2, 255.6), (1248.2, 257.4), (1238.8, 334.6), (1177.4, 329)], (52, 50, 50), 24, 1.1, over_=ell(im, 1212.7, 252, 5, 6))
    # the mirror: the photo in its corner, and the window in it
    pic = poly(im, [(310, 127), (340, 127), (348, 162), (318, 162)]); p.fill([(poly(im, [(309, 129), (330, 131), (333, 157), (315, 158)]) & pic, 0, 0)], src=np.zeros_like(im), block=~pic)
    crown(p, 305, 137, 30, 24, (20, 20, 28), seed=2, contrast=.6, clip=soft(pic, .5), blur=.6, trunk=True, rot=8)
    win = poly(im, [(467.7, 143), (489, 138), (502, 206), (513, 274), (494, 274), (480.5, 206), (477, 180), (473.5, 161), (470.5, 150)]); p.fill([(win & rect(im, 460, 152, 510, 207), 0, 0)], src=np.zeros_like(im), block=~win | (L < 135)); p.im = over(p.o, p.im, np.where(rect(im, 455, 140, 515, 210), soft(win, .7), 1.))
    across(p, 205, 246, (487.5, 491), (497, 500.5)); crown(p, 456, 168, 64, 46, (118, 116, 108), seed=2, contrast=1., clip=soft(win, .7) * np.clip((211 - np.arange(im.shape[0])[:, None]) / 5., 0, 1), blur=1.2)
    hang(p, bicycle(), [(861.6, 524.6), (901.4, 537.2), (895.4, 623.4), (854.6, 604.8)], (36, 42, 50), 17, .95, blur=.45)


def v005(p):
    im = p.im; o = p.o; H, W = o.shape[:2]
    # behind the desk stood a second lamp, a second laptop and a piece of a second desk, cut off at a seam: wall again, with the morning light on it
    seam = [(1093, 0), (1049, 300), (1036, 400), (1026.5, 480), (1021, 540), (1018, 580), (1014.6, 624)]; desk = [(1016, 641), (1064, 626), (1085, 629), (1120, 642), (1140, 650), (1168, 662)]
    obj = poly(im, [(1050, 318), (1064, 320), (1084, 332), (1104, 425), (1107, 460), (1113, 464), (1114, 512), (1166, 510), (1168, 536), (1177, 542), (1178, 590), (1177, 594), (1176, 616), (1169, 620)] + desk[::-1] + seam[:0:-1])
    b = lum(cv2.GaussianBlur(o, (0, 0), 2)); wall = poly(im, [(1093, 262), (1268, 262), (1262, 430), (1240, 560), (1250, 640), (1230, 676), (1172, 654), (1180, 600)] + seam[:0:-1]) & ~dil(obj, 5) & (b < 104)
    S, _ = smooth(o, wall, 60); d, ok = shifted(o, 275, -150); lay = d - smooth(d, ok, 9)[0] + S
    lit, _ = shifted(o, 5, -84); m = soft(poly(im, [(1112.5, 480), (1196, 480), (1190, 598), (1164, 586), (1108.5, 556)]), 3.2)[..., None]; lay = lay * (1 - m) + lit * m; p.put(lay, soft(obj, 1.2) * (1 - soft(poly(im, desk + [(1168, 760), (1016, 760)]), .8)) * soft(poly(im, seam + desk + [(1300, 700), (1300, 0)]), .6))
    # the strip of wall round it was darker than the wall on both sides: the step at its seams is taken out
    strip = poly(im, seam + desk + [(1186, 600), (1257, 440), (1262, 430), (1269, 300), (1291, 0)]); band = line(im, seam, 6) | line(im, [(1291, -5), (1269, 300), (1262, 430)], 7); p.fill([(strip | (band & rect(im, 0, 0, W, 620)), 0, 0)], bad=band)
    # the calendar's picture
    pic = poly(im, [(1153, 9), (1263.5, 34.5), (1247.5, 154), (1137, 139)])
    desert(p, pic, [(poly(im, [(1206, 34), (1246, 40), (1246, 92), (1206, 88)]), -46, -16)], [(poly(im, [(1212, 84), (1224, 84), (1221, 152), (1210, 152)]), -16, -2), (poly(im, [(1223, 86), (1234, 86), (1230, 153), (1221, 152)]), -25, -3)], [(poly(im, [(1240, 74), (1264, 76), (1260, 116), (1238, 112)]), -57, 0)], (1186, 86, 72, 62, {}), col=(46, 50, 52))


def v006(p):
    im = p.im; o = p.o; L = lum(o); Y = np.arange(im.shape[0])[:, None]
    # the photo in the mirror's corner: a live oak for its palms
    pic = poly(im, [(770, 160.5), (828, 166), (831, 244), (774, 241.5)]); p.fill([(poly(im, [(768, 173), (788, 173), (802, 186), (802, 206), (794, 210), (768, 210)]) & pic, 26, 4)], block=~pic, bad=~ero(pic, 2), hp=4)
    p.fill([(poly(im, [(777, 206), (794, 206), (794, 233), (779, 233)]), 22, 4)], block=~pic, hp=3)
    crown(p, 764, 186, 50, 48, (26, 34, 46), seed=2, contrast=.7, clip=soft(ero(pic, 1), .5), blur=.6, trunk=True, lit=((4, 14, 36), 1.1))
    # the window in the mirror
    win = poly(im, [(1053, 214), (1087, 206), (1085.5, 300), (1083.5, 484), (1055, 484)]); m = win & rect(im, 1040, 228, 1100, 348)
    p.fill([(m, 0, 0)], src=np.zeros_like(im), block=~win); p.im = p.im + grain(im.shape, 1.2, 4) * m[..., None]
    across(p, 345, 478, (1063, 1063), (1079, 1078))
    crown(p, 1022, 272, 104, 88, (104, 108, 110), seed=2, contrast=1.1, clip=soft(win, .7) * np.clip((352 - Y) / 8., 0, 1), blur=1.7)


def v007(p):
    im = p.im; o = p.o; L = lum(o); X = 1300; k = 1.55; t = lambda q: [(X + x / k, y / k) for x, y in q]
    cells = poly(im, t([(540, 194), (580, 194), (640, 232), (680, 240), (680, 306), (940, 330), (945, 285), (1040, 255), (1170, 270), (1170, 420), (1100, 540), (485, 440)])) | poly(im, t([(550, 455), (1095, 548), (1066, 634), (535, 530)]))
    q = [(1647, 103), (2083, 146), (1985.5, 428), (1586.5, 346.5)]; pins = ell(im, 1653.5, 111, 5, 5) | ell(im, 1589.5, 344, 5, 5) | ell(im, 1980, 424, 5, 5)
    paper(p, rivers(), q, WHITE, ~dil(cells, 3) & (L > 42), sig=22, over_=pins)
    hang(p, stadium(), [(1357, 246.3), (1402.6, 249.4), (1387.4, 306), (1345.6, 302)], (56, 47, 54), 19, 1.0, over_=ell(im, 1380.5, 245.5, 3, 6) | poly(im, [(1396, 281), (1420, 284), (1420, 320), (1380, 345)]))
    hang(p, heron(), [(1397.4, 282.8), (1448.6, 292.4), (1432, 349.2), (1382.6, 337)], (48, 46, 46), 22, 1.1)
    hang(p, bicycle(), [(1114, 425.4), (1144.6, 438.4), (1137.4, 508), (1108.2, 494.4)], (33, 39, 47), 15, .95, blur=.45)
